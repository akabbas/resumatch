#!/usr/bin/env python3
"""
SummaryGenerator Service

Generates AI-powered, ATS-optimized professional summaries that are perfectly tailored
to specific job descriptions and user profiles.
"""

import re
import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class SummaryComponents:
    """Data structure for summary components"""
    job_title: str
    years_experience: str
    top_skills: List[str]
    key_requirements: List[str]
    quantifiable_results: List[str]

class SummaryGenerator:
    """
    Generates ATS-optimized professional summaries based on filtered profile data
    and job descriptions.
    """
    
    def __init__(self):
        """Initialize the SummaryGenerator"""
        self.common_job_titles = {
            'data_scientist': ['data scientist', 'data science', 'machine learning engineer', 'ml engineer', 'ai engineer'],
            'software_engineer': ['software engineer', 'software developer', 'full stack developer', 'backend developer', 'frontend developer'],
            'business_analyst': ['business analyst', 'business systems analyst', 'product analyst', 'data analyst'],
            'project_manager': ['project manager', 'program manager', 'product manager', 'technical project manager'],
            'salesforce_admin': ['salesforce administrator', 'salesforce developer', 'crm administrator', 'salesforce consultant'],
            'revops': ['revenue operations', 'revops', 'sales operations', 'revenue analyst', 'sales analyst']
        }
        
        self.seniority_indicators = {
            'senior': ['senior', 'lead', 'principal', 'staff', 'senior-level'],
            'mid': ['mid-level', 'intermediate', 'experienced'],
            'junior': ['junior', 'entry-level', 'associate', 'junior-level']
        }
        
        self.quantifiable_patterns = [
            r'(\d+%)',  # Percentages
            r'(\d+x)',  # Multipliers
            r'(\$\d+)',  # Dollar amounts
            r'(\d+\s+(users|customers|projects|features|models))',  # Counts
            r'(\d+\s+(days|weeks|months|years))',  # Time periods
            r'(increased|decreased|improved|reduced|optimized)\s+by\s+(\d+)',  # Improvement metrics
        ]
    
    def generate_summary(self, filtered_profile_data: Dict, job_description: str) -> str:
        """
        Generate an ATS-optimized professional summary
        
        Args:
            filtered_profile_data: User profile data after relevance filtering
            job_description: Target job description text
            
        Returns:
            str: Generated professional summary
        """
        try:
            logger.info("🎯 Generating ATS-optimized professional summary")
            
            # Extract summary components
            components = self._extract_summary_components(filtered_profile_data, job_description)
            
            # Generate the summary using the components
            summary = self._craft_summary(components, job_description)
            
            logger.info(f"✅ Generated summary: {summary[:100]}...")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return self._generate_fallback_summary(filtered_profile_data, job_description)
    
    def _extract_summary_components(self, profile_data: Dict, job_description: str) -> SummaryComponents:
        """Extract key components needed for summary generation"""
        
        # Extract job title and experience
        job_title, years_experience = self._extract_job_info(profile_data, job_description)
        
        # Extract top skills
        top_skills = self._extract_top_skills(profile_data, job_description)
        
        # Extract key requirements from job description
        key_requirements = self._extract_key_requirements(job_description)
        
        # Extract quantifiable results
        quantifiable_results = self._extract_quantifiable_results(profile_data)
        
        return SummaryComponents(
            job_title=job_title,
            years_experience=years_experience,
            top_skills=top_skills,
            key_requirements=key_requirements,
            quantifiable_results=quantifiable_results
        )
    
    def _extract_job_info(self, profile_data: Dict, job_description: str) -> Tuple[str, str]:
        """Extract job title and years of experience"""
        
        # Determine target job title from job description
        target_title = self._identify_target_job_title(job_description)
        
        # Extract years of experience from profile
        years_exp = self._calculate_years_experience(profile_data)
        
        # Format years of experience
        if years_exp == 0:
            years_text = "entry-level"
        elif years_exp < 2:
            years_text = f"{years_exp} year"
        elif years_exp < 5:
            years_text = f"{years_exp} years"
        else:
            years_text = f"{years_exp}+ years"
        
        return target_title, years_text
    
    def _identify_target_job_title(self, job_description: str) -> str:
        """Identify the target job title from the job description"""
        
        job_desc_lower = job_description.lower()
        
        # Look for specific job titles in the description
        for category, titles in self.common_job_titles.items():
            for title in titles:
                if title in job_desc_lower:
                    # Check for seniority indicators
                    seniority = self._identify_seniority(job_description)
                    if seniority:
                        return f"{seniority} {title.title()}"
                    return title.title()
        
        # Fallback: extract from common patterns
        title_patterns = [
            r'(senior|lead|principal|staff)\s+(\w+\s+\w+)',
            r'(\w+\s+\w+)\s+(engineer|developer|analyst|manager|administrator)',
            r'(\w+\s+\w+)\s+position',
            r'seeking\s+a\s+(senior\s+)?(\w+\s+\w+)',
            r'(\w+\s+\w+)\s+role'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, job_description, re.IGNORECASE)
            if match:
                title = match.group(0).strip()
                return title.title()
        
        # Final fallback
        return "Professional"
    
    def _identify_seniority(self, job_description: str) -> Optional[str]:
        """Identify seniority level from job description"""
        
        job_desc_lower = job_description.lower()
        
        for level, indicators in self.seniority_indicators.items():
            for indicator in indicators:
                if indicator in job_desc_lower:
                    return indicator.title()
        
        return None
    
    def _calculate_years_experience(self, profile_data: Dict) -> int:
        """Calculate total years of experience from profile data"""
        
        total_years = 0
        
        if 'experience' in profile_data:
            for exp in profile_data['experience']:
                duration = exp.get('duration', '')
                years = self._parse_duration(duration)
                total_years += years
        
        return total_years
    
    def _parse_duration(self, duration: str) -> int:
        """Parse duration string to extract years"""
        
        if not duration:
            return 0
        
        # Common duration patterns
        patterns = [
            r'(\d+)\s*years?',
            r'(\d+)\s*-\s*(\d+)\s*years?',
            r'(\d{4})\s*-\s*(\d{4})',
            r'(\d{4})\s*-\s*present',
            r'(\d{4})\s*-\s*current'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, duration, re.IGNORECASE)
            if match:
                if len(match.groups()) == 1:
                    return int(match.group(1))
                elif len(match.groups()) == 2:
                    start, end = match.groups()
                    if start.isdigit() and end.isdigit():
                        return int(end) - int(start)
                    elif start.isdigit():
                        return int(start)
        
        return 0
    
    def _extract_top_skills(self, profile_data: Dict, job_description: str) -> List[str]:
        """Extract top 3-4 most relevant skills"""
        
        all_skills = []
        
        # Collect skills from various sources
        if 'skills' in profile_data:
            all_skills.extend(profile_data['skills'])
        
        if 'experience' in profile_data:
            for exp in profile_data['experience']:
                if 'description' in exp:
                    skills = self._extract_skills_from_text(exp['description'])
                    all_skills.extend(skills)
        
        if 'projects' in profile_data:
            for proj in profile_data['projects']:
                if 'description' in proj:
                    skills = self._extract_skills_from_text(proj['description'])
                    all_skills.extend(skills)
        
        # Score skills by relevance to job description
        scored_skills = self._score_skills_by_relevance(all_skills, job_description)
        
        # Return top 3-4 skills
        return [skill for skill, score in scored_skills[:4]]
    
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from text descriptions"""
        
        if isinstance(text, list):
            text = ' '.join(text)
        
        # Common technical skills
        tech_skills = [
            'python', 'javascript', 'java', 'sql', 'react', 'node.js', 'aws', 'docker',
            'machine learning', 'data analysis', 'salesforce', 'tableau', 'excel',
            'agile', 'scrum', 'project management', 'data visualization'
        ]
        
        found_skills = []
        text_lower = text.lower()
        
        for skill in tech_skills:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        return found_skills
    
    def _score_skills_by_relevance(self, skills: List[str], job_description: str) -> List[Tuple[str, float]]:
        """Score skills by relevance to job description"""
        
        job_desc_lower = job_description.lower()
        scored_skills = []
        
        for skill in skills:
            score = 0.0
            skill_lower = skill.lower()
            
            # Direct match
            if skill_lower in job_desc_lower:
                score += 3.0
            
            # Partial match
            elif any(word in job_desc_lower for word in skill_lower.split()):
                score += 2.0
            
            # Category match
            elif self._is_skill_category_match(skill_lower, job_desc_lower):
                score += 1.5
            
            # Frequency bonus
            frequency = job_desc_lower.count(skill_lower)
            score += min(frequency * 0.5, 2.0)
            
            scored_skills.append((skill, score))
        
        # Sort by score (highest first)
        scored_skills.sort(key=lambda x: x[1], reverse=True)
        return scored_skills
    
    def _is_skill_category_match(self, skill: str, job_description: str) -> bool:
        """Check if skill is in the same category as job requirements"""
        
        skill_categories = {
            'programming': ['python', 'javascript', 'java', 'c++', 'c#', 'go', 'rust'],
            'databases': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch'],
            'cloud': ['aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform'],
            'ml_ai': ['machine learning', 'deep learning', 'ai', 'tensorflow', 'pytorch'],
            'analytics': ['data analysis', 'statistics', 'excel', 'tableau', 'power bi'],
            'salesforce': ['salesforce', 'apex', 'soql', 'lightning', 'flow']
        }
        
        for category, category_skills in skill_categories.items():
            if skill in category_skills:
                # Check if any skills from this category are mentioned in job description
                return any(cat_skill in job_description for cat_skill in category_skills)
        
        return False
    
    def _extract_key_requirements(self, job_description: str) -> List[str]:
        """Extract top 2-3 key requirements from job description"""
        
        # Common requirement patterns
        requirement_patterns = [
            r'(develop|build|create|implement|design)\s+\w+',
            r'(manage|lead|coordinate|facilitate)\s+\w+',
            r'(analyze|evaluate|assess|review)\s+\w+',
            r'(optimize|improve|enhance|streamline)\s+\w+',
            r'(experience\s+with|proficiency\s+in|knowledge\s+of)\s+\w+',
            r'(ability\s+to|capability\s+to|skill\s+in)\s+\w+'
        ]
        
        requirements = []
        job_desc_lower = job_description.lower()
        
        for pattern in requirement_patterns:
            matches = re.findall(pattern, job_desc_lower)
            for match in matches:
                if isinstance(match, tuple):
                    requirement = ' '.join(match)
                else:
                    requirement = match
                
                if len(requirement) > 10 and requirement not in requirements:
                    requirements.append(requirement)
        
        # Score and select top requirements
        scored_requirements = []
        for req in requirements:
            score = self._score_requirement(req, job_description)
            scored_requirements.append((req, score))
        
        scored_requirements.sort(key=lambda x: x[1], reverse=True)
        
        # Return top 2-3 requirements
        return [req for req, score in scored_requirements[:3]]
    
    def _score_requirement(self, requirement: str, job_description: str) -> float:
        """Score a requirement by its importance in the job description"""
        
        score = 0.0
        req_lower = requirement.lower()
        job_desc_lower = job_description.lower()
        
        # Frequency bonus
        frequency = job_desc_lower.count(req_lower)
        score += frequency * 0.5
        
        # Position bonus (requirements mentioned early are more important)
        position = job_desc_lower.find(req_lower)
        if position != -1:
            position_score = 1.0 - (position / len(job_description))
            score += position_score
        
        # Length bonus (specific requirements are better)
        if len(requirement) > 20:
            score += 1.0
        
        return score
    
    def _extract_quantifiable_results(self, profile_data: Dict) -> List[str]:
        """Extract quantifiable results from profile data"""
        
        results = []
        
        # Extract from experience descriptions
        if 'experience' in profile_data:
            for exp in profile_data['experience']:
                if 'description' in exp:
                    exp_results = self._extract_results_from_text(exp['description'])
                    results.extend(exp_results)
        
        # Extract from project descriptions
        if 'projects' in profile_data:
            for proj in profile_data['projects']:
                if 'description' in proj:
                    proj_results = self._extract_results_from_text(proj['description'])
                    results.extend(proj_results)
        
        return results[:3]  # Return top 3 results
    
    def _extract_results_from_text(self, text: str) -> List[str]:
        """Extract quantifiable results from text"""
        
        if isinstance(text, list):
            text = ' '.join(text)
        
        results = []
        
        for pattern in self.quantifiable_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    result = ' '.join(match)
                else:
                    result = match
                
                if result and result not in results:
                    results.append(result)
        
        return results
    
    def _craft_summary(self, components: SummaryComponents, job_description: str) -> str:
        """Craft the final professional summary"""
        
        # Template 1: Full summary with all components
        if (components.job_title and components.top_skills and 
            components.key_requirements and components.quantifiable_results):
            
            skills_text = self._format_skills(components.top_skills)
            requirement = components.key_requirements[0] if components.key_requirements else "deliver results"
            result = components.quantifiable_results[0] if components.quantifiable_results else "measurable outcomes"
            
            summary = (f"{components.job_title} with {components.years_experience} of experience in "
                      f"{skills_text}. Proven ability to {requirement} resulting in {result}.")
            
            return summary
        
        # Template 2: Summary without quantifiable results
        elif components.job_title and components.top_skills and components.key_requirements:
            
            skills_text = self._format_skills(components.top_skills)
            requirement = components.key_requirements[0]
            
            summary = (f"{components.job_title} with {components.years_experience} of experience in "
                      f"{skills_text}. Proven ability to {requirement}.")
            
            return summary
        
        # Template 3: Basic summary with skills
        elif components.job_title and components.top_skills:
            
            skills_text = self._format_skills(components.top_skills)
            
            summary = (f"{components.job_title} with {components.years_experience} of experience in "
                      f"{skills_text}.")
            
            return summary
        
        # Template 4: Fallback summary
        else:
            return self._generate_fallback_summary({}, job_description)
    
    def _format_skills(self, skills: List[str]) -> str:
        """Format skills list for summary"""
        
        if len(skills) == 1:
            return skills[0]
        elif len(skills) == 2:
            return f"{skills[0]} and {skills[1]}"
        else:
            return f"{', '.join(skills[:-1])}, and {skills[-1]}"
    
    def _generate_fallback_summary(self, profile_data: Dict, job_description: str) -> str:
        """Generate a fallback summary when data is limited"""
        
        # Try to extract basic information
        target_title = self._identify_target_job_title(job_description)
        
        if target_title and target_title != "Professional":
            return f"Experienced {target_title} with proven track record of delivering results and driving success."
        else:
            return "Experienced professional with strong technical skills and proven ability to deliver results."
