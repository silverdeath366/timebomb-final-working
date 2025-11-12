"""
Generate rollback plans for Helm chart changes.
"""

import logging
import subprocess
import yaml
from typing import List, Optional, Dict
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class HelmRollbackPlan:
    """Helm rollback plan details."""
    releases: List[str]
    rollback_script: str
    plan_summary: str
    chart_changes: Dict[str, str]


class HelmRollbackGenerator:
    """Generates rollback plans for Helm changes."""
    
    def __init__(self):
        """Initialize Helm rollback generator."""
        self.logger = logging.getLogger(__name__)
    
    def generate_rollback_plan(
        self,
        changed_files: List[str],
        chart_paths: List[str]
    ) -> HelmRollbackPlan:
        """
        Generate a rollback plan for Helm changes.
        
        Args:
            changed_files: List of changed Helm files
            chart_paths: Paths to Helm charts
            
        Returns:
            HelmRollbackPlan object
        """
        self.logger.info(f"Generating Helm rollback for {len(changed_files)} files")
        
        # Extract release names from Chart.yaml files
        releases = self._extract_releases(changed_files)
        
        # Identify what changed
        chart_changes = self._analyze_changes(changed_files)
        
        # Generate rollback script
        rollback_script = self._generate_rollback_script(releases)
        
        # Generate summary
        plan_summary = self._generate_summary(changed_files, releases, chart_changes)
        
        return HelmRollbackPlan(
            releases=releases,
            rollback_script=rollback_script,
            plan_summary=plan_summary,
            chart_changes=chart_changes
        )
    
    def _extract_releases(self, files: List[str]) -> List[str]:
        """
        Extract Helm release names from changed files.
        
        Args:
            files: List of file paths
            
        Returns:
            List of release names
        """
        releases = []
        
        for file_path in files:
            if "Chart.yaml" in file_path:
                try:
                    with open(file_path, 'r') as f:
                        chart_data = yaml.safe_load(f)
                        if chart_data and 'name' in chart_data:
                            releases.append(chart_data['name'])
                except Exception as e:
                    self.logger.warning(f"Could not parse {file_path}: {e}")
                    # Extract from path as fallback
                    parts = file_path.split('/')
                    if len(parts) > 1:
                        releases.append(parts[-2])
        
        # If no releases found, use generic name
        if not releases:
            releases = ["app-release"]
        
        return list(set(releases))
    
    def _analyze_changes(self, files: List[str]) -> Dict[str, str]:
        """
        Analyze what changed in Helm files.
        
        Args:
            files: List of changed files
            
        Returns:
            Dict mapping file types to change descriptions
        """
        changes = {}
        
        for file_path in files:
            if "values.yaml" in file_path:
                changes["values"] = "Configuration values modified"
            elif "Chart.yaml" in file_path:
                changes["chart"] = "Chart metadata updated"
            elif "templates/" in file_path:
                template_name = file_path.split("/")[-1]
                changes[f"template_{template_name}"] = f"Template {template_name} modified"
        
        return changes
    
    def _generate_rollback_script(self, releases: List[str]) -> str:
        """
        Generate Helm rollback script.
        
        Args:
            releases: List of Helm releases
            
        Returns:
            Shell script content
        """
        script_lines = [
            "#!/bin/bash",
            "# Timebomb Helm Rollback Script",
            "# Generated automatically - review before executing",
            "",
            "set -euo pipefail",
            "",
            "echo '🧨 Starting Helm rollback...'",
            "",
        ]
        
        for release in releases:
            script_lines.extend([
                f"# Rollback release: {release}",
                f"echo '♻️  Rolling back {release}...'",
                "",
                f"# Get current revision",
                f"CURRENT_REV=$(helm history {release} --max 1 -o json | jq -r '.[0].revision')",
                f"PREVIOUS_REV=$((CURRENT_REV - 1))",
                "",
                f"if [ $PREVIOUS_REV -lt 1 ]; then",
                f"  echo '⚠️  No previous revision found for {release}'",
                f"  exit 1",
                f"fi",
                "",
                f"# Perform rollback",
                f"helm rollback {release} $PREVIOUS_REV --wait --timeout 5m",
                "",
                f"# Verify rollback",
                f"helm status {release}",
                "",
            ])
        
        script_lines.extend([
            "echo '✅ Helm rollback completed'",
        ])
        
        return "\n".join(script_lines)
    
    def _generate_summary(
        self,
        files: List[str],
        releases: List[str],
        changes: Dict[str, str]
    ) -> str:
        """
        Generate human-readable summary.
        
        Args:
            files: Changed files
            releases: Helm releases
            changes: Change descriptions
            
        Returns:
            Summary text
        """
        summary_lines = [
            "### Helm Rollback Plan",
            "",
            f"**Affected Releases:** {', '.join(releases)}",
            "",
            "**Changes Detected:**",
        ]
        
        for change_type, description in changes.items():
            summary_lines.append(f"- {description}")
        
        summary_lines.extend([
            "",
            "**Rollback Method:**",
            "```bash",
            f"helm rollback <release> <previous-revision>",
            "```",
            "",
            "**Files Changed:**",
            "```"
        ])
        
        for f in files[:5]:
            summary_lines.append(f"- {f}")
        if len(files) > 5:
            summary_lines.append(f"... and {len(files) - 5} more")
        
        summary_lines.append("```")
        
        return "\n".join(summary_lines)
    
    def get_helm_releases(self, namespace: str = "default") -> Optional[List[Dict]]:
        """
        Get list of Helm releases.
        
        Args:
            namespace: Kubernetes namespace
            
        Returns:
            List of release info dicts or None
        """
        try:
            result = subprocess.run(
                ["helm", "list", "-n", namespace, "-o", "json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                self.logger.error(f"Helm list failed: {result.stderr}")
                return None
            
            return yaml.safe_load(result.stdout) or []
            
        except FileNotFoundError:
            self.logger.warning("Helm CLI not found")
            return None
        except Exception as e:
            self.logger.error(f"Error getting helm releases: {e}")
            return None

