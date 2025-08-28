#!/usr/bin/env python3
"""
Test script for enhanced Harvard-style resume generation
Demonstrates the new validation, language enhancement, and spell-check features
"""

import json
import logging
from harvard_pdf_generator import HarvardStylePDFGenerator
from resume_validator import ResumeValidator
from services.skill_transformer import SkillTransformer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_harvard_enhancement():
    """Test the enhanced Harvard-style resume generation"""
    
    # Test resume data with common violations
    test_resume = {
        "summary": "I am a software engineer who helped develop web applications and worked on various projects",
        "experience": [
            {
                "title": "Software Engineer",
                "company": "Tech Corp",
                "duration": "2020-2023",
                "description": [
                    "I worked on Python applications and helped with debugging",
                    "Was involved in code reviews and assisted with testing",
                    "Made some improvements to the system performance",
                    "Helped manage a team of developers and participated in meetings"
                ]
            },
            {
                "title": "Junior Developer",
                "company": "Startup Inc",
                "duration": "2018-2020",
                "description": [
                    "I did coding tasks and helped with documentation",
                    "Was told to work on frontend features",
                    "Got some experience with JavaScript and React",
                    "Put together a few small projects"
                ]
            }
        ],
        "skills": ["Python", "JavaScript", "React", "AWS", "Docker"],
        "education": [
            {
                "degree": "Bachelor of Science in Computer Science",
                "institution": "University of Technology",
                "year": "2018",
                "gpa": "3.8/4.0"
            }
        ]
    }
    
    print("🚀 Testing Enhanced Harvard-Style Resume Generation")
    print("=" * 60)
    
    # Test 1: Skill Transformer Enhancement
    print("\n📝 Test 1: Skill Transformer Language Enhancement")
    print("-" * 40)
    
    try:
        skill_transformer = SkillTransformer()
        
        # Test individual transformations
        test_texts = [
            "I helped develop the application",
            "Was involved in the project",
            "Made some improvements",
            "Worked on various features"
        ]
        
        for text in test_texts:
            enhanced = skill_transformer.transform_description(text, "Software Engineer")
            print(f"Original: {text}")
            print(f"Enhanced: {enhanced}")
            print()
        
        # Test full experience enhancement
        enhanced_experience = skill_transformer.transform_description(
            test_resume["experience"][0]["description"], 
            "Software Engineer"
        )
        print("Enhanced Experience Descriptions:")
        for desc in enhanced_experience:
            print(f"• {desc}")
        
    except Exception as e:
        print(f"❌ Skill Transformer test failed: {e}")
    
    # Test 2: Resume Validation
    print("\n✅ Test 2: Resume Validation")
    print("-" * 40)
    
    try:
        validator = ResumeValidator()
        validation_results = validator.validate_resume(test_resume)
        
        print(f"Compliance Score: {validation_results['compliance_score']}/100")
        print(f"Overall Grade: {validation_results['overall_grade']}")
        print(f"Total Violations: {validation_results['total_violations']}")
        
        if validation_results['violations']:
            print("\nViolations Found:")
            for severity, violations in validation_results['violations'].items():
                if violations:
                    print(f"\n{severity.upper()}:")
                    for violation in violations[:3]:  # Show top 3
                        print(f"  • {violation['message']}")
                        print(f"    Text: '{violation['matched_text']}'")
        
        print("\nRecommendations:")
        for rec in validation_results['recommendations'][:5]:  # Show top 5
            print(f"  {rec}")
            
    except Exception as e:
        print(f"❌ Resume Validation test failed: {e}")
    
    # Test 3: Harvard PDF Generation with Enhancement
    print("\n📄 Test 3: Harvard PDF Generation with Enhancement")
    print("-" * 40)
    
    try:
        # Create generator with validation enabled
        generator = HarvardStylePDFGenerator(max_pages=2, enable_validation=True)
        
        # Generate PDF (this will enhance content and validate)
        output_path = "test_enhanced_harvard_resume.pdf"
        
        print("Generating enhanced Harvard-style PDF...")
        result = generator.generate_harvard_pdf(
            test_resume, 
            output_path, 
            "John Doe", 
            "john@example.com | 555-1234 | New York",
            "Software Engineer Python React AWS"
        )
        
        print(f"✅ PDF generated: {result}")
        
        # Get validation results
        validation_results = generator.get_validation_results()
        spell_check_results = generator.get_spell_check_results()
        
        print(f"\n📊 Final Validation Results:")
        print(f"  Compliance Score: {validation_results['compliance_score']}/100")
        print(f"  Grade: {validation_results['overall_grade']}")
        print(f"  Total Violations: {validation_results['total_violations']}")
        
        print(f"\n🔤 Spell-Check Results:")
        if spell_check_results['spell_check_enabled']:
            print(f"  Words Checked: {spell_check_results['total_words']}")
            print(f"  Spell-Check Passed: {spell_check_results['spell_check_passed']}")
            if not spell_check_results['spell_check_passed']:
                print(f"  Misspelled Words: {len(spell_check_results['misspelled_words'])}")
                for word, correction in spell_check_results['corrections'].items():
                    print(f"    '{word}' → '{correction}'")
        else:
            print(f"  Spell-Check: {spell_check_results['message']}")
        
    except Exception as e:
        print(f"❌ Harvard PDF Generation test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n🎯 Test Summary")
    print("=" * 60)
    print("The enhanced Harvard-style resume generator now provides:")
    print("✅ Automatic language enhancement following Harvard principles")
    print("✅ Comprehensive validation against Harvard rules")
    print("✅ Spell-checking for professional quality")
    print("✅ Detailed compliance scoring and recommendations")
    print("✅ Integration with skill transformation for job relevance")

if __name__ == "__main__":
    test_harvard_enhancement()
