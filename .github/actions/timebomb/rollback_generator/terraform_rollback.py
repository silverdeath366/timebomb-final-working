"""
Generate rollback plans for Terraform changes.
"""

import logging
import subprocess
import json
from typing import Dict, List, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class TerraformRollbackPlan:
    """Terraform rollback plan details."""
    resources_to_restore: List[str]
    resources_to_destroy: List[str]
    rollback_script: str
    plan_summary: str


class TerraformRollbackGenerator:
    """Generates rollback plans for Terraform changes."""
    
    def __init__(self, workspace_path: str = "."):
        """
        Initialize Terraform rollback generator.
        
        Args:
            workspace_path: Path to Terraform workspace
        """
        self.workspace_path = workspace_path
        self.logger = logging.getLogger(__name__)
    
    def generate_rollback_plan(
        self,
        changed_files: List[str],
        changed_resources: List[str]
    ) -> TerraformRollbackPlan:
        """
        Generate a rollback plan for Terraform changes.
        
        Args:
            changed_files: List of changed .tf files
            changed_resources: List of resource identifiers
            
        Returns:
            TerraformRollbackPlan object
        """
        self.logger.info(f"Generating Terraform rollback for {len(changed_resources)} resources")
        
        # Categorize resources
        resources_to_restore = []
        resources_to_destroy = []
        
        for resource in changed_resources:
            # Simple heuristic: if it's a new resource, it should be destroyed
            # If it's modified, it should be restored to previous state
            # In reality, we'd inspect terraform plan output
            resources_to_destroy.append(resource)
        
        # Generate rollback script
        rollback_script = self._generate_rollback_script(
            resources_to_restore,
            resources_to_destroy
        )
        
        plan_summary = self._generate_summary(
            changed_files,
            resources_to_restore,
            resources_to_destroy
        )
        
        return TerraformRollbackPlan(
            resources_to_restore=resources_to_restore,
            resources_to_destroy=resources_to_destroy,
            rollback_script=rollback_script,
            plan_summary=plan_summary
        )
    
    def _generate_rollback_script(
        self,
        restore: List[str],
        destroy: List[str]
    ) -> str:
        """
        Generate the actual rollback script.
        
        Args:
            restore: Resources to restore
            destroy: Resources to destroy
            
        Returns:
            Shell script content
        """
        script_lines = [
            "#!/bin/bash",
            "# Timebomb Terraform Rollback Script",
            "# Generated automatically - review before executing",
            "",
            "set -euo pipefail",
            "",
            "echo '🧨 Starting Terraform rollback...'",
            "",
            "# Initialize Terraform",
            "terraform init -input=false",
            "",
        ]
        
        if destroy:
            script_lines.extend([
                "# Destroy newly created resources",
                "echo '⚠️  Destroying new resources...'",
            ])
            
            for resource in destroy:
                script_lines.append(
                    f"terraform destroy -target={resource} -auto-approve || echo 'Failed to destroy {resource}'"
                )
            
            script_lines.append("")
        
        if restore:
            script_lines.extend([
                "# Restore modified resources to previous state",
                "echo '♻️  Restoring modified resources...'",
                "# This requires having the previous state backed up",
                "# terraform apply -auto-approve previous_state.tfplan",
                "",
            ])
        
        script_lines.extend([
            "echo '✅ Rollback completed'",
            "echo '📊 Verify with: terraform plan'",
        ])
        
        return "\n".join(script_lines)
    
    def _generate_summary(
        self,
        files: List[str],
        restore: List[str],
        destroy: List[str]
    ) -> str:
        """
        Generate a human-readable summary.
        
        Args:
            files: Changed files
            restore: Resources to restore
            destroy: Resources to destroy
            
        Returns:
            Summary text
        """
        summary_lines = [
            "### Terraform Rollback Plan",
            "",
            f"**Files Changed:** {len(files)}",
        ]
        
        if files:
            summary_lines.append("```")
            for f in files[:5]:  # Limit to first 5
                summary_lines.append(f"- {f}")
            if len(files) > 5:
                summary_lines.append(f"... and {len(files) - 5} more")
            summary_lines.append("```")
        
        summary_lines.append("")
        
        if destroy:
            summary_lines.append(f"**Resources to Destroy:** {len(destroy)}")
            summary_lines.append("```terraform")
            for r in destroy[:10]:
                summary_lines.append(f"- {r}")
            if len(destroy) > 10:
                summary_lines.append(f"... and {len(destroy) - 10} more")
            summary_lines.append("```")
        
        if restore:
            summary_lines.append(f"**Resources to Restore:** {len(restore)}")
            summary_lines.append("```terraform")
            for r in restore[:10]:
                summary_lines.append(f"- {r}")
            summary_lines.append("```")
        
        return "\n".join(summary_lines)
    
    def get_terraform_plan(self) -> Optional[Dict]:
        """
        Execute terraform plan and return parsed output.
        
        Returns:
            Parsed plan output or None if error
        """
        try:
            result = subprocess.run(
                ["terraform", "plan", "-json"],
                cwd=self.workspace_path,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                self.logger.error(f"Terraform plan failed: {result.stderr}")
                return None
            
            # Parse JSON lines output
            plan_data = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    try:
                        plan_data.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
            
            return {"plan": plan_data}
            
        except subprocess.TimeoutExpired:
            self.logger.error("Terraform plan timed out")
            return None
        except FileNotFoundError:
            self.logger.warning("Terraform CLI not found")
            return None
        except Exception as e:
            self.logger.error(f"Error running terraform plan: {e}")
            return None

