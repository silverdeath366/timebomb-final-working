"""
Tests for risk_analyzer module.
"""

import pytest
from unittest.mock import Mock, patch
from rollback_generator.risk_analyzer import (
    RiskAnalyzer,
    RiskLevel,
    RiskAssessment
)


class TestRiskAnalyzer:
    """Test cases for RiskAnalyzer."""
    
    def setup_method(self):
        """Set up test fixtures."""
        # Don't provide API key to test fallback mode
        self.analyzer = RiskAnalyzer(api_key=None)
    
    def test_initialization_without_api_key(self):
        """Test initialization without OpenAI API key."""
        analyzer = RiskAnalyzer(api_key=None)
        assert not analyzer.enabled
        assert analyzer.client is None
    
    def test_fallback_analysis_low_risk(self):
        """Test fallback analysis for low risk changes."""
        result = self.analyzer._fallback_analysis(
            terraform_files=["main.tf"],
            helm_files=[],
            k8s_files=[]
        )
        
        assert isinstance(result, RiskAssessment)
        assert result.risk_level == RiskLevel.LOW
        assert "Terraform infrastructure" in result.affected_components
        assert len(result.recommendations) > 0
    
    def test_fallback_analysis_medium_risk(self):
        """Test fallback analysis for medium risk changes."""
        result = self.analyzer._fallback_analysis(
            terraform_files=["main.tf", "vpc.tf", "rds.tf", "s3.tf", "iam.tf"],
            helm_files=["Chart.yaml"],
            k8s_files=[]
        )
        
        assert result.risk_level == RiskLevel.MEDIUM
        assert len(result.affected_components) == 2
    
    def test_fallback_analysis_high_risk(self):
        """Test fallback analysis for high risk changes."""
        many_files = [f"file{i}.tf" for i in range(15)]
        result = self.analyzer._fallback_analysis(
            terraform_files=many_files,
            helm_files=[],
            k8s_files=[]
        )
        
        assert result.risk_level == RiskLevel.HIGH
    
    def test_analyze_changes_calls_fallback(self):
        """Test that analyze_changes uses fallback when AI is disabled."""
        result = self.analyzer.analyze_changes(
            terraform_files=["main.tf"],
            helm_files=[],
            k8s_files=[],
            diff_content="sample diff"
        )
        
        assert isinstance(result, RiskAssessment)
        assert result.risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH]
    
    def test_get_risk_badge_low(self):
        """Test risk badge generation for low risk."""
        badge = self.analyzer.get_risk_badge(RiskLevel.LOW)
        assert "Low" in badge
        assert "green" in badge
    
    def test_get_risk_badge_medium(self):
        """Test risk badge generation for medium risk."""
        badge = self.analyzer.get_risk_badge(RiskLevel.MEDIUM)
        assert "Medium" in badge
        assert "yellow" in badge
    
    def test_get_risk_badge_high(self):
        """Test risk badge generation for high risk."""
        badge = self.analyzer.get_risk_badge(RiskLevel.HIGH)
        assert "High" in badge
        assert "orange" in badge
    
    def test_get_risk_badge_critical(self):
        """Test risk badge generation for critical risk."""
        badge = self.analyzer.get_risk_badge(RiskLevel.CRITICAL)
        assert "Critical" in badge
        assert "red" in badge
    
    @patch('rollback_generator.risk_analyzer.OpenAI')
    def test_ai_analysis_with_mock(self, mock_openai_class):
        """Test AI analysis with mocked OpenAI client."""
        # Create a mock response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = """
RISK_LEVEL: HIGH
SUMMARY: Significant infrastructure changes detected
AFFECTED_COMPONENTS: AWS VPC, RDS Database, S3 Buckets
BLAST_RADIUS: Production environment, multiple availability zones
RECOMMENDATIONS:
- Test thoroughly in staging environment
- Plan for maintenance window
- Have rollback plan ready
- Monitor metrics closely
- Notify on-call team
"""
        
        # Mock the OpenAI client
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai_class.return_value = mock_client
        
        # Create analyzer with API key
        analyzer = RiskAnalyzer(api_key="test-key")
        analyzer.client = mock_client
        analyzer.enabled = True
        
        result = analyzer._ai_analysis(
            terraform_files=["vpc.tf", "rds.tf"],
            helm_files=[],
            k8s_files=[],
            diff_content="sample diff"
        )
        
        assert result.risk_level == RiskLevel.HIGH
        assert "infrastructure changes" in result.summary.lower()
        assert len(result.recommendations) >= 3
    
    def test_parse_ai_response(self):
        """Test parsing AI response text."""
        response_text = """
RISK_LEVEL: MEDIUM
SUMMARY: Database configuration changes
AFFECTED_COMPONENTS: PostgreSQL, Redis Cache
BLAST_RADIUS: Backend services only
RECOMMENDATIONS:
- Backup database before changes
- Test connection strings
- Monitor query performance
"""
        
        result = self.analyzer._parse_ai_response(
            response_text,
            terraform_files=["database.tf"],
            helm_files=[],
            k8s_files=[]
        )
        
        assert result.risk_level == RiskLevel.MEDIUM
        assert "Database" in result.summary
        assert "PostgreSQL" in result.affected_components
        assert len(result.recommendations) == 3
    
    def test_build_analysis_prompt(self):
        """Test building the AI analysis prompt."""
        prompt = self.analyzer._build_analysis_prompt(
            terraform_files=["main.tf"],
            helm_files=["Chart.yaml"],
            k8s_files=["deployment.yaml"],
            diff="sample diff content"
        )
        
        assert "Terraform" in prompt
        assert "Helm" in prompt
        assert "Kubernetes" in prompt
        assert "RISK_LEVEL" in prompt
        assert "sample diff content" in prompt


class TestRiskAssessment:
    """Test RiskAssessment dataclass."""
    
    def test_risk_assessment_creation(self):
        """Test creating a RiskAssessment object."""
        assessment = RiskAssessment(
            risk_level=RiskLevel.HIGH,
            summary="Test summary",
            affected_components=["Component A", "Component B"],
            blast_radius="Wide",
            recommendations=["Rec 1", "Rec 2"],
            change_description="Changes to infrastructure"
        )
        
        assert assessment.risk_level == RiskLevel.HIGH
        assert len(assessment.affected_components) == 2
        assert len(assessment.recommendations) == 2

