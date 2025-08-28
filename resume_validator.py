#!/usr/bin/env python3
"""
Resume Validator Service
Analyzes resume text against Harvard-style resume language principles
Returns detailed violations and compliance scores
"""

import re
import logging
from typing import Dict, List, Tuple, Union
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ValidationRule:
    """Represents a validation rule with description and severity"""
    name: str
    description: str
    severity: str  # 'critical', 'warning', 'suggestion'
    pattern: str
    replacement: str = ""
    message: str = ""

class ResumeValidator:
    """Validates resume content against Harvard-style language principles"""
    
    def __init__(self):
        self.rules = self._initialize_rules()
        logger.info("ResumeValidator initialized with Harvard-style rules")
    
    def _initialize_rules(self) -> List[ValidationRule]:
        """Initialize all validation rules"""
        return [
            # CRITICAL RULES - Must be fixed
            ValidationRule(
                name="Personal Pronouns",
                description="Remove all personal pronouns (I, me, my, we, our)",
                severity="critical",
                pattern=r'\b(I|me|my|we|our|ours|myself|ourselves)\b',
                message="Personal pronouns are strictly prohibited in professional resumes"
            ),
            ValidationRule(
                name="Passive Voice",
                description="Convert passive voice to active voice",
                severity="critical",
                pattern=r'\b(was|were|am|is|are)\s+(\w+ed)\b',
                message="Use active voice to demonstrate leadership and initiative"
            ),
            ValidationRule(
                name="Missing Quantification",
                description="Add specific numbers, percentages, or metrics",
                severity="critical",
                pattern=r'\b(improved|increased|decreased|reduced|optimized|streamlined|accelerated|managed|led|developed|implemented|created)\b(?!\s+by|\s+\d+|\s+\d+%|\s+\d+x)',
                message="Quantify achievements with specific metrics for impact"
            ),
            
            # WARNING RULES - Should be fixed
            ValidationRule(
                name="Weak Action Verbs",
                description="Replace weak verbs with strong, specific action verbs",
                severity="warning",
                pattern=r'\b(helped|assisted|worked|participated|was involved|helped with|did|made|got|put|set up|started|kept|watched|looked at|checked|talked to|told|showed)\b',
                message="Use strong action verbs to demonstrate leadership and achievement"
            ),
            ValidationRule(
                name="Vague Language",
                description="Replace vague terms with specific, clear language",
                severity="warning",
                pattern=r'\b(some|several|many|few|good|great|nice|things|stuff|very|really|quite|just|only)\b',
                message="Be specific and concrete in describing achievements"
            ),
            ValidationRule(
                name="Abbreviations",
                description="Avoid abbreviations unless they are universal tech terms",
                severity="warning",
                pattern=r'\b(tech|info|dept|mgr|dir|vp|ceo|cto|hr|it|qa|ux|ui|api|cpu|aws|saas|paas|iaas)\b',
                message="Spell out abbreviations for clarity unless they are universally recognized"
            ),
            
            # SUGGESTION RULES - Could be improved
            ValidationRule(
                name="Narrative Style",
                description="Avoid narrative storytelling; use bullet points",
                severity="suggestion",
                pattern=r'\.\s+[A-Z][^.]{50,}\.',
                message="Use concise bullet points instead of narrative paragraphs"
            ),
            ValidationRule(
                name="Missing Contact Info",
                description="Ensure complete contact information is present",
                severity="suggestion",
                pattern=r'(email|phone|location|address)',
                message="Include complete contact information for professional presentation"
            ),
            ValidationRule(
                name="Formatting Consistency",
                description="Maintain consistent formatting and spacing",
                severity="suggestion",
                pattern=r'\s{2,}',
                message="Use consistent spacing and formatting throughout"
            )
        ]
    
    def validate_resume(self, resume_data: Union[str, Dict]) -> Dict[str, any]:
        """
        Validate resume content against Harvard-style rules
        
        Args:
            resume_data: Resume data as string or dictionary
            
        Returns:
            Dict containing validation results, violations, and compliance score
        """
        try:
            # Convert resume data to text for analysis
            if isinstance(resume_data, dict):
                text = self._extract_text_from_dict(resume_data)
            else:
                text = str(resume_data)
            
            # Perform validation
            violations = self._check_all_rules(text)
            compliance_score = self._calculate_compliance_score(violations)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(violations)
            
            return {
                'compliance_score': compliance_score,
                'overall_grade': self._get_grade(compliance_score),
                'total_violations': sum(len(v) for v in violations.values()),
                'critical_violations': len(violations.get('critical', [])),
                'warning_violations': len(violations.get('warning', [])),
                'suggestion_violations': len(violations.get('suggestion', [])),
                'violations': violations,
                'recommendations': recommendations,
                'text_analyzed': text[:500] + "..." if len(text) > 500 else text
            }
            
        except Exception as e:
            logger.error(f"Error validating resume: {e}")
            return {
                'error': str(e),
                'compliance_score': 0,
                'overall_grade': 'F'
            }
    
    def _extract_text_from_dict(self, resume_data: Dict) -> str:
        """Extract all text content from resume dictionary"""
        text_parts = []
        
        # Extract summary
        if 'summary' in resume_data:
            text_parts.append(str(resume_data['summary']))
        
        # Extract experience descriptions
        if 'experience' in resume_data:
            for exp in resume_data['experience']:
                if 'description' in exp:
                    if isinstance(exp['description'], list):
                        text_parts.extend(exp['description'])
                    else:
                        text_parts.append(str(exp['description']))
        
        # Extract skills
        if 'skills' in resume_data:
            if isinstance(resume_data['skills'], list):
                text_parts.extend(resume_data['skills'])
            else:
                text_parts.append(str(resume_data['skills']))
        
        # Extract education
        if 'education' in resume_data:
            for edu in resume_data['education']:
                if 'description' in edu:
                    text_parts.append(str(edu['description']))
        
        # Extract projects
        if 'projects' in resume_data:
            for proj in resume_data['projects']:
                if 'description' in proj:
                    if isinstance(proj['description'], list):
                        text_parts.extend(proj['description'])
                    else:
                        text_parts.append(str(proj['description']))
        
        return ' '.join(str(part) for part in text_parts if part)
    
    def _check_all_rules(self, text: str) -> Dict[str, List[Dict]]:
        """Check text against all validation rules"""
        violations = {
            'critical': [],
            'warning': [],
            'suggestion': []
        }
        
        for rule in self.rules:
            matches = re.finditer(rule.pattern, text, re.IGNORECASE)
            
            for match in matches:
                violation = {
                    'rule_name': rule.name,
                    'description': rule.description,
                    'severity': rule.severity,
                    'message': rule.message,
                    'matched_text': match.group(),
                    'position': match.start(),
                    'suggestion': rule.replacement if rule.replacement else "Review and improve this text"
                }
                
                violations[rule.severity].append(violation)
        
        return violations
    
    def _calculate_compliance_score(self, violations: Dict[str, List[Dict]]) -> int:
        """Calculate compliance score (0-100)"""
        base_score = 100
        
        # Deduct points based on severity
        critical_deduction = len(violations.get('critical', [])) * 15
        warning_deduction = len(violations.get('warning', [])) * 8
        suggestion_deduction = len(violations.get('suggestion', [])) * 3
        
        final_score = base_score - critical_deduction - warning_deduction - suggestion_deduction
        
        return max(0, final_score)
    
    def _get_grade(self, score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _generate_recommendations(self, violations: Dict[str, List[Dict]]) -> List[str]:
        """Generate actionable recommendations based on violations"""
        recommendations = []
        
        # Critical violations - must fix
        if violations.get('critical'):
            recommendations.append("🚨 CRITICAL: Fix these issues immediately for professional resume quality")
            for violation in violations['critical'][:3]:  # Top 3 critical issues
                recommendations.append(f"• {violation['message']}")
        
        # Warning violations - should fix
        if violations.get('warning'):
            recommendations.append("⚠️ WARNING: Address these issues to improve resume impact")
            for violation in violations['warning'][:3]:  # Top 3 warnings
                recommendations.append(f"• {violation['message']}")
        
        # Suggestions - could improve
        if violations.get('suggestion'):
            recommendations.append("💡 SUGGESTION: Consider these improvements for excellence")
            for violation in violations['suggestion'][:3]:  # Top 3 suggestions
                recommendations.append(f"• {violation['message']}")
        
        # General Harvard-style recommendations
        recommendations.extend([
            "📋 Harvard-Style Best Practices:",
            "• Use strong action verbs in active voice",
            "• Quantify achievements with specific metrics",
            "• Maintain consistent formatting and spacing",
            "• Focus on results and impact, not just responsibilities",
            "• Use clear, professional language without jargon"
        ])
        
        return recommendations
    
    def validate_specific_text(self, text: str, rule_name: str = None) -> Dict[str, any]:
        """
        Validate specific text against a specific rule or all rules
        
        Args:
            text: Text to validate
            rule_name: Specific rule name to check (optional)
            
        Returns:
            Dict containing validation results
        """
        if rule_name:
            # Validate against specific rule
            rule = next((r for r in self.rules if r.name.lower() == rule_name.lower()), None)
            if not rule:
                return {'error': f'Rule "{rule_name}" not found'}
            
            matches = re.finditer(rule.pattern, text, re.IGNORECASE)
            violations = [{
                'rule_name': rule.name,
                'description': rule.description,
                'severity': rule.severity,
                'message': rule.message,
                'matched_text': match.group(),
                'position': match.start()
            } for match in matches]
            
            return {
                'rule_name': rule_name,
                'violations': violations,
                'total_violations': len(violations)
            }
        else:
            # Validate against all rules
            return self.validate_resume(text)
    
    def get_rule_summary(self) -> Dict[str, List[str]]:
        """Get summary of all validation rules"""
        summary = {
            'critical': [],
            'warning': [],
            'suggestion': []
        }
        
        for rule in self.rules:
            summary[rule.severity].append({
                'name': rule.name,
                'description': rule.description,
                'message': rule.message
            })
        
        return summary

def validate_resume_content(resume_data: Union[str, Dict]) -> Dict[str, any]:
    """
    Convenience function for resume validation
    
    Args:
        resume_data: Resume data to validate
        
    Returns:
        Dict containing validation results
    """
    validator = ResumeValidator()
    return validator.validate_resume(resume_data)

if __name__ == "__main__":
    # Test the validator
    test_resume = {
        "summary": "I am a software engineer who helped develop web applications",
        "experience": [
            {
                "title": "Software Engineer",
                "company": "Tech Corp",
                "description": [
                    "I worked on Python applications and helped with debugging",
                    "Was involved in code reviews and assisted with testing",
                    "Made some improvements to the system performance"
                ]
            }
        ],
        "skills": ["Python", "JavaScript", "React"]
    }
    
    validator = ResumeValidator()
    results = validator.validate_resume(test_resume)
    
    print("Resume Validation Results:")
    print(f"Compliance Score: {results['compliance_score']}/100")
    print(f"Grade: {results['overall_grade']}")
    print(f"Total Violations: {results['total_violations']}")
    
    print("\nRecommendations:")
    for rec in results['recommendations']:
        print(f"  {rec}")
