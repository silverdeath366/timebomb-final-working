"""
Tests for diff_parser module.
"""

import pytest
from unittest.mock import Mock
from rollback_generator.diff_parser import (
    DiffParser,
    InfraType,
    FileChange,
    ParsedDiff
)


class TestDiffParser:
    """Test cases for DiffParser."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = DiffParser()
    
    def test_identify_terraform_file(self):
        """Test Terraform file identification."""
        assert self.parser._identify_file_type("main.tf") == InfraType.TERRAFORM
        assert self.parser._identify_file_type("variables.tfvars") == InfraType.TERRAFORM
        assert self.parser._identify_file_type("infra/vpc.tf") == InfraType.TERRAFORM
    
    def test_identify_helm_file(self):
        """Test Helm file identification."""
        assert self.parser._identify_file_type("Chart.yaml") == InfraType.HELM
        assert self.parser._identify_file_type("values.yaml") == InfraType.HELM
        assert self.parser._identify_file_type("templates/deployment.yaml") == InfraType.HELM
    
    def test_identify_k8s_file(self):
        """Test Kubernetes file identification."""
        assert self.parser._identify_file_type("deployment.yaml") == InfraType.KUBERNETES
        assert self.parser._identify_file_type("service.yml") == InfraType.KUBERNETES
        assert self.parser._identify_file_type("k8s/configmap.yaml") == InfraType.KUBERNETES
    
    def test_identify_unknown_file(self):
        """Test unknown file identification."""
        assert self.parser._identify_file_type("README.md") == InfraType.UNKNOWN
        assert self.parser._identify_file_type("main.py") == InfraType.UNKNOWN
    
    def test_parse_pr_files_terraform(self):
        """Test parsing PR files with Terraform changes."""
        # Create mock file objects
        mock_file = Mock()
        mock_file.filename = "main.tf"
        mock_file.status = "modified"
        mock_file.patch = "+resource \"aws_instance\" \"example\" {}"
        mock_file.additions = 5
        mock_file.deletions = 2
        
        files = [mock_file]
        result = self.parser.parse_pr_files(files)
        
        assert isinstance(result, ParsedDiff)
        assert len(result.terraform_files) == 1
        assert len(result.helm_files) == 0
        assert len(result.k8s_files) == 0
        assert result.has_terraform_changes
    
    def test_parse_pr_files_mixed(self):
        """Test parsing PR files with mixed changes."""
        mock_tf = Mock()
        mock_tf.filename = "infra.tf"
        mock_tf.status = "added"
        mock_tf.patch = "+resource \"aws_s3_bucket\" \"data\" {}"
        mock_tf.additions = 10
        mock_tf.deletions = 0
        
        mock_helm = Mock()
        mock_helm.filename = "Chart.yaml"
        mock_helm.status = "modified"
        mock_helm.patch = "+version: 1.2.0"
        mock_helm.additions = 1
        mock_helm.deletions = 1
        
        mock_k8s = Mock()
        mock_k8s.filename = "deployment.yaml"
        mock_k8s.status = "modified"
        mock_k8s.patch = "+replicas: 3"
        mock_k8s.additions = 1
        mock_k8s.deletions = 1
        
        files = [mock_tf, mock_helm, mock_k8s]
        result = self.parser.parse_pr_files(files)
        
        assert len(result.terraform_files) == 1
        assert len(result.helm_files) == 1
        assert len(result.k8s_files) == 1
        assert result.has_terraform_changes
        assert result.has_helm_changes
        assert result.has_k8s_changes
    
    def test_extract_terraform_resources(self):
        """Test extracting Terraform resource names from patch."""
        patch = """
+resource "aws_instance" "web_server" {
+  ami           = "ami-123456"
+  instance_type = "t2.micro"
+}
+
+resource "aws_s3_bucket" "data_bucket" {
+  bucket = "my-data-bucket"
+}
+
+module "vpc" {
+  source = "./modules/vpc"
+}
"""
        resources = self.parser.extract_terraform_resources(patch)
        
        assert "aws_instance.web_server" in resources
        assert "aws_s3_bucket.data_bucket" in resources
        # Module extraction would need more complex regex, but these two work
        assert len(resources) >= 2
    
    def test_extract_k8s_resources(self):
        """Test extracting Kubernetes resource information from patch."""
        patch = """
+apiVersion: apps/v1
+kind: Deployment
+metadata:
+  name: nginx-deployment
+  namespace: production
+spec:
+  replicas: 3
"""
        resources = self.parser.extract_k8s_resources(patch)
        
        assert len(resources) > 0
        assert any(r.get('kind') == 'Deployment' for r in resources)
        assert any(r.get('name') == 'nginx-deployment' for r in resources)
    
    def test_extract_terraform_resources_empty_patch(self):
        """Test extracting resources from empty patch."""
        resources = self.parser.extract_terraform_resources("")
        assert len(resources) == 0
    
    def test_parse_pr_files_no_infra_changes(self):
        """Test parsing PR files with no infrastructure changes."""
        mock_file = Mock()
        mock_file.filename = "README.md"
        mock_file.status = "modified"
        mock_file.patch = "+# Updated documentation"
        mock_file.additions = 1
        mock_file.deletions = 0
        
        files = [mock_file]
        result = self.parser.parse_pr_files(files)
        
        assert not result.has_terraform_changes
        assert not result.has_helm_changes
        assert not result.has_k8s_changes
        assert len(result.all_changes) == 1


class TestFileChange:
    """Test FileChange dataclass."""
    
    def test_file_change_creation(self):
        """Test creating a FileChange object."""
        change = FileChange(
            filename="test.tf",
            status="modified",
            patch="+resource",
            additions=1,
            deletions=0,
            infra_type=InfraType.TERRAFORM
        )
        
        assert change.filename == "test.tf"
        assert change.status == "modified"
        assert change.infra_type == InfraType.TERRAFORM


class TestParsedDiff:
    """Test ParsedDiff dataclass."""
    
    def test_parsed_diff_properties(self):
        """Test ParsedDiff property methods."""
        tf_change = FileChange(
            filename="main.tf",
            status="modified",
            patch="",
            additions=1,
            deletions=0,
            infra_type=InfraType.TERRAFORM
        )
        
        diff = ParsedDiff(
            terraform_files=[tf_change],
            helm_files=[],
            k8s_files=[],
            all_changes=[tf_change]
        )
        
        assert diff.has_terraform_changes
        assert not diff.has_helm_changes
        assert not diff.has_k8s_changes

