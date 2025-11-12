"""
Parse PR diffs and identify infrastructure changes.
"""

import logging
import re
from dataclasses import dataclass
from typing import List, Dict, Set
from enum import Enum

logger = logging.getLogger(__name__)


class InfraType(Enum):
    """Types of infrastructure files."""
    TERRAFORM = "terraform"
    HELM = "helm"
    KUBERNETES = "kubernetes"
    UNKNOWN = "unknown"


@dataclass
class FileChange:
    """Represents a file change in a PR."""
    filename: str
    status: str  # added, modified, removed
    patch: str
    additions: int
    deletions: int
    infra_type: InfraType


@dataclass
class ParsedDiff:
    """Parsed diff information."""
    terraform_files: List[FileChange]
    helm_files: List[FileChange]
    k8s_files: List[FileChange]
    all_changes: List[FileChange]
    
    @property
    def has_terraform_changes(self) -> bool:
        return len(self.terraform_files) > 0
    
    @property
    def has_helm_changes(self) -> bool:
        return len(self.helm_files) > 0
    
    @property
    def has_k8s_changes(self) -> bool:
        return len(self.k8s_files) > 0


class DiffParser:
    """Parses GitHub PR diffs and identifies infrastructure changes."""
    
    TERRAFORM_PATTERNS = [r"\.tf$", r"\.tfvars$"]
    HELM_PATTERNS = [r"Chart\.yaml$", r"values\.yaml$", r"templates/.*\.yaml$"]
    K8S_PATTERNS = [r"\.yaml$", r"\.yml$"]
    
    def __init__(self):
        """Initialize the diff parser."""
        self.logger = logging.getLogger(__name__)
    
    def parse_pr_files(self, files) -> ParsedDiff:
        """
        Parse files from a GitHub PR.
        
        Args:
            files: List of GitHub file objects from PR
            
        Returns:
            ParsedDiff object with categorized changes
        """
        terraform_files = []
        helm_files = []
        k8s_files = []
        all_changes = []
        
        for file in files:
            infra_type = self._identify_file_type(file.filename)
            
            file_change = FileChange(
                filename=file.filename,
                status=file.status,
                patch=file.patch or "",
                additions=file.additions,
                deletions=file.deletions,
                infra_type=infra_type
            )
            
            all_changes.append(file_change)
            
            if infra_type == InfraType.TERRAFORM:
                terraform_files.append(file_change)
                self.logger.info(f"Detected Terraform file: {file.filename}")
            elif infra_type == InfraType.HELM:
                helm_files.append(file_change)
                self.logger.info(f"Detected Helm file: {file.filename}")
            elif infra_type == InfraType.KUBERNETES:
                k8s_files.append(file_change)
                self.logger.info(f"Detected Kubernetes file: {file.filename}")
        
        return ParsedDiff(
            terraform_files=terraform_files,
            helm_files=helm_files,
            k8s_files=k8s_files,
            all_changes=all_changes
        )
    
    def _identify_file_type(self, filename: str) -> InfraType:
        """
        Identify the type of infrastructure file.
        
        Args:
            filename: Name of the file
            
        Returns:
            InfraType enum value
        """
        # Check Terraform first (most specific)
        for pattern in self.TERRAFORM_PATTERNS:
            if re.search(pattern, filename):
                return InfraType.TERRAFORM
        
        # Check Helm patterns
        for pattern in self.HELM_PATTERNS:
            if re.search(pattern, filename):
                return InfraType.HELM
        
        # Check K8s patterns (least specific)
        for pattern in self.K8S_PATTERNS:
            if re.search(pattern, filename):
                # Exclude Helm files that also match .yaml
                if not any(re.search(p, filename) for p in self.HELM_PATTERNS):
                    return InfraType.KUBERNETES
        
        return InfraType.UNKNOWN
    
    def extract_terraform_resources(self, patch: str) -> Set[str]:
        """
        Extract resource names from Terraform patch.
        
        Args:
            patch: Git diff patch
            
        Returns:
            Set of resource identifiers
        """
        resources = set()
        
        # Match: resource "type" "name" or module "name"
        resource_pattern = r'^[+\-]\s*(resource|module)\s+"([^"]+)"\s+"([^"]+)"'
        
        for line in patch.split('\n'):
            match = re.search(resource_pattern, line)
            if match:
                resource_type = match.group(1)
                if resource_type == "resource":
                    resources.add(f"{match.group(2)}.{match.group(3)}")
                else:
                    resources.add(f"module.{match.group(3)}")
        
        return resources
    
    def extract_k8s_resources(self, patch: str) -> List[Dict[str, str]]:
        """
        Extract Kubernetes resource information from patch.
        
        Args:
            patch: Git diff patch
            
        Returns:
            List of dicts with kind, name, namespace
        """
        resources = []
        current_resource = {}
        
        for line in patch.split('\n'):
            # Look for added/modified lines
            if line.startswith('+'):
                line = line[1:].strip()
                
                if line.startswith('kind:'):
                    current_resource['kind'] = line.split(':', 1)[1].strip()
                elif line.startswith('name:') and 'metadata' in patch:
                    current_resource['name'] = line.split(':', 1)[1].strip()
                elif line.startswith('namespace:'):
                    current_resource['namespace'] = line.split(':', 1)[1].strip()
                
                # When we have kind and name, add to resources
                if 'kind' in current_resource and 'name' in current_resource:
                    if current_resource not in resources:
                        resources.append(current_resource.copy())
                    current_resource = {}
        
        return resources

