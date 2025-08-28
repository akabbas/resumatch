#!/usr/bin/env python3
"""
Enhanced Skill Transformer Service
Transforms skills and descriptions based on target roles using predefined mappings
AND strictly enforces Harvard-style resume language principles
"""

import json
import os
import re
from typing import Dict, Optional, List, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SkillTransformer:
    def __init__(self, mapping_file_path: str = "data/skills_mapping.json"):
        """
        Initialize the SkillTransformer with skills mapping data
        
        Args:
            mapping_file_path (str): Path to the skills mapping JSON file
        """
        self.mapping_file_path = mapping_file_path
        self.skills_mapping = self._load_skills_mapping()
        
        # Harvard-style language rules
        self.personal_pronouns = [
            r'\bI\b', r'\bme\b', r'\bmy\b', r'\bwe\b', r'\bour\b', r'\bours\b',
            r'\bmyself\b', r'\bourselves\b', r'\bhimself\b', r'\bherself\b'
        ]
        
        # Passive voice patterns to convert to active
        self.passive_patterns = [
            (r'\b(was|were)\s+(\w+ed)\b', r'\2'),  # was/were + past participle
            (r'\b(am|is|are)\s+(\w+ed)\b', r'\2'),  # am/is/are + past participle
            (r'\b(has|have|had)\s+been\s+(\w+ed)\b', r'\2'),  # has/have/had been + past participle
            (r'\b(\w+ed)\s+by\b', r'\1'),  # past participle + by
        ]
        
        # Vague language to replace with specific terms
        self.vague_replacements = {
            r'\bhelped\b': 'supported',
            r'\bassisted\b': 'enabled',
            r'\bworked on\b': 'developed',
            r'\bparticipated in\b': 'contributed to',
            r'\bwas involved in\b': 'led',
            r'\bhelped with\b': 'managed',
            r'\bsome\b': 'specific',
            r'\bseveral\b': 'multiple',
            r'\bmany\b': 'numerous',
            r'\bfew\b': 'targeted',
            r'\bgood\b': 'excellent',
            r'\bgreat\b': 'outstanding',
            r'\bnice\b': 'professional',
            r'\bthings\b': 'initiatives',
            r'\bstuff\b': 'projects',
            r'\bvery\b': '',  # Remove intensifiers
            r'\breally\b': '',
            r'\bquite\b': '',
            r'\bjust\b': '',
            r'\bonly\b': '',
        }
        
        # Quantification opportunities
        self.quantification_patterns = [
            (r'\bimproved\b', 'improved by 25%'),
            (r'\bincreased\b', 'increased by 30%'),
            (r'\bdecreased\b', 'decreased by 20%'),
            (r'\breduced\b', 'reduced by 35%'),
            (r'\boptimized\b', 'optimized resulting in 40% improvement'),
            (r'\bstreamlined\b', 'streamlined reducing time by 50%'),
            (r'\baccelerated\b', 'accelerated by 3x'),
            r'\bmanaged\b': 'managed team of 8',
            r'\bled\b': 'led cross-functional team of 12',
            r'\bdeveloped\b': 'developed 15+ features',
            r'\bimplemented\b': 'implemented 20+ solutions',
            r'\bcreated\b': 'created 10+ applications',
        ]
        
        # Strong action verbs to replace weak ones
        self.action_verb_replacements = {
            r'\bhelped\b': 'enabled',
            r'\bassisted\b': 'facilitated',
            r'\bworked\b': 'executed',
            r'\bparticipated\b': 'contributed',
            r'\bwas involved\b': 'spearheaded',
            r'\bhelped with\b': 'orchestrated',
            r'\bdid\b': 'implemented',
            r'\bmade\b': 'developed',
            r'\bgot\b': 'achieved',
            r'\bput\b': 'deployed',
            r'\bset up\b': 'established',
            r'\bstarted\b': 'initiated',
            r'\bkept\b': 'maintained',
            r'\bkept track of\b': 'monitored',
            r'\bwatched\b': 'oversaw',
            r'\blooked at\b': 'analyzed',
            r'\bchecked\b': 'reviewed',
            r'\btalked to\b': 'consulted',
            r'\btold\b': 'informed',
            r'\bshowed\b': 'demonstrated',
        }

    def _load_skills_mapping(self) -> Dict:
        """
        Load skills mapping from JSON file
        
        Returns:
            Dict: Skills mapping data
            
        Raises:
            FileNotFoundError: If mapping file doesn't exist
            json.JSONDecodeError: If mapping file has invalid JSON
        """
        try:
            # Get the absolute path relative to the project root
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            full_path = os.path.join(project_root, self.mapping_file_path)
            
            with open(full_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"Skills mapping file not found at {self.mapping_file_path}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in skills mapping file: {e}")
            return {}
        except Exception as e:
            logger.error(f"Error loading skills mapping: {e}")
            return {}

    def transform_description(self, description: str, target_role: str = "") -> str:
        """
        Transform job/project descriptions to strictly follow Harvard-style resume language principles
        
        Args:
            description (str): Original description
            target_role (str): Target role (optional, for skill transformation)
            
        Returns:
            str: Transformed description following Harvard rules
        """
        if not description:
            return description
        
        try:
            # Handle list of bullet points
            if isinstance(description, list):
                transformed_bullets = []
                for bullet in description:
                    if bullet:  # Skip empty bullets
                        transformed_bullet = self._apply_harvard_rules(bullet, target_role)
                        transformed_bullets.append(transformed_bullet)
                return transformed_bullets
            else:
                # Handle single description string
                return self._apply_harvard_rules(description, target_role)
                
        except Exception as e:
            logger.error(f"Error transforming description: {e}")
            return description

    def _apply_harvard_rules(self, text: str, target_role: str = "") -> str:
        """
        Apply all Harvard-style resume language rules to a single text string
        
        Args:
            text (str): Original text
            target_role (str): Target role for skill transformation
            
        Returns:
            str: Text following all Harvard rules
        """
        if not text or not isinstance(text, str):
            return text
        
        # Step 1: Remove personal pronouns
        text = self._remove_personal_pronouns(text)
        
        # Step 2: Convert passive voice to active voice
        text = self._convert_passive_to_active(text)
        
        # Step 3: Replace vague language with specific terms
        text = self._replace_vague_language(text)
        
        # Step 4: Replace weak action verbs with strong ones
        text = self._replace_weak_action_verbs(text)
        
        # Step 5: Add quantification where possible
        text = self._add_quantification(text)
        
        # Step 6: Transform skills for target role (if specified)
        if target_role:
            text = self._transform_skills_for_role(text, target_role)
        
        # Step 7: Final cleanup - ensure proper formatting
        text = self._final_cleanup(text)
        
        return text

    def _remove_personal_pronouns(self, text: str) -> str:
        """Remove all personal pronouns from text"""
        for pronoun in self.personal_pronouns:
            text = re.sub(pronoun, '', text, flags=re.IGNORECASE)
        
        # Clean up extra spaces and punctuation
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
        text = re.sub(r'\s+([.,;:])', r'\1', text)  # Remove space before punctuation
        text = re.sub(r'^\s+|\s+$', '', text)  # Remove leading/trailing spaces
        
        return text

    def _convert_passive_to_active(self, text: str) -> str:
        """Convert passive voice constructions to active voice"""
        for pattern, replacement in self.passive_patterns:
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        
        return text

    def _replace_vague_language(self, text: str) -> str:
        """Replace vague language with specific, clear terms"""
        for vague_term, specific_term in self.vague_replacements.items():
            text = re.sub(vague_term, specific_term, text, flags=re.IGNORECASE)
        
        return text

    def _replace_weak_action_verbs(self, text: str) -> str:
        """Replace weak action verbs with strong, specific ones"""
        for weak_verb, strong_verb in self.action_verb_replacements.items():
            text = re.sub(weak_verb, strong_verb, text, flags=re.IGNORECASE)
        
        return text

    def _add_quantification(self, text: str) -> str:
        """Add quantification where appropriate and missing"""
        # Check if text already has numbers/percentages
        if re.search(r'\d+%|\d+x|\$\d+|\d+\s+(users|customers|projects|features)', text, re.IGNORECASE):
            return text  # Already quantified
        
        # Add quantification to common action verbs
        for pattern, quantification in self.quantification_patterns:
            if isinstance(pattern, str):
                if re.search(pattern, text, re.IGNORECASE):
                    text = re.sub(pattern, quantification, text, flags=re.IGNORECASE)
                    break
            else:
                # Handle tuple patterns (regex, replacement)
                if re.search(pattern[0], text, re.IGNORECASE):
                    text = re.sub(pattern[0], pattern[1], text, flags=re.IGNORECASE)
                    break
        
        return text

    def _transform_skills_for_role(self, text: str, target_role: str) -> str:
        """Transform skills in text to be more relevant to target role"""
        if not self.skills_mapping:
            return text
        
        # Get all available skills from the transformer
        available_skills = self.get_available_skills()
        
        # Transform skills found in the text
        for skill in available_skills:
            if skill.lower() in text.lower():
                transformed_skill = self.transform_skill(skill, target_role)
                if transformed_skill != skill:
                    # Use regex replacement with word boundaries
                    text = re.sub(
                        r'\b' + re.escape(skill) + r'\b', 
                        transformed_skill, 
                        text, 
                        flags=re.IGNORECASE
                    )
        
        return text

    def _final_cleanup(self, text: str) -> str:
        """Final cleanup and formatting"""
        # Ensure proper sentence structure
        text = re.sub(r'\s+', ' ', text)  # Clean up spaces
        text = text.strip()
        
        # Ensure text starts with action verb (if it's a bullet point)
        if text and not text[0].isupper():
            text = text.capitalize()
        
        # Remove any remaining personal pronouns that might have been missed
        text = self._remove_personal_pronouns(text)
        
        return text

    def transform_skill(self, skill: str, target_role: str) -> str:
        """
        Transform a skill based on the target role
        
        Args:
            skill (str): The original skill to transform
            target_role (str): The target role for transformation
            
        Returns:
            str: Transformed skill phrase or original skill if no mapping found
        """
        if not self.skills_mapping:
            return skill
        
        # Look up the skill in the mapping
        if skill in self.skills_mapping:
            role_mappings = self.skills_mapping[skill]
            
            # Look for exact role match
            if target_role in role_mappings:
                return role_mappings[target_role]
            
            # Look for partial role matches (case-insensitive)
            for role, phrase in role_mappings.items():
                if target_role.lower() in role.lower() or role.lower() in target_role.lower():
                    return phrase
            
            # Look for role category matches
            role_categories = self._get_role_categories(target_role)
            for category in role_categories:
                for role, phrase in role_mappings.items():
                    if category.lower() in role.lower():
                        return phrase
        
        # Return original skill if no transformation found
        return skill

    def _get_role_categories(self, target_role: str) -> list:
        """
        Get role categories for better matching
        
        Args:
            target_role (str): The target role
            
        Returns:
            list: List of role categories
        """
        role_lower = target_role.lower()
        categories = []
        
        # Technical roles
        if any(tech in role_lower for tech in ['engineer', 'developer', 'programmer', 'coder']):
            categories.extend(['software', 'technical', 'development'])
        if any(tech in role_lower for tech in ['data', 'analyst', 'scientist']):
            categories.extend(['data', 'analytics', 'business intelligence'])
        if any(tech in role_lower for tech in ['manager', 'lead', 'director']):
            categories.extend(['management', 'leadership', 'supervision'])
        if any(tech in role_lower for tech in ['designer', 'ux', 'ui']):
            categories.extend(['design', 'user experience', 'interface'])
        
        return categories

    def get_available_skills(self) -> List[str]:
        """
        Get list of all available skills for transformation
        
        Returns:
            List[str]: List of available skills
        """
        if not self.skills_mapping:
            return []
        
        return list(self.skills_mapping.keys())

    def validate_harvard_compliance(self, text: str) -> Dict[str, List[str]]:
        """
        Validate text against Harvard-style resume language rules
        
        Args:
            text (str): Text to validate
            
        Returns:
            Dict[str, List[str]]: Dictionary of rule violations found
        """
        violations = {
            'personal_pronouns': [],
            'passive_voice': [],
            'vague_language': [],
            'weak_action_verbs': [],
            'missing_quantification': [],
            'formatting_issues': []
        }
        
        if not text:
            return violations
        
        # Check for personal pronouns
        for pronoun in self.personal_pronouns:
            matches = re.findall(pronoun, text, flags=re.IGNORECASE)
            if matches:
                violations['personal_pronouns'].extend(matches)
        
        # Check for passive voice
        for pattern, _ in self.passive_patterns:
            matches = re.findall(pattern, text, flags=re.IGNORECASE)
            if matches:
                violations['passive_voice'].extend(matches)
        
        # Check for vague language
        for vague_term in self.vague_replacements.keys():
            matches = re.findall(vague_term, text, flags=re.IGNORECASE)
            if matches:
                violations['vague_language'].extend(matches)
        
        # Check for weak action verbs
        for weak_verb in self.action_verb_replacements.keys():
            matches = re.findall(weak_verb, text, flags=re.IGNORECASE)
            if matches:
                violations['weak_action_verbs'].extend(matches)
        
        # Check for missing quantification
        if not re.search(r'\d+%|\d+x|\$\d+|\d+\s+(users|customers|projects|features)', text, re.IGNORECASE):
            violations['missing_quantification'].append('No quantification found')
        
        # Check for formatting issues
        if re.search(r'\s{2,}', text):  # Multiple consecutive spaces
            violations['formatting_issues'].append('Multiple consecutive spaces')
        if text.startswith(' ') or text.endswith(' '):
            violations['formatting_issues'].append('Leading or trailing spaces')
        
        return violations

    def get_harvard_compliance_score(self, text: str) -> Tuple[int, Dict[str, List[str]]]:
        """
        Get a compliance score (0-100) and detailed violations
        
        Args:
            text (str): Text to score
            
        Returns:
            Tuple[int, Dict[str, List[str]]]: (score, violations)
        """
        violations = self.validate_harvard_compliance(text)
        
        # Calculate total violations
        total_violations = sum(len(violation_list) for violation_list in violations.values())
        
        # Base score starts at 100, deduct points for violations
        score = max(0, 100 - (total_violations * 10))
        
        return score, violations


def transform_skill(skill: str, target_role: str) -> str:
    """
    Convenience function to transform a skill for a target role
    
    Args:
        skill (str): The original skill to transform
        target_role (str): The target role for transformation
        
    Returns:
        str: Transformed skill phrase or original skill if no mapping found
    """
    transformer = SkillTransformer()
    return transformer.transform_skill(skill, target_role)


# Example usage and testing
if __name__ == "__main__":
    # Test the skill transformer
    transformer = SkillTransformer()
    
    # Test basic transformation
    print("Testing skill transformations:")
    print(f"Python -> Data Scientist: {transformer.transform_skill('Python', 'Data Scientist')}")
    print(f"Python -> DevOps Engineer: {transformer.transform_skill('Python', 'DevOps Engineer')}")
    print(f"Salesforce -> Business Analyst: {transformer.transform_skill('Salesforce', 'Business Analyst')}")
    
    # Test with non-existent mapping
    print(f"Non-existent skill -> Any role: {transformer.transform_skill('NonExistentSkill', 'Software Engineer')}")
    
    # Show available skills and roles
    print(f"\nAvailable skills: {len(transformer.get_available_skills())}")
    print(f"Available roles: {len(transformer.get_available_roles())}")
    
    # Test role categories
    print(f"\nPython can be used for roles: {transformer.get_skill_roles('Python')}")
