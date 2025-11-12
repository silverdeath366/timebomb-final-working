"""
GitHub API client for PR interactions.
"""

import logging
import os
from typing import Optional, List
from github import Github, GithubException
from github.PullRequest import PullRequest
from github.Repository import Repository

logger = logging.getLogger(__name__)


class GitHubClient:
    """Handles GitHub API interactions."""
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub client.
        
        Args:
            token: GitHub token (falls back to env var)
        """
        self.token = token or os.getenv("GITHUB_TOKEN")
        if not self.token:
            raise ValueError("GitHub token is required")
        
        self.client = Github(self.token)
        self.logger = logging.getLogger(__name__)
    
    def get_pull_request(
        self,
        repo_name: str,
        pr_number: int
    ) -> Optional[PullRequest]:
        """
        Get a pull request object.
        
        Args:
            repo_name: Repository name (owner/repo)
            pr_number: PR number
            
        Returns:
            PullRequest object or None
        """
        try:
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            self.logger.info(f"Retrieved PR #{pr_number} from {repo_name}")
            return pr
        except GithubException as e:
            self.logger.error(f"Failed to get PR: {e}")
            return None
    
    def get_pr_files(self, pr: PullRequest) -> List:
        """
        Get files changed in a PR.
        
        Args:
            pr: PullRequest object
            
        Returns:
            List of file objects
        """
        try:
            files = list(pr.get_files())
            self.logger.info(f"Retrieved {len(files)} changed files")
            return files
        except GithubException as e:
            self.logger.error(f"Failed to get PR files: {e}")
            return []
    
    def get_pr_diff(self, pr: PullRequest) -> str:
        """
        Get the full diff of a PR.
        
        Args:
            pr: PullRequest object
            
        Returns:
            Diff content as string
        """
        try:
            files = self.get_pr_files(pr)
            diff_parts = []
            
            for file in files:
                if file.patch:
                    diff_parts.append(f"--- {file.filename}")
                    diff_parts.append(file.patch)
                    diff_parts.append("")
            
            return "\n".join(diff_parts)
        except Exception as e:
            self.logger.error(f"Failed to build diff: {e}")
            return ""
    
    def post_comment(
        self,
        pr: PullRequest,
        comment: str
    ) -> bool:
        """
        Post a comment on a PR.
        
        Args:
            pr: PullRequest object
            comment: Comment text (Markdown)
            
        Returns:
            True if successful
        """
        try:
            pr.create_issue_comment(comment)
            self.logger.info(f"Posted comment to PR #{pr.number}")
            return True
        except GithubException as e:
            self.logger.error(f"Failed to post comment: {e}")
            return False
    
    def update_comment(
        self,
        comment_id: int,
        repo: Repository,
        new_content: str
    ) -> bool:
        """
        Update an existing comment.
        
        Args:
            comment_id: Comment ID
            repo: Repository object
            new_content: New comment content
            
        Returns:
            True if successful
        """
        try:
            issue = repo.get_issue(comment_id)
            comment = issue.get_comment(comment_id)
            comment.edit(new_content)
            self.logger.info(f"Updated comment {comment_id}")
            return True
        except GithubException as e:
            self.logger.error(f"Failed to update comment: {e}")
            return False
    
    def find_timebomb_comment(self, pr: PullRequest) -> Optional[int]:
        """
        Find existing Timebomb comment on PR.
        
        Args:
            pr: PullRequest object
            
        Returns:
            Comment ID or None
        """
        try:
            comments = pr.get_issue_comments()
            for comment in comments:
                if "🧨 Timebomb Rollback Plan" in comment.body:
                    return comment.id
            return None
        except GithubException as e:
            self.logger.error(f"Failed to find comment: {e}")
            return None
    
    def create_workflow_dispatch_link(
        self,
        repo_name: str,
        pr_number: int,
        workflow_file: str = "timebomb_rollback.yml"
    ) -> str:
        """
        Create a link to trigger workflow dispatch.
        
        Args:
            repo_name: Repository name (owner/repo)
            pr_number: PR number
            workflow_file: Workflow filename
            
        Returns:
            Markdown link
        """
        owner, repo = repo_name.split("/")
        base_url = f"https://github.com/{repo_name}/actions/workflows/{workflow_file}"
        
        # Create manual dispatch link
        link = f"[🔴 Rollback Now]({base_url})"
        
        return link
    
    def format_rollback_comment(
        self,
        risk_badge: str,
        risk_summary: str,
        affected_components: List[str],
        recommendations: List[str],
        terraform_plan: Optional[str],
        helm_plan: Optional[str],
        k8s_plan: Optional[str],
        rollback_link: str,
        pr_author: str
    ) -> str:
        """
        Format a complete rollback plan comment.
        
        Args:
            risk_badge: Risk level badge
            risk_summary: Risk summary text
            affected_components: List of affected components
            recommendations: List of recommendations
            terraform_plan: Terraform rollback plan
            helm_plan: Helm rollback plan
            k8s_plan: K8s rollback plan
            rollback_link: Link to trigger rollback
            pr_author: PR author username
            
        Returns:
            Formatted Markdown comment
        """
        sections = [
            "# 🧨 Timebomb Rollback Plan Generated",
            "",
            f"Hey @{pr_author}! I've analyzed your infrastructure changes and prepared a rollback plan.",
            "",
            "## Risk Assessment",
            "",
            risk_badge,
            "",
            f"**Summary:** {risk_summary}",
            "",
            "**Affected Components:**",
        ]
        
        for component in affected_components:
            sections.append(f"- {component}")
        
        sections.extend([
            "",
            "## 📋 Recommendations",
            ""
        ])
        
        for rec in recommendations:
            sections.append(f"- {rec}")
        
        sections.extend([
            "",
            "---",
            "",
            "## 🔄 Rollback Plans",
            ""
        ])
        
        if terraform_plan:
            sections.extend([
                "<details>",
                "<summary><b>🏗️ Terraform Rollback</b></summary>",
                "",
                terraform_plan,
                "",
                "</details>",
                ""
            ])
        
        if helm_plan:
            sections.extend([
                "<details>",
                "<summary><b>⎈ Helm Rollback</b></summary>",
                "",
                helm_plan,
                "",
                "</details>",
                ""
            ])
        
        if k8s_plan:
            sections.extend([
                "<details>",
                "<summary><b>☸️ Kubernetes Rollback</b></summary>",
                "",
                k8s_plan,
                "",
                "</details>",
                ""
            ])
        
        sections.extend([
            "---",
            "",
            "## 🚨 Emergency Rollback",
            "",
            "If you need to rollback these changes immediately:",
            "",
            rollback_link,
            "",
            "> ⚠️ **Warning:** Review the rollback plan carefully before executing. Test in staging first if possible.",
            "",
            "---",
            "",
            "<sub>Generated by Timebomb 💣 | [Documentation](https://github.com/timebomb/timebomb)</sub>"
        ])
        
        return "\n".join(sections)

