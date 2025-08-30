#!/usr/bin/env python3
"""
Relevance Filter Service
Filters resume content based on relevance to specific job descriptions
Ensures only the most relevant skills, experience, and projects are included
"""

import re
import logging
from typing import Dict, List, Tuple, Union, Any
from dataclasses import dataclass
import math
from collections import Counter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class RelevanceScore:
    """Represents a relevance score for a resume item"""
    item: Any
    score: float
    relevance_level: str  # 'high', 'medium', 'low'
    explanation: str
    original_index: int = 0

class RelevanceFilter:
    """Filters resume content based on relevance to job description"""
    
    def __init__(self, threshold: float = 0.3, max_items: int = None):
        """
        Initialize the RelevanceFilter
        
        Args:
            threshold: Minimum relevance score (0.0 to 1.0) for inclusion
            max_items: Maximum number of items to include per category (optional)
        """
        self.threshold = threshold
        self.max_items = max_items
        
        # Relevance levels and their score ranges
        self.relevance_levels = {
            'high': (0.7, 1.0),
            'medium': (0.4, 0.69),
            'low': (0.0, 0.39)
        }
        
        # Weight multipliers for different content types
        self.content_weights = {
            'skills': 1.2,      # Skills get higher weight
            'experience': 1.0,  # Experience gets standard weight
            'projects': 1.1,    # Projects get slightly higher weight
            'education': 0.8,   # Education gets lower weight
            'certifications': 0.9  # Certifications get medium weight
        }
        
        logger.info(f"RelevanceFilter initialized with threshold={threshold}, max_items={max_items}")
    
    def filter_resume_content(self, user_profile: Dict, job_description: str) -> Dict[str, Any]:
        """
        Filter resume content based on job description relevance
        
        Args:
            user_profile: Complete user profile with all skills, experience, etc.
            job_description: Target job description for relevance scoring
            
        Returns:
            Filtered resume data with only relevant content
        """
        try:
            logger.info("🔍 Starting relevance filtering process")
            
            # Preprocess job description
            processed_job_desc = self._preprocess_text(job_description)
            
            # Filter each content type
            filtered_data = {}
            
            # Filter skills
            if 'skills' in user_profile:
                filtered_data['skills'] = self._filter_skills(
                    user_profile['skills'], processed_job_desc
                )
            
            # Filter experience
            if 'experience' in user_profile:
                filtered_data['experience'] = self._filter_experience(
                    user_profile['experience'], processed_job_desc
                )
            
            # Filter projects
            if 'projects' in user_profile:
                filtered_data['projects'] = self._filter_projects(
                    user_profile['projects'], processed_job_desc
                )
            
            # Filter education (usually keep all, but score for ordering)
            if 'education' in user_profile:
                filtered_data['education'] = self._filter_education(
                    user_profile['education'], processed_job_desc
                )
            
            # Filter certifications
            if 'certifications' in user_profile:
                filtered_data['certifications'] = self._filter_certifications(
                    user_profile['certifications'], processed_job_desc
                )
            
            # Keep other fields that don't need filtering
            for key in ['summary', 'name', 'contact_info', 'personal_info']:
                if key in user_profile:
                    filtered_data[key] = user_profile[key]
            
            # Add transparency note
            filtered_data['transparency_note'] = (
                "This resume has been intelligently tailored to highlight your most relevant "
                "experience for this specific role."
            )
            
            # Log filtering results
            self._log_filtering_results(user_profile, filtered_data)
            
            return filtered_data
            
        except Exception as e:
            logger.error(f"Error during relevance filtering: {e}")
            # Return original profile if filtering fails
            return user_profile
    
    def _filter_skills(self, skills: List[str], job_desc: str) -> List[str]:
        """Filter skills based on relevance to job description"""
        if not skills:
            return []
        
        scored_skills = []
        
        for i, skill in enumerate(skills):
            score = self._calculate_skill_relevance(skill, job_desc)
            relevance_level = self._get_relevance_level(score)
            
            scored_skills.append(RelevanceScore(
                item=skill,
                score=score,
                relevance_level=relevance_level,
                explanation=self._explain_skill_relevance(skill, score, job_desc),
                original_index=i
            ))
        
        # Sort by relevance score (highest first)
        scored_skills.sort(key=lambda x: x.score, reverse=True)
        
        # Filter by threshold and apply max_items limit
        filtered_skills = []
        for scored_skill in scored_skills:
            if scored_skill.score >= self.threshold:
                filtered_skills.append(scored_skill.item)
                if self.max_items and len(filtered_skills) >= self.max_items:
                    break
        
        logger.info(f"Skills filtered: {len(skills)} → {len(filtered_skills)} (threshold: {self.threshold})")
        return filtered_skills
    
    def _filter_experience(self, experience: List[Dict], job_desc: str) -> List[Dict]:
        """Filter experience entries based on relevance to job description"""
        if not experience:
            return []
        
        scored_experience = []
        
        for i, exp in enumerate(experience):
            # Calculate relevance for the entire experience entry
            exp_text = self._extract_experience_text(exp)
            score = self._calculate_text_relevance(exp_text, job_desc)
            relevance_level = self._get_relevance_level(score)
            
            scored_experience.append(RelevanceScore(
                item=exp,
                score=score,
                relevance_level=relevance_level,
                explanation=self._explain_experience_relevance(exp, score, job_desc),
                original_index=i
            ))
        
        # Sort by relevance score (highest first)
        scored_experience.sort(key=lambda x: x.score, reverse=True)
        
        # Filter by threshold and apply max_items limit
        filtered_experience = []
        for scored_exp in scored_experience:
            if scored_exp.score >= self.threshold:
                filtered_experience.append(scored_exp.item)
                if self.max_items and len(filtered_experience) >= self.max_items:
                    break
        
        logger.info(f"Experience filtered: {len(experience)} → {len(filtered_experience)} (threshold: {self.threshold})")
        return filtered_experience
    
    def _filter_projects(self, projects: List[Dict], job_desc: str) -> List[Dict]:
        """Filter projects based on relevance to job description"""
        if not projects:
            return []
        
        scored_projects = []
        
        for i, project in enumerate(projects):
            # Calculate relevance for the entire project
            project_text = self._extract_project_text(project)
            score = self._calculate_text_relevance(project_text, job_desc)
            relevance_level = self._get_relevance_level(score)
            
            scored_projects.append(RelevanceScore(
                item=project,
                score=score,
                relevance_level=relevance_level,
                explanation=self._explain_project_relevance(project, score, job_desc),
                original_index=i
            ))
        
        # Sort by relevance score (highest first)
        scored_projects.sort(key=lambda x: x.score, reverse=True)
        
        # Filter by threshold and apply max_items limit
        filtered_projects = []
        for scored_project in scored_projects:
            if scored_project.score >= self.threshold:
                filtered_projects.append(scored_project.item)
                if self.max_items and len(filtered_projects) >= self.max_items:
                    break
        
        logger.info(f"Projects filtered: {len(projects)} → {len(filtered_projects)} (threshold: {self.threshold})")
        return filtered_projects
    
    def _filter_education(self, education: List[Dict], job_desc: str) -> List[Dict]:
        """Filter education entries (usually keep all, but score for ordering)"""
        if not education:
            return []
        
        # Education is typically kept but can be reordered by relevance
        scored_education = []
        
        for i, edu in enumerate(education):
            edu_text = self._extract_education_text(edu)
            score = self._calculate_text_relevance(edu_text, job_desc)
            relevance_level = self._get_relevance_level(score)
            
            scored_education.append(RelevanceScore(
                item=edu,
                score=score,
                relevance_level=relevance_level,
                explanation=self._explain_education_relevance(edu, score, job_desc),
                original_index=i
            ))
        
        # Sort by relevance score (highest first) but keep all
        scored_education.sort(key=lambda x: x.score, reverse=True)
        
        # Return all education entries in relevance order
        filtered_education = [scored_edu.item for scored_edu in scored_education]
        
        logger.info(f"Education reordered by relevance: {len(education)} entries")
        return filtered_education
    
    def _filter_certifications(self, certifications: List[str], job_desc: str) -> List[str]:
        """Filter certifications based on relevance to job description"""
        if not certifications:
            return []
        
        scored_certs = []
        
        for i, cert in enumerate(certifications):
            score = self._calculate_text_relevance(cert, job_desc)
            relevance_level = self._get_relevance_level(score)
            
            scored_certs.append(RelevanceScore(
                item=cert,
                score=score,
                relevance_level=relevance_level,
                explanation=self._explain_certification_relevance(cert, score, job_desc),
                original_index=i
            ))
        
        # Sort by relevance score (highest first)
        scored_certs.sort(key=lambda x: x.score, reverse=True)
        
        # Filter by threshold and apply max_items limit
        filtered_certs = []
        for scored_cert in scored_certs:
            if scored_cert.score >= self.threshold:
                filtered_certs.append(scored_cert.item)
                if self.max_items and len(filtered_certs) >= self.max_items:
                    break
        
        logger.info(f"Certifications filtered: {len(certifications)} → {len(filtered_certs)} (threshold: {self.threshold})")
        return filtered_certs
    
    def _calculate_skill_relevance(self, skill: str, job_desc: str) -> float:
        """Calculate relevance score for a skill against job description"""
        if not skill or not job_desc:
            return 0.0
        
        # Convert to lowercase for comparison
        skill_lower = skill.lower().strip()
        job_desc_lower = job_desc.lower()
        
        # Direct match gets highest score
        if skill_lower in job_desc_lower:
            return 1.0
        
        # Partial match gets high score
        if any(word in job_desc_lower for word in skill_lower.split()):
            return 0.8
        
        # Check for related terms (synonyms, abbreviations)
        related_terms = self._get_related_terms(skill_lower)
        if any(term in job_desc_lower for term in related_terms):
            return 0.6
        
        # Check for category matches
        if self._check_category_match(skill_lower, job_desc_lower):
            return 0.4
        
        # No match
        return 0.0
    
    def _calculate_text_relevance(self, text: str, job_desc: str) -> float:
        """Calculate relevance score for longer text against job description"""
        if not text or not job_desc:
            return 0.0
        
        # Convert to lowercase
        text_lower = text.lower()
        job_desc_lower = job_desc.lower()
        
        # Extract key terms from both texts
        text_terms = self._extract_key_terms(text_lower)
        job_terms = self._extract_key_terms(job_desc_lower)
        
        if not text_terms or not job_terms:
            return 0.0
        
        # Calculate TF-IDF similarity
        similarity = self._calculate_tfidf_similarity(text_terms, job_terms)
        
        return similarity
    
    def _extract_key_terms(self, text: str) -> List[str]:
        """Extract key terms from text, removing common stop words"""
        # Common stop words to remove
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those'
        }
        
        # Extract words and filter
        words = re.findall(r'\b\w+\b', text.lower())
        key_terms = [word for word in words if word not in stop_words and len(word) > 2]
        
        return key_terms
    
    def _calculate_tfidf_similarity(self, text_terms: List[str], job_terms: List[str]) -> float:
        """Calculate TF-IDF similarity between two sets of terms"""
        if not text_terms or not job_terms:
            return 0.0
        
        # Count term frequencies
        text_freq = Counter(text_terms)
        job_freq = Counter(job_terms)
        
        # Calculate TF-IDF scores
        text_tfidf = self._calculate_tfidf_scores(text_freq, text_terms)
        job_tfidf = self._calculate_tfidf_scores(job_freq, job_terms)
        
        # Calculate cosine similarity
        similarity = self._cosine_similarity(text_tfidf, job_tfidf)
        
        return similarity
    
    def _calculate_tfidf_scores(self, term_freq: Counter, all_terms: List[str]) -> Dict[str, float]:
        """Calculate TF-IDF scores for terms"""
        total_terms = len(all_terms)
        unique_terms = len(set(all_terms))
        
        tfidf_scores = {}
        for term, freq in term_freq.items():
            # TF: term frequency
            tf = freq / total_terms
            
            # IDF: inverse document frequency (simplified)
            idf = math.log(unique_terms / freq) if freq > 0 else 0
            
            tfidf_scores[term] = tf * idf
        
        return tfidf_scores
    
    def _cosine_similarity(self, vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
        """Calculate cosine similarity between two TF-IDF vectors"""
        # Get all unique terms
        all_terms = set(vec1.keys()) | set(vec2.keys())
        
        if not all_terms:
            return 0.0
        
        # Calculate dot product and magnitudes
        dot_product = 0.0
        mag1 = 0.0
        mag2 = 0.0
        
        for term in all_terms:
            val1 = vec1.get(term, 0.0)
            val2 = vec2.get(term, 0.0)
            
            dot_product += val1 * val2
            mag1 += val1 * val1
            mag2 += val2 * val2
        
        mag1 = math.sqrt(mag1)
        mag2 = math.sqrt(mag2)
        
        if mag1 == 0 or mag2 == 0:
            return 0.0
        
        similarity = dot_product / (mag1 * mag2)
        return max(0.0, min(1.0, similarity))  # Clamp to [0, 1]
    
    def _get_related_terms(self, skill: str) -> List[str]:
        """Get related terms for a skill (synonyms, abbreviations, etc.)"""
        # Common skill mappings
        skill_mappings = {
            'python': ['py', 'python3', 'python2', 'django', 'flask', 'pandas'],
            'javascript': ['js', 'node', 'react', 'vue', 'angular', 'typescript'],
            'java': ['spring', 'hibernate', 'maven', 'gradle'],
            'sql': ['mysql', 'postgresql', 'oracle', 'database', 'db'],
            'aws': ['amazon web services', 'ec2', 's3', 'lambda', 'cloud'],
            'docker': ['containerization', 'kubernetes', 'k8s', 'containers'],
            'git': ['github', 'gitlab', 'version control', 'vcs'],
            'agile': ['scrum', 'kanban', 'sprint', 'iterative'],
            'machine learning': ['ml', 'ai', 'artificial intelligence', 'deep learning'],
            'data analysis': ['analytics', 'bi', 'business intelligence', 'reporting']
        }
        
        return skill_mappings.get(skill, [])
    
    def _check_category_match(self, skill: str, job_desc: str) -> bool:
        """Check if skill belongs to a category mentioned in job description"""
        # Skill categories
        categories = {
            'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust'],
            'databases': ['sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch'],
            'cloud': ['aws', 'azure', 'gcp', 'kubernetes', 'docker', 'terraform'],
            'frontend': ['html', 'css', 'react', 'vue', 'angular', 'bootstrap'],
            'backend': ['node.js', 'express', 'django', 'flask', 'spring', 'asp.net'],
            'devops': ['ci/cd', 'jenkins', 'gitlab ci', 'ansible', 'chef', 'puppet'],
            'data': ['pandas', 'numpy', 'matplotlib', 'tableau', 'power bi', 'excel']
        }
        
        for category, skills in categories.items():
            if skill in skills and category in job_desc:
                return True
        
        return False
    
    def _get_relevance_level(self, score: float) -> str:
        """Get relevance level based on score"""
        if score >= 0.7:
            return 'high'
        elif score >= 0.4:
            return 'medium'
        else:
            return 'low'
    
    def _extract_experience_text(self, experience: Dict) -> str:
        """Extract all text from an experience entry"""
        text_parts = []
        
        if 'title' in experience:
            text_parts.append(str(experience['title']))
        if 'company' in experience:
            text_parts.append(str(experience['company']))
        if 'description' in experience:
            if isinstance(experience['description'], list):
                text_parts.extend(experience['description'])
            else:
                text_parts.append(str(experience['description']))
        
        return ' '.join(text_parts)
    
    def _extract_project_text(self, project: Dict) -> str:
        """Extract all text from a project entry"""
        text_parts = []
        
        if 'name' in project:
            text_parts.append(str(project['name']))
        if 'description' in project:
            if isinstance(project['description'], list):
                text_parts.extend(project['description'])
            else:
                text_parts.append(str(project['description']))
        if 'technologies' in project:
            if isinstance(project['technologies'], list):
                text_parts.extend(project['technologies'])
            else:
                text_parts.append(str(project['technologies']))
        
        return ' '.join(text_parts)
    
    def _extract_education_text(self, education: Dict) -> str:
        """Extract all text from an education entry"""
        text_parts = []
        
        if 'degree' in education:
            text_parts.append(str(education['degree']))
        if 'institution' in education:
            text_parts.append(str(education['institution']))
        if 'description' in education:
            text_parts.append(str(education['description']))
        
        return ' '.join(text_parts)
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for better matching"""
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep alphanumeric and spaces
        text = re.sub(r'[^\w\s]', ' ', text)
        
        return text.strip()
    
    def _explain_skill_relevance(self, skill: str, score: float, job_desc: str) -> str:
        """Generate explanation for skill relevance score"""
        if score >= 0.8:
            return f"'{skill}' directly matches job requirements"
        elif score >= 0.6:
            return f"'{skill}' is related to job requirements"
        elif score >= 0.4:
            return f"'{skill}' is in a category mentioned in job description"
        else:
            return f"'{skill}' has low relevance to job requirements"
    
    def _explain_experience_relevance(self, experience: Dict, score: float, job_desc: str) -> str:
        """Generate explanation for experience relevance score"""
        title = experience.get('title', 'Unknown')
        if score >= 0.7:
            return f"'{title}' role highly relevant to job requirements"
        elif score >= 0.4:
            return f"'{title}' role moderately relevant to job requirements"
        else:
            return f"'{title}' role has low relevance to job requirements"
    
    def _explain_project_relevance(self, project: Dict, score: float, job_desc: str) -> str:
        """Generate explanation for project relevance score"""
        name = project.get('name', 'Unknown')
        if score >= 0.7:
            return f"'{name}' project highly relevant to job requirements"
        elif score >= 0.4:
            return f"'{name}' project moderately relevant to job requirements"
        else:
            return f"'{name}' project has low relevance to job requirements"
    
    def _explain_certification_relevance(self, cert: str, score: float, job_desc: str) -> str:
        """Generate explanation for certification relevance score"""
        if score >= 0.7:
            return f"'{cert}' certification highly relevant to job requirements"
        elif score >= 0.4:
            return f"'{cert}' certification moderately relevant to job requirements"
        else:
            return f"'{cert}' certification has low relevance to job requirements"
    
    def _explain_education_relevance(self, education: Dict, score: float, job_desc: str) -> str:
        """Generate explanation for education relevance score"""
        degree = education.get('degree', 'Unknown')
        if score >= 0.7:
            return f"'{degree}' degree highly relevant to job requirements"
        elif score >= 0.4:
            return f"'{degree}' degree moderately relevant to job requirements"
        else:
            return f"'{degree}' degree has low relevance to job requirements"
    
    def _log_filtering_results(self, original_profile: Dict, filtered_data: Dict):
        """Log the results of the filtering process"""
        logger.info("📊 Relevance Filtering Results:")
        
        for content_type in ['skills', 'experience', 'projects', 'certifications']:
            if content_type in original_profile and content_type in filtered_data:
                original_count = len(original_profile[content_type])
                filtered_count = len(filtered_data[content_type])
                reduction = original_count - filtered_count
                
                if reduction > 0:
                    logger.info(f"  {content_type.title()}: {original_count} → {filtered_count} (-{reduction})")
                else:
                    logger.info(f"  {content_type.title()}: {original_count} → {filtered_count} (no change)")
        
        logger.info(f"✅ Relevance filtering completed with threshold {self.threshold}")

def filter_resume_by_relevance(user_profile: Dict, job_description: str, 
                             threshold: float = 0.3, max_items: int = None) -> Dict[str, Any]:
    """
    Convenience function for relevance filtering
    
    Args:
        user_profile: Complete user profile
        job_description: Target job description
        threshold: Minimum relevance score (0.0 to 1.0)
        max_items: Maximum items per category
        
    Returns:
        Filtered resume data
    """
    filter_service = RelevanceFilter(threshold=threshold, max_items=max_items)
    return filter_service.filter_resume_content(user_profile, job_description)
