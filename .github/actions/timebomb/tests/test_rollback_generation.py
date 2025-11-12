"""
Tests for rollback generation modules.
"""

import pytest
from unittest.mock import Mock, patch, mock_open
from rollback_generator.terraform_rollback import (
    TerraformRollbackGenerator,
    TerraformRollbackPlan
)
from rollback_generator.helm_rollback import (
    HelmRollbackGenerator,
    HelmRollbackPlan
)


class TestTerraformRollbackGenerator:
    """Test cases for TerraformRollbackGenerator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = TerraformRollbackGenerator()
    
    def test_initialization(self):
        """Test generator initialization."""
        gen = TerraformRollbackGenerator(workspace_path="/tmp/test")
        assert gen.workspace_path == "/tmp/test"
    
    def test_generate_rollback_plan(self):
        """Test generating a Terraform rollback plan."""
        changed_files = ["main.tf", "variables.tf"]
        changed_resources = [
            "aws_instance.web_server",
            "aws_s3_bucket.data"
        ]
        
        plan = self.generator.generate_rollback_plan(
            changed_files=changed_files,
            changed_resources=changed_resources
        )
        
        assert isinstance(plan, TerraformRollbackPlan)
        assert len(plan.resources_to_destroy) == 2
        assert "#!/bin/bash" in plan.rollback_script
        assert "terraform" in plan.rollback_script
        assert "Terraform Rollback Plan" in plan.plan_summary
    
    def test_generate_rollback_script(self):
        """Test rollback script generation."""
        script = self.generator._generate_rollback_script(
            restore=[],
            destroy=["aws_instance.test"]
        )
        
        assert "#!/bin/bash" in script
        assert "set -euo pipefail" in script
        assert "terraform destroy" in script
        assert "aws_instance.test" in script
    
    def test_generate_summary(self):
        """Test summary generation."""
        files = ["main.tf", "vpc.tf"]
        resources_to_destroy = ["aws_instance.web", "aws_s3_bucket.data"]
        
        summary = self.generator._generate_summary(
            files=files,
            restore=[],
            destroy=resources_to_destroy
        )
        
        assert "Terraform Rollback Plan" in summary
        assert "Files Changed:** 2" in summary
        assert "aws_instance.web" in summary
    
    def test_generate_summary_many_files(self):
        """Test summary generation with many files."""
        many_files = [f"file{i}.tf" for i in range(10)]
        
        summary = self.generator._generate_summary(
            files=many_files,
            restore=[],
            destroy=["resource.test"]
        )
        
        assert "Files Changed:** 10" in summary
        assert "... and 5 more" in summary
    
    @patch('subprocess.run')
    def test_get_terraform_plan_success(self, mock_run):
        """Test getting Terraform plan successfully."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '{"type":"plan"}\n{"type":"apply"}'
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        
        plan = self.generator.get_terraform_plan()
        
        assert plan is not None
        assert "plan" in plan
    
    @patch('subprocess.run')
    def test_get_terraform_plan_failure(self, mock_run):
        """Test handling Terraform plan failure."""
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stderr = "Error: Invalid configuration"
        mock_run.return_value = mock_result
        
        plan = self.generator.get_terraform_plan()
        
        assert plan is None
    
    @patch('subprocess.run')
    def test_get_terraform_plan_not_installed(self, mock_run):
        """Test handling when Terraform is not installed."""
        mock_run.side_effect = FileNotFoundError()
        
        plan = self.generator.get_terraform_plan()
        
        assert plan is None


class TestHelmRollbackGenerator:
    """Test cases for HelmRollbackGenerator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = HelmRollbackGenerator()
    
    def test_initialization(self):
        """Test generator initialization."""
        gen = HelmRollbackGenerator()
        assert gen is not None
    
    def test_generate_rollback_plan(self):
        """Test generating a Helm rollback plan."""
        changed_files = ["Chart.yaml", "values.yaml"]
        
        plan = self.generator.generate_rollback_plan(
            changed_files=changed_files,
            chart_paths=[]
        )
        
        assert isinstance(plan, HelmRollbackPlan)
        assert len(plan.releases) > 0
        assert "#!/bin/bash" in plan.rollback_script
        assert "helm rollback" in plan.rollback_script
        assert "Helm Rollback Plan" in plan.plan_summary
    
    def test_extract_releases(self):
        """Test extracting release names from files."""
        files = ["charts/myapp/Chart.yaml"]
        releases = self.generator._extract_releases(files)
        
        assert len(releases) > 0
    
    def test_analyze_changes(self):
        """Test analyzing what changed in Helm files."""
        files = [
            "values.yaml",
            "Chart.yaml",
            "templates/deployment.yaml"
        ]
        
        changes = self.generator._analyze_changes(files)
        
        assert "values" in changes
        assert "chart" in changes
        assert any("template" in key for key in changes.keys())
    
    def test_generate_rollback_script_single_release(self):
        """Test generating rollback script for single release."""
        script = self.generator._generate_rollback_script(["myapp"])
        
        assert "#!/bin/bash" in script
        assert "helm rollback myapp" in script
        assert "helm history myapp" in script
    
    def test_generate_rollback_script_multiple_releases(self):
        """Test generating rollback script for multiple releases."""
        script = self.generator._generate_rollback_script(
            ["app1", "app2"]
        )
        
        assert "helm rollback app1" in script
        assert "helm rollback app2" in script
    
    def test_generate_summary(self):
        """Test summary generation."""
        files = ["Chart.yaml", "values.yaml"]
        releases = ["myapp"]
        changes = {"values": "Configuration values modified"}
        
        summary = self.generator._generate_summary(
            files=files,
            releases=releases,
            changes=changes
        )
        
        assert "Helm Rollback Plan" in summary
        assert "myapp" in summary
        assert "Configuration values modified" in summary
    
    @patch('subprocess.run')
    def test_get_helm_releases_success(self, mock_run):
        """Test getting Helm releases successfully."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = '[{"name":"app1","status":"deployed"}]'
        mock_run.return_value = mock_result
        
        releases = self.generator.get_helm_releases()
        
        assert releases is not None
    
    @patch('subprocess.run')
    def test_get_helm_releases_failure(self, mock_run):
        """Test handling Helm list failure."""
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stderr = "Error: Kubernetes cluster unreachable"
        mock_run.return_value = mock_result
        
        releases = self.generator.get_helm_releases()
        
        assert releases is None
    
    @patch('subprocess.run')
    def test_get_helm_releases_not_installed(self, mock_run):
        """Test handling when Helm is not installed."""
        mock_run.side_effect = FileNotFoundError()
        
        releases = self.generator.get_helm_releases()
        
        assert releases is None


class TestTerraformRollbackPlan:
    """Test TerraformRollbackPlan dataclass."""
    
    def test_plan_creation(self):
        """Test creating a rollback plan."""
        plan = TerraformRollbackPlan(
            resources_to_restore=["resource.a"],
            resources_to_destroy=["resource.b"],
            rollback_script="#!/bin/bash\necho test",
            plan_summary="Test summary"
        )
        
        assert len(plan.resources_to_destroy) == 1
        assert "#!/bin/bash" in plan.rollback_script


class TestHelmRollbackPlan:
    """Test HelmRollbackPlan dataclass."""
    
    def test_plan_creation(self):
        """Test creating a Helm rollback plan."""
        plan = HelmRollbackPlan(
            releases=["app1", "app2"],
            rollback_script="#!/bin/bash\nhelm rollback",
            plan_summary="Test Helm rollback",
            chart_changes={"values": "Changed"}
        )
        
        assert len(plan.releases) == 2
        assert "Changed" in plan.chart_changes["values"]

