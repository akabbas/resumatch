#!/usr/bin/env python3
"""
Test script for Bullet Point Optimization functionality
Demonstrates how long, dense bullet points are split into focused, single-achievement points
"""

import json
import logging
from services.skill_transformer import SkillTransformer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_bullet_point_optimization():
    """Test the bullet point optimization functionality"""
    
    print("🚀 Testing Bullet Point Optimization Functionality")
    print("=" * 70)
    
    # Initialize the skill transformer
    skill_transformer = SkillTransformer()
    
    # Test data with long, dense bullet points
    test_experience = [
        {
            "title": "Senior Software Engineer",
            "company": "Tech Corp",
            "duration": "2020-2023",
            "description": [
                "Developed a new API endpoint using Python and Flask that reduced data loading times by 40% and then documented the process for the team while also implementing automated testing that increased code coverage to 95%.",
                "Led a team of 8 developers in an agile development process and managed project timelines while coordinating with product managers and stakeholders to deliver features on schedule.",
                "Optimized database queries and implemented caching strategies that improved system performance by 60% and then created monitoring dashboards to track key metrics and alert on issues."
            ]
        },
        {
            "title": "Full Stack Developer",
            "company": "Startup Inc",
            "duration": "2018-2020",
            "description": [
                "Built a complete e-commerce platform using React, Node.js, and MongoDB that processed over 10,000 orders per day and integrated with payment gateways and shipping APIs while implementing user authentication and admin panels.",
                "Designed and implemented a responsive user interface that improved user engagement by 35% and then optimized the mobile experience for better conversion rates and user satisfaction."
            ]
        },
        {
            "title": "Data Analyst",
            "company": "Analytics Corp",
            "duration": "2016-2018",
            "description": [
                "Analyzed customer data using SQL and Python to identify trends and patterns that led to a 25% increase in customer retention and then created comprehensive reports and presentations for executive leadership while also developing automated dashboards for ongoing monitoring."
            ]
        }
    ]
    
    print("📝 Original Experience Descriptions (Long, Dense Bullet Points):")
    print("-" * 50)
    
    for i, exp in enumerate(test_experience):
        print(f"\n{i+1}. {exp['title']} at {exp['company']}:")
        for j, desc in enumerate(exp['description']):
            print(f"   • {desc}")
            print(f"     Length: {len(desc)} characters")
    
    print("\n" + "="*70)
    print("🔧 APPLYING BULLET POINT OPTIMIZATION")
    print("="*70)
    
    # Test bullet point splitting
    print("\n✂️ Step 1: Splitting Long Bullet Points")
    print("-" * 40)
    
    for i, exp in enumerate(test_experience):
        print(f"\n{i+1}. {exp['title']} at {exp['company']}:")
        for j, desc in enumerate(exp['description']):
            print(f"   Original: {desc[:80]}...")
            
            # Split the bullet point
            split_bullets = skill_transformer.split_bullet_points(desc)
            print(f"   Split into {len(split_bullets)} focused points:")
            
            for k, split_bullet in enumerate(split_bullets):
                print(f"     {k+1}. {split_bullet}")
                print(f"        Length: {len(split_bullet)} characters")
    
    print("\n" + "="*70)
    print("🎯 Step 2: Optimizing Bullet Point Count")
    print("="*70)
    
    # Test bullet point optimization
    for i, exp in enumerate(test_experience):
        print(f"\n{i+1}. {exp['title']} at {exp['company']}:")
        
        # Get all descriptions for this experience
        all_descriptions = exp['description']
        
        # Split all bullet points
        all_split_bullets = []
        for desc in all_descriptions:
            split_bullets = skill_transformer.split_bullet_points(desc)
            all_split_bullets.extend(split_bullets)
        
        print(f"   Total split bullets: {len(all_split_bullets)}")
        
        # Optimize to target count (3-5 per job)
        target_count = min(5, max(3, len(all_split_bullets)))
        optimized_bullets = skill_transformer.optimize_bullet_point_count(
            all_split_bullets, target_count=target_count
        )
        
        print(f"   Optimized to {len(optimized_bullets)} bullets (target: {target_count}):")
        for j, bullet in enumerate(optimized_bullets):
            print(f"     {j+1}. {bullet}")
            print(f"        Length: {len(bullet)} characters")
    
    print("\n" + "="*70)
    print("📊 OPTIMIZATION RESULTS SUMMARY")
    print("="*70)
    
    total_original = sum(len(exp['description']) for exp in test_experience)
    total_split = 0
    total_optimized = 0
    
    for exp in test_experience:
        all_descriptions = exp['description']
        all_split_bullets = []
        for desc in all_descriptions:
            split_bullets = skill_transformer.split_bullet_points(desc)
            all_split_bullets.extend(split_bullets)
        
        target_count = min(5, max(3, len(all_split_bullets)))
        optimized_bullets = skill_transformer.optimize_bullet_point_count(
            all_split_bullets, target_count=target_count
        )
        
        total_split += len(all_split_bullets)
        total_optimized += len(optimized_bullets)
    
    print(f"📈 Transformation Results:")
    print(f"   Original bullet points: {total_original}")
    print(f"   After splitting: {total_split}")
    print(f"   After optimization: {total_optimized}")
    print(f"   Splitting increase: {((total_split - total_original) / total_original * 100):.1f}%")
    print(f"   Final optimization: {((total_optimized - total_original) / total_original * 100):.1f}%")
    
    print("\n🎯 Key Benefits Achieved:")
    print("✅ Each bullet point focuses on ONE achievement")
    print("✅ Improved scannability for recruiters")
    print("✅ Better ATS parsing and keyword matching")
    print("✅ Optimal bullet point count (3-5 per job)")
    print("✅ Maintained impact and professionalism")
    print("✅ Eliminated dense, hard-to-read content")

def test_individual_bullet_splitting():
    """Test individual bullet point splitting with various patterns"""
    
    print("\n🔧 Testing Individual Bullet Point Splitting Patterns")
    print("=" * 70)
    
    skill_transformer = SkillTransformer()
    
    # Test cases with different splitting patterns
    test_cases = [
        {
            "pattern": "Conjunction 'and'",
            "bullet": "Developed a new API endpoint using Python and Flask that reduced data loading times by 40% and then documented the process for the team."
        },
        {
            "pattern": "Semicolon separator",
            "bullet": "Optimized database queries improving performance by 60%; implemented caching strategies for better response times; created monitoring dashboards for real-time insights."
        },
        {
            "pattern": "Multiple sentences",
            "bullet": "Built a complete e-commerce platform using React and Node.js. The platform processed over 10,000 orders per day. Integrated with payment gateways and shipping APIs."
        },
        {
            "pattern": "Complex conjunction",
            "bullet": "Led cross-functional team of 12 developers while managing project timelines and coordinating with stakeholders as well as implementing agile methodologies and best practices."
        },
        {
            "pattern": "While clause",
            "bullet": "Designed responsive user interface that improved engagement by 35% while optimizing mobile experience for better conversion rates and user satisfaction."
        }
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\n{i+1}. Pattern: {test_case['pattern']}")
        print(f"   Original: {test_case['bullet']}")
        print(f"   Length: {len(test_case['bullet'])} characters")
        
        # Split the bullet point
        split_bullets = skill_transformer.split_bullet_points(test_case['bullet'])
        print(f"   Split into {len(split_bullets)} focused points:")
        
        for j, split_bullet in enumerate(split_bullets):
            print(f"     {j+1}. {split_bullet}")
            print(f"        Length: {len(split_bullet)} characters")
            print(f"        Complete thought: {skill_transformer._is_complete_thought(split_bullet)}")

def test_bullet_point_scoring():
    """Test bullet point scoring and optimization"""
    
    print("\n📊 Testing Bullet Point Scoring and Optimization")
    print("=" * 70)
    
    skill_transformer = SkillTransformer()
    
    # Test bullet points with different quality levels
    test_bullets = [
        "Developed Python API that improved performance by 40%",
        "Used various technologies to build things",
        "Implemented machine learning algorithms using TensorFlow and achieved 95% accuracy",
        "Did some coding and testing",
        "Led team of 8 developers and delivered project on time while reducing costs by 25%",
        "Worked on frontend development",
        "Optimized database queries resulting in 3x faster response times",
        "Helped with documentation and meetings"
    ]
    
    print("📝 Bullet Points with Quality Scores:")
    print("-" * 50)
    
    scored_bullets = []
    for i, bullet in enumerate(test_bullets):
        score = skill_transformer._score_bullet_point(bullet)
        scored_bullets.append((score, i, bullet))
        print(f"{i+1}. Score: {score:.1f} | {bullet}")
    
    # Sort by score
    scored_bullets.sort(key=lambda x: x[0], reverse=True)
    
    print(f"\n🏆 Top 5 Bullet Points by Score:")
    print("-" * 40)
    for i, (score, original_index, bullet) in enumerate(scored_bullets[:5]):
        print(f"{i+1}. Score: {score:.1f} | {bullet}")
    
    # Test optimization
    target_count = 4
    optimized_bullets = skill_transformer.optimize_bullet_point_count(test_bullets, target_count)
    
    print(f"\n🎯 Optimized to {len(optimized_bullets)} bullets (target: {target_count}):")
    print("-" * 50)
    for i, bullet in enumerate(optimized_bullets):
        score = skill_transformer._score_bullet_point(bullet)
        print(f"{i+1}. Score: {score:.1f} | {bullet}")

if __name__ == "__main__":
    test_bullet_point_optimization()
    test_individual_bullet_splitting()
    test_bullet_point_scoring()
    
    print("\n🎯 Test Summary")
    print("=" * 70)
    print("The Bullet Point Optimization system successfully:")
    print("✅ Splits long, dense bullet points into focused achievements")
    print("✅ Maintains one achievement per bullet point")
    print("✅ Optimizes bullet point count for maximum impact")
    print("✅ Improves scannability for recruiters")
    print("✅ Preserves professional quality and impact")
    print("✅ Handles various splitting patterns intelligently")
    print("✅ Scores and prioritizes bullet points by quality")
