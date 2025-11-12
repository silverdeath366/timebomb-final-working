"""
AI-powered risk analysis for infrastructure changes.
"""

import logging
import os
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import Enum

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Risk level categories."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class RiskAssessment:
    """Risk assessment results."""
    risk_level: RiskLevel
    summary: str
    affected_components: List[str]
    blast_radius: str
    recommendations: List[str]
    change_description: str


class RiskAnalyzer:
    """Analyzes infrastructure changes and assesses risk using AI."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize risk analyzer.
        
        Args:
            api_key: OpenAI API key (falls back to env var)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.logger = logging.getLogger(__name__)
        
        if OpenAI and self.api_key:
            self.client = OpenAI(api_key=self.api_key)
            self.enabled = True
        else:
            self.client = None
            self.enabled = False
            if not OpenAI:
                self.logger.warning("OpenAI package not installed")
            else:
                self.logger.warning("OpenAI API key not provided")
    
    def analyze_changes(
        self,
        terraform_files: List[str],
        helm_files: List[str],
        k8s_files: List[str],
        diff_content: str
    ) -> RiskAssessment:
        """
        Analyze infrastructure changes and assess risk.
        
        Args:
            terraform_files: List of changed Terraform files
            helm_files: List of changed Helm files
            k8s_files: List of changed K8s files
            diff_content: Full diff content
            
        Returns:
            RiskAssessment object
        """
        if not self.enabled:
            return self._fallback_analysis(
                terraform_files,
                helm_files,
                k8s_files
            )
        
        try:
            return self._ai_analysis(
                terraform_files,
                helm_files,
                k8s_files,
                diff_content
            )
        except Exception as e:
            self.logger.error(f"AI analysis failed: {e}")
            return self._fallback_analysis(
                terraform_files,
                helm_files,
                k8s_files
            )
    
    def _ai_analysis(
        self,
        terraform_files: List[str],
        helm_files: List[str],
        k8s_files: List[str],
        diff_content: str
    ) -> RiskAssessment:
        """
        Perform AI-powered risk analysis.
        
        Args:
            terraform_files: Terraform files
            helm_files: Helm files
            k8s_files: K8s files
            diff_content: Diff content
            
        Returns:
            RiskAssessment object
        """
        # Truncate diff if too long (max 8000 chars)
        truncated_diff = diff_content[:8000]
        if len(diff_content) > 8000:
            truncated_diff += "\n... (truncated)"
        
        prompt = self._build_analysis_prompt(
            terraform_files,
            helm_files,
            k8s_files,
            truncated_diff
        )
        
        self.logger.info("Requesting AI risk analysis...")
        
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert DevOps engineer analyzing infrastructure changes for risk assessment."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=1000
        )
        
        analysis_text = response.choices[0].message.content
        
        # Parse the AI response
        return self._parse_ai_response(
            analysis_text,
            terraform_files,
            helm_files,
            k8s_files
        )
    
    def _build_analysis_prompt(
        self,
        terraform_files: List[str],
        helm_files: List[str],
        k8s_files: List[str],
        diff: str
    ) -> str:
        """Build the AI prompt for analysis."""
        prompt_parts = [
            "Analyze the following infrastructure changes and provide a risk assessment.",
            "",
            "Changed Files:",
        ]
        
        if terraform_files:
            prompt_parts.append(f"- Terraform: {', '.join(terraform_files)}")
        if helm_files:
            prompt_parts.append(f"- Helm: {', '.join(helm_files)}")
        if k8s_files:
            prompt_parts.append(f"- Kubernetes: {', '.join(k8s_files)}")
        
        prompt_parts.extend([
            "",
            "Diff Content:",
            "```",
            diff,
            "```",
            "",
            "Please provide:",
            "1. RISK_LEVEL: (LOW/MEDIUM/HIGH/CRITICAL)",
            "2. SUMMARY: Brief description of what changed",
            "3. AFFECTED_COMPONENTS: List of affected infrastructure components",
            "4. BLAST_RADIUS: Potential impact scope",
            "5. RECOMMENDATIONS: Safety recommendations (3-5 items)",
            "",
            "Format your response as:",
            "RISK_LEVEL: <level>",
            "SUMMARY: <summary>",
            "AFFECTED_COMPONENTS: <component1>, <component2>, ...",
            "BLAST_RADIUS: <description>",
            "RECOMMENDATIONS:",
            "- <recommendation1>",
            "- <recommendation2>",
        ])
        
        return "\n".join(prompt_parts)
    
    def _parse_ai_response(
        self,
        response: str,
        terraform_files: List[str],
        helm_files: List[str],
        k8s_files: List[str]
    ) -> RiskAssessment:
        """Parse AI response into RiskAssessment object."""
        lines = response.strip().split('\n')
        
        risk_level = RiskLevel.MEDIUM
        summary = "Infrastructure changes detected"
        affected_components = []
        blast_radius = "Unknown"
        recommendations = []
        
        section = None
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("RISK_LEVEL:"):
                level_str = line.split(":", 1)[1].strip().upper()
                try:
                    risk_level = RiskLevel[level_str]
                except KeyError:
                    pass
            
            elif line.startswith("SUMMARY:"):
                summary = line.split(":", 1)[1].strip()
            
            elif line.startswith("AFFECTED_COMPONENTS:"):
                components_str = line.split(":", 1)[1].strip()
                affected_components = [c.strip() for c in components_str.split(",")]
            
            elif line.startswith("BLAST_RADIUS:"):
                blast_radius = line.split(":", 1)[1].strip()
            
            elif line.startswith("RECOMMENDATIONS:"):
                section = "recommendations"
            
            elif section == "recommendations" and line.startswith("-"):
                recommendations.append(line[1:].strip())
        
        # Build change description
        change_parts = []
        if terraform_files:
            change_parts.append(f"{len(terraform_files)} Terraform file(s)")
        if helm_files:
            change_parts.append(f"{len(helm_files)} Helm file(s)")
        if k8s_files:
            change_parts.append(f"{len(k8s_files)} Kubernetes manifest(s)")
        
        change_description = "Modified: " + ", ".join(change_parts)
        
        return RiskAssessment(
            risk_level=risk_level,
            summary=summary,
            affected_components=affected_components,
            blast_radius=blast_radius,
            recommendations=recommendations,
            change_description=change_description
        )
    
    def _fallback_analysis(
        self,
        terraform_files: List[str],
        helm_files: List[str],
        k8s_files: List[str]
    ) -> RiskAssessment:
        """
        Provide basic risk analysis without AI.
        
        Args:
            terraform_files: Terraform files
            helm_files: Helm files
            k8s_files: K8s files
            
        Returns:
            RiskAssessment object
        """
        total_changes = len(terraform_files) + len(helm_files) + len(k8s_files)
        
        # Simple heuristic based on number of files
        if total_changes >= 10:
            risk_level = RiskLevel.HIGH
        elif total_changes >= 5:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW
        
        affected_components = []
        if terraform_files:
            affected_components.append("Terraform infrastructure")
        if helm_files:
            affected_components.append("Helm deployments")
        if k8s_files:
            affected_components.append("Kubernetes resources")
        
        change_parts = []
        if terraform_files:
            change_parts.append(f"{len(terraform_files)} Terraform file(s)")
        if helm_files:
            change_parts.append(f"{len(helm_files)} Helm file(s)")
        if k8s_files:
            change_parts.append(f"{len(k8s_files)} Kubernetes manifest(s)")
        
        return RiskAssessment(
            risk_level=risk_level,
            summary=f"Infrastructure changes detected in {total_changes} file(s)",
            affected_components=affected_components,
            blast_radius=f"Affects {len(affected_components)} infrastructure layer(s)",
            recommendations=[
                "Review all changes carefully before applying",
                "Test in a staging environment first",
                "Have a rollback plan ready",
                "Monitor deployments closely",
                "Notify relevant team members"
            ],
            change_description="Modified: " + ", ".join(change_parts)
        )
    
    def get_risk_badge(self, risk_level: RiskLevel) -> str:
        """
        Get a Markdown badge for the risk level.
        
        Args:
            risk_level: Risk level enum
            
        Returns:
            Markdown badge string
        """
        badges = {
            RiskLevel.LOW: "![Risk: Low](https://img.shields.io/badge/Risk-Low-green)",
            RiskLevel.MEDIUM: "![Risk: Medium](https://img.shields.io/badge/Risk-Medium-yellow)",
            RiskLevel.HIGH: "![Risk: High](https://img.shields.io/badge/Risk-High-orange)",
            RiskLevel.CRITICAL: "![Risk: Critical](https://img.shields.io/badge/Risk-Critical-red)",
        }
        return badges.get(risk_level, badges[RiskLevel.MEDIUM])

