"""
Example demonstrating improved skill categorization for resume screening
"""

import json

def demonstrate_skill_categorization():
    """Show how the improved JD parser categorizes skills for better resume screening"""
    
    # Load the parsed JD data
    with open("extracted_jd_data.json", "r") as f:
        ml_jd = json.load(f)
    
    with open("extracted_jd_sample_jd.json", "r") as f:
        backend_jd = json.load(f)
    
    print("=" * 80)
    print("IMPROVED JD PARSING FOR RESUME SCREENING")
    print("=" * 80)
    
    # Example 1: ML Engineer JD
    print("\n📋 EXAMPLE 1: Senior ML Engineer")
    print("-" * 50)
    print(f"Job Title: {ml_jd['job_title']}")
    print(f"Experience Required: {ml_jd['minimum_years_experience']}")
    
    print("\n🔴 MUST HAVE SKILLS (Mandatory - All Required):")
    print(f"   {ml_jd['must_have_skills']}")
    
    print("\n🟡 GENERAL SKILLS (Should have 60%+):")
    print(f"   {ml_jd['general_skills']}")
    
    print("\n🟢 NICE TO HAVE (Bonus points):")
    print(f"   {ml_jd['nice_to_have']}")
    
    print("\n⏱️ SKILLS WITH EXPERIENCE REQUIREMENTS:")
    print(f"   {ml_jd['skills_with_experience_requirements']}")
    
    # Example 2: Backend Engineer JD
    print("\n\n📋 EXAMPLE 2: Backend Software Engineer")
    print("-" * 50)
    print(f"Job Title: {backend_jd['job_title']}")
    print(f"Experience Required: {backend_jd['minimum_years_experience']}")
    
    print("\n🔴 MUST HAVE SKILLS (Mandatory - All Required):")
    print(f"   {backend_jd['must_have_skills']}")
    
    print("\n🟡 GENERAL SKILLS (Should have 60%+):")
    print(f"   {backend_jd['general_skills']}")
    
    print("\n🟢 NICE TO HAVE (Bonus points):")
    print(f"   {backend_jd['nice_to_have']}")
    
    print("\n⏱️ SKILLS WITH EXPERIENCE REQUIREMENTS:")
    print(f"   {backend_jd['skills_with_experience_requirements']}")
    
    print("\n\n" + "=" * 80)
    print("RESUME SCREENING LOGIC")
    print("=" * 80)
    
    print("""
🔍 SCREENING CRITERIA:

1. MUST HAVE SKILLS:
   ✅ Candidate MUST have ALL these skills
   ❌ Missing any = REJECT
   
2. GENERAL SKILLS:
   ✅ Candidate should have 60%+ of these
   ⚠️  Less than 60% = Consider carefully
   
3. EXPERIENCE REQUIREMENTS:
   ✅ Check candidate's skill-specific experience
   ❌ Below minimum years = REJECT
   
4. NICE TO HAVE:
   ⭐ Bonus scoring for additional considerations
   💼 Company culture fit indicators

🎯 SCORING EXAMPLE:
   - Must Have: 100% required (Pass/Fail)
   - General: 60%+ required (Weighted score)
   - Experience: Minimum years check (Pass/Fail)
   - Nice to Have: Bonus points (0-20%)
""")

def show_screening_example():
    """Show example of how to use this for candidate screening"""
    
    print("\n" + "=" * 80)
    print("CANDIDATE SCREENING EXAMPLE")
    print("=" * 80)
    
    print("""
📄 CANDIDATE A: John Doe
Skills: Python, TensorFlow, PyTorch, Pandas, NumPy, SQL, AWS
Experience: Python (4 years), AI/ML (6 years)

🔴 MUST HAVE CHECK:
   ✅ Python ✅ TensorFlow ✅ PyTorch ✅ scikit-learn ❌ SQL ✅
   Result: MISSING scikit-learn → REJECT

📄 CANDIDATE B: Jane Smith  
Skills: Python, TensorFlow, PyTorch, scikit-learn, SQL, Pandas, NumPy
Experience: Python (3 years), AI/ML (7 years)

🔴 MUST HAVE CHECK:
   ✅ Python ✅ TensorFlow ✅ PyTorch ✅ scikit-learn ✅ SQL ✅
   Result: ALL PRESENT → PASS

🟡 GENERAL SKILLS CHECK:
   Has: Pandas ✅ NumPy ✅ statistical analysis ❌ data modeling ✅
   Score: 75% (Above 60% threshold) → PASS

⏱️ EXPERIENCE CHECK:
   Python: Has 3 years, Needs 2+ → ✅ PASS
   AI/ML: Has 7 years, Needs 5+ → ✅ PASS

🟢 NICE TO HAVE BONUS:
   +5 points for communication skills
   +3 points for willingness to learn
   
✅ FINAL RESULT: ACCEPT with 83% match score
""")

if __name__ == "__main__":
    demonstrate_skill_categorization()
    show_screening_example()
