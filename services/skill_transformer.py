#!/usr/bin/env python3
"""
Enhanced Skill Transformer Service
Transforms skills and descriptions based on target roles using predefined mappings
AND strictly enforces Harvard-style resume language principles
"""

import json
import os
import re
from typing import Dict, Optional, List, Tuple, Union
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
            (r'\bmanaged\b', 'managed team of 8'),
            (r'\bled\b', 'led cross-functional team of 12'),
            (r'\bdeveloped\b', 'developed 15+ features'),
            (r'\bimplemented\b', 'implemented 20+ solutions'),
            (r'\bcreated\b', 'created 10+ applications'),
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
                
                # STEP 2: Split long bullet points into focused achievements
                logger.info("✂️ Splitting long bullet points into focused achievements")
                split_bullets = self.split_bullet_points(transformed_bullets)
                
                # STEP 3: Optimize bullet point count (target 3-5 per job)
                logger.info("🎯 Optimizing bullet point count for maximum impact")
                optimized_bullets = self.optimize_bullet_point_count(split_bullets, target_count=5)
                
                logger.info(f"Bullet points optimized: {len(transformed_bullets)} → {len(split_bullets)} → {len(optimized_bullets)}")
                return optimized_bullets
            else:
                # Handle single description string
                transformed = self._apply_harvard_rules(description, target_role)
                
                # Split and optimize single description
                split_bullets = self.split_bullet_points(transformed)
                optimized_bullets = self.optimize_bullet_point_count(split_bullets, target_count=3)
                
                return optimized_bullets
                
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
    
    def split_bullet_points(self, bullet_points: Union[str, List[str]]) -> List[str]:
        """
        Split long bullet points into focused, single-achievement points
        
        Args:
            bullet_points: Original bullet points (string or list)
            
        Returns:
            List of focused, single-achievement bullet points
        """
        if not bullet_points:
            return []
        
        # Handle single string input
        if isinstance(bullet_points, str):
            bullet_points = [bullet_points]
        
        split_bullets = []
        
        for bullet in bullet_points:
            if not bullet or not isinstance(bullet, str):
                continue
            
            # Split the bullet point into focused achievements
            focused_bullets = self._split_single_bullet(bullet)
            split_bullets.extend(focused_bullets)
        
        return split_bullets
    
    def _split_single_bullet(self, bullet: str) -> List[str]:
        """
        Split a single bullet point into focused achievements
        
        Args:
            bullet: Original bullet point text
            
        Returns:
            List of focused bullet points
        """
        if not bullet or len(bullet.strip()) < 20:
            # Too short to split meaningfully
            return [bullet.strip()]
        
        # Clean up the bullet point
        bullet = bullet.strip()
        
        # Split by common conjunctions and separators
        split_patterns = [
            r'\s+and\s+',           # "and" with spaces
            r'\s+then\s+',          # "then" with spaces
            r'\s+;\s+',             # semicolon with spaces
            r'\s+\.\s+',            # period with spaces (multiple sentences)
            r'\s+while\s+',         # "while" with spaces
            r'\s+as\s+well\s+as\s+', # "as well as" with spaces
            r'\s+along\s+with\s+',   # "along with" with spaces
            r'\s+in\s+addition\s+to\s+', # "in addition to" with spaces
            r'\s+plus\s+',          # "plus" with spaces
            r'\s+also\s+',          # "also" with spaces
        ]
        
        # Try to split by each pattern
        for pattern in split_patterns:
            if re.search(pattern, bullet, re.IGNORECASE):
                parts = re.split(pattern, bullet, flags=re.IGNORECASE)
                if len(parts) > 1:
                    return self._process_split_parts(parts, pattern)
        
        # If no splitting patterns found, try to split by sentence boundaries
        return self._split_by_sentences(bullet)
    
    def _process_split_parts(self, parts: List[str], splitter: str) -> List[str]:
        """
        Process split parts and create focused bullet points
        
        Args:
            parts: List of split text parts
            splitter: The pattern used for splitting
            
        Returns:
            List of focused bullet points
        """
        focused_bullets = []
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            # Clean up the part
            part = self._cleanup_split_part(part)
            
            # Ensure it's a complete thought
            if self._is_complete_thought(part):
                focused_bullets.append(part)
            else:
                # Try to merge with previous part if this one is incomplete
                if focused_bullets:
                    merged = self._merge_incomplete_parts(focused_bullets[-1], part)
                    if merged:
                        focused_bullets[-1] = merged
                    else:
                        focused_bullets.append(part)
                else:
                    focused_bullets.append(part)
        
        return focused_bullets
    
    def _cleanup_split_part(self, part: str) -> str:
        """Clean up a split part to make it a proper bullet point"""
        # Remove leading/trailing punctuation
        part = re.sub(r'^[.,;:\s]+', '', part)
        part = re.sub(r'[.,;:\s]+$', '', part)
        
        # Ensure proper capitalization
        if part and not part[0].isupper():
            part = part[0].upper() + part[1:]
        
        # Clean up extra spaces
        part = re.sub(r'\s+', ' ', part)
        
        return part.strip()
    
    def _is_complete_thought(self, text: str) -> bool:
        """Check if a text fragment is a complete, impactful thought"""
        if not text or len(text.strip()) < 10:
            return False
        
        # Check if it starts with an action verb
        action_verbs = [
            'developed', 'created', 'implemented', 'designed', 'built', 'optimized',
            'improved', 'increased', 'decreased', 'reduced', 'managed', 'led',
            'coordinated', 'facilitated', 'established', 'streamlined', 'accelerated',
            'enhanced', 'strengthened', 'expanded', 'launched', 'delivered'
        ]
        
        text_lower = text.lower().strip()
        for verb in action_verbs:
            if text_lower.startswith(verb):
                return True
        
        # Check if it contains a quantifiable result
        if re.search(r'\d+%|\d+x|\$\d+|\d+\s+(users|customers|projects|features)', text):
            return True
        
        # Check if it's a complete sentence (has subject and verb)
        if re.search(r'\b\w+\b.*\b\w+ed\b', text):
            return True
        
        return False
    
    def _merge_incomplete_parts(self, part1: str, part2: str) -> str:
        """Try to merge two incomplete parts into a complete thought"""
        combined = f"{part1} and {part2}"
        
        if self._is_complete_thought(combined):
            return combined
        
        return None
    
    def _split_by_sentences(self, bullet: str) -> List[str]:
        """Split bullet point by sentence boundaries if no other patterns found"""
        # Split by sentence endings
        sentences = re.split(r'\.\s+', bullet)
        
        if len(sentences) <= 1:
            return [bullet]
        
        focused_bullets = []
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and self._is_complete_thought(sentence):
                # Add period back if it was removed
                if not sentence.endswith('.'):
                    sentence += '.'
                focused_bullets.append(sentence)
        
        return focused_bullets if focused_bullets else [bullet]
    
    def optimize_bullet_point_count(self, bullet_points: List[str], target_count: int = 4) -> List[str]:
        """
        Optimize the number of bullet points to target count
        
        Args:
            bullet_points: List of bullet points
            target_count: Target number of bullet points (default: 4)
            
        Returns:
            Optimized list of bullet points
        """
        if not bullet_points:
            return []
        
        if len(bullet_points) <= target_count:
            return bullet_points
        
        # Prioritize bullet points by impact and relevance
        scored_bullets = []
        
        for i, bullet in enumerate(bullet_points):
            score = self._score_bullet_point(bullet)
            scored_bullets.append((score, i, bullet))
        
        # Sort by score (highest first)
        scored_bullets.sort(key=lambda x: x[0], reverse=True)
        
        # Take top bullet points
        top_bullets = [item[2] for item in scored_bullets[:target_count]]
        
        # Sort back to original order
        top_bullets.sort(key=lambda x: bullet_points.index(x))
        
        return top_bullets
    
    def _score_bullet_point(self, bullet: str) -> float:
        """Score a bullet point based on impact and quality"""
        if not bullet:
            return 0.0
        
        score = 0.0
        
        # Length bonus (optimal length is 50-100 characters)
        length = len(bullet)
        if 50 <= length <= 100:
            score += 2.0
        elif 30 <= length <= 150:
            score += 1.0
        
        # Quantification bonus
        if re.search(r'\d+%|\d+x|\$\d+|\d+\s+(users|customers|projects|features)', bullet):
            score += 3.0
        
        # Action verb bonus
        action_verbs = [
            'developed', 'created', 'implemented', 'designed', 'built', 'optimized',
            'improved', 'increased', 'decreased', 'reduced', 'managed', 'led'
        ]
        bullet_lower = bullet.lower()
        for verb in action_verbs:
            if bullet_lower.startswith(verb):
                score += 2.0
                break
        
        # Technology mention bonus
        tech_terms = ['python', 'javascript', 'react', 'aws', 'docker', 'sql', 'api']
        for tech in tech_terms:
            if tech in bullet_lower:
                score += 1.0
        
        # Business impact bonus
        impact_terms = ['improved', 'increased', 'decreased', 'reduced', 'optimized', 'streamlined']
        for term in impact_terms:
            if term in bullet_lower:
                score += 1.5
        
        return score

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
