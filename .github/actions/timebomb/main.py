"""
Timebomb - Infrastructure Rollback Plan Generator

Main entry point for the GitHub Action.
"""

import os
import sys
import logging
from typing import Optional

from rollback_generator.diff_parser import DiffParser
from rollback_generator.terraform_rollback import TerraformRollbackGenerator
from rollback_generator.helm_rollback import HelmRollbackGenerator
from rollback_generator.risk_analyzer import RiskAnalyzer
from rollback_generator.github_client import GitHubClient


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TimebombOrchestrator:
    """Orchestrates the Timebomb rollback plan generation."""
    
    def __init__(
        self,
        github_token: str,
        openai_api_key: Optional[str],
        repo_name: str,
        pr_number: int,
        terraform_enabled: bool = True,
        helm_enabled: bool = True,
        k8s_enabled: bool = True
    ):
        """
        Initialize Timebomb orchestrator.
        
        Args:
            github_token: GitHub API token
            openai_api_key: OpenAI API key
            repo_name: Repository name (owner/repo)
            pr_number: Pull request number
            terraform_enabled: Enable Terraform analysis
            helm_enabled: Enable Helm analysis
            k8s_enabled: Enable Kubernetes analysis
        """
        self.repo_name = repo_name
        self.pr_number = pr_number
        self.terraform_enabled = terraform_enabled
        self.helm_enabled = helm_enabled
        self.k8s_enabled = k8s_enabled
        
        # Initialize components
        self.github_client = GitHubClient(github_token)
        self.diff_parser = DiffParser()
        self.risk_analyzer = RiskAnalyzer(openai_api_key)
        self.terraform_generator = TerraformRollbackGenerator()
        self.helm_generator = HelmRollbackGenerator()
        
        logger.info(f"Initialized Timebomb for {repo_name} PR #{pr_number}")
    
    def run(self) -> int:
        """
        Run the complete Timebomb workflow.
        
        Returns:
            Exit code (0 for success)
        """
        try:
            logger.info("🧨 Starting Timebomb analysis...")
            
            # Get PR information
            pr = self.github_client.get_pull_request(self.repo_name, self.pr_number)
            if not pr:
                logger.error("Failed to retrieve pull request")
                return 1
            
            logger.info(f"Analyzing PR: {pr.title}")
            
            # Get changed files
            files = self.github_client.get_pr_files(pr)
            if not files:
                logger.warning("No files changed in PR")
                return 0
            
            # Parse diff
            parsed_diff = self.diff_parser.parse_pr_files(files)
            
            # Check if any infrastructure files changed
            if not (parsed_diff.has_terraform_changes or 
                    parsed_diff.has_helm_changes or 
                    parsed_diff.has_k8s_changes):
                logger.info("No infrastructure changes detected")
                return 0
            
            logger.info(
                f"Found changes: "
                f"Terraform={len(parsed_diff.terraform_files)}, "
                f"Helm={len(parsed_diff.helm_files)}, "
                f"K8s={len(parsed_diff.k8s_files)}"
            )
            
            # Get full diff for AI analysis
            diff_content = self.github_client.get_pr_diff(pr)
            
            # Perform risk analysis
            logger.info("🔍 Analyzing risk...")
            risk_assessment = self.risk_analyzer.analyze_changes(
                terraform_files=[f.filename for f in parsed_diff.terraform_files],
                helm_files=[f.filename for f in parsed_diff.helm_files],
                k8s_files=[f.filename for f in parsed_diff.k8s_files],
                diff_content=diff_content
            )
            
            logger.info(f"Risk level: {risk_assessment.risk_level.value}")
            
            # Generate rollback plans
            terraform_plan = None
            helm_plan = None
            k8s_plan = None
            
            if self.terraform_enabled and parsed_diff.has_terraform_changes:
                logger.info("📋 Generating Terraform rollback plan...")
                terraform_resources = []
                for file_change in parsed_diff.terraform_files:
                    resources = self.diff_parser.extract_terraform_resources(file_change.patch)
                    terraform_resources.extend(resources)
                
                tf_plan = self.terraform_generator.generate_rollback_plan(
                    changed_files=[f.filename for f in parsed_diff.terraform_files],
                    changed_resources=list(terraform_resources)
                )
                terraform_plan = tf_plan.plan_summary + "\n\n```bash\n" + tf_plan.rollback_script + "\n```"
            
            if self.helm_enabled and parsed_diff.has_helm_changes:
                logger.info("⎈ Generating Helm rollback plan...")
                helm_plan_obj = self.helm_generator.generate_rollback_plan(
                    changed_files=[f.filename for f in parsed_diff.helm_files],
                    chart_paths=[]
                )
                helm_plan = helm_plan_obj.plan_summary + "\n\n```bash\n" + helm_plan_obj.rollback_script + "\n```"
            
            if self.k8s_enabled and parsed_diff.has_k8s_changes:
                logger.info("☸️ Generating Kubernetes rollback plan...")
                k8s_plan = self._generate_k8s_plan(parsed_diff.k8s_files)
            
            # Create rollback workflow link
            rollback_link = self.github_client.create_workflow_dispatch_link(
                self.repo_name,
                self.pr_number
            )
            
            # Format comment
            risk_badge = self.risk_analyzer.get_risk_badge(risk_assessment.risk_level)
            comment = self.github_client.format_rollback_comment(
                risk_badge=risk_badge,
                risk_summary=risk_assessment.summary,
                affected_components=risk_assessment.affected_components,
                recommendations=risk_assessment.recommendations,
                terraform_plan=terraform_plan,
                helm_plan=helm_plan,
                k8s_plan=k8s_plan,
                rollback_link=rollback_link,
                pr_author=pr.user.login
            )
            
            # Post comment to PR
            logger.info("💬 Posting rollback plan to PR...")
            success = self.github_client.post_comment(pr, comment)
            
            if success:
                logger.info("✅ Timebomb analysis complete!")
                return 0
            else:
                logger.error("Failed to post comment")
                return 1
            
        except Exception as e:
            logger.error(f"Timebomb failed: {e}", exc_info=True)
            return 1
    
    def _generate_k8s_plan(self, k8s_files) -> str:
        """
        Generate Kubernetes rollback plan.
        
        Args:
            k8s_files: List of K8s file changes
            
        Returns:
            Formatted plan string
        """
        summary_lines = [
            "### Kubernetes Rollback Plan",
            "",
            f"**Files Changed:** {len(k8s_files)}",
            ""
        ]
        
        resources = []
        for file_change in k8s_files:
            extracted = self.diff_parser.extract_k8s_resources(file_change.patch)
            resources.extend(extracted)
        
        if resources:
            summary_lines.append("**Affected Resources:**")
            for resource in resources[:10]:
                kind = resource.get('kind', 'Unknown')
                name = resource.get('name', 'unknown')
                namespace = resource.get('namespace', 'default')
                summary_lines.append(f"- {kind}/{name} (namespace: {namespace})")
            
            if len(resources) > 10:
                summary_lines.append(f"... and {len(resources) - 10} more")
        
        summary_lines.append("")
        
        # Generate rollback script
        script = [
            "#!/bin/bash",
            "# Kubernetes Rollback Script",
            "set -euo pipefail",
            "",
            "echo '🧨 Rolling back Kubernetes resources...'",
            "",
        ]
        
        for file_change in k8s_files:
            script.extend([
                f"# Rollback {file_change.filename}",
                f"# Save current state",
                f"kubectl get -f {file_change.filename} -o yaml > {file_change.filename}.backup",
                "",
                f"# Apply previous version (requires git history)",
                f"git show HEAD~1:{file_change.filename} | kubectl apply -f -",
                "",
            ])
        
        script.append("echo '✅ Kubernetes rollback complete'")
        
        summary_lines.append("```bash")
        summary_lines.extend(script)
        summary_lines.append("```")
        
        return "\n".join(summary_lines)


def main():
    """Main entry point."""
    # Get configuration from environment
    github_token = os.getenv("GITHUB_TOKEN")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    pr_number = os.getenv("PR_NUMBER")
    repository = os.getenv("REPOSITORY")
    terraform_enabled = os.getenv("TERRAFORM_ENABLED", "true").lower() == "true"
    helm_enabled = os.getenv("HELM_ENABLED", "true").lower() == "true"
    k8s_enabled = os.getenv("K8S_ENABLED", "true").lower() == "true"
    
    # Validate required inputs
    if not github_token:
        logger.error("GITHUB_TOKEN environment variable is required")
        sys.exit(1)
    
    if not pr_number:
        logger.error("PR_NUMBER environment variable is required")
        sys.exit(1)
    
    if not repository:
        logger.error("REPOSITORY environment variable is required")
        sys.exit(1)
    
    try:
        pr_num = int(pr_number)
    except ValueError:
        logger.error(f"Invalid PR_NUMBER: {pr_number}")
        sys.exit(1)
    
    # Run orchestrator
    orchestrator = TimebombOrchestrator(
        github_token=github_token,
        openai_api_key=openai_api_key,
        repo_name=repository,
        pr_number=pr_num,
        terraform_enabled=terraform_enabled,
        helm_enabled=helm_enabled,
        k8s_enabled=k8s_enabled
    )
    
    exit_code = orchestrator.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

