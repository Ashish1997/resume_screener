"""
Demonstration of the Resume-JD Matching System
Shows how the system evaluates different candidate-job combinations
"""

import json
from resume_jd_matcher import ResumeJDMatcher

def run_comparative_analysis():
    """Demonstrate the matching system with different JD-Resume combinations"""
    
    import os
    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        raise ValueError("OPENAI_API_KEY environment variable is not set. Please set it before running the script.")
    
    # Initialize matcher
    matcher = ResumeJDMatcher(API_KEY)
    
    print("=" * 100)
    print("RESUME-JD MATCHING SYSTEM DEMONSTRATION")
    print("=" * 100)
    
    # Test scenarios
    scenarios = [
        {
            "name": "Scenario 1: Data Scientist vs Backend Developer JD",
            "description": "Testing role mismatch - shows how system penalizes poor fit",
            "jd_file": "extracted_jd_sample_jd.json",
            "resume_file": "extracted_resume_data.json",
            "expected_result": "Lower score due to role mismatch"
        },
        {
            "name": "Scenario 2: Data Scientist vs ML Engineer JD", 
            "description": "Testing good role match - shows high compatibility",
            "jd_file": "extracted_jd_data.json",
            "resume_file": "extracted_resume_data.json", 
            "expected_result": "High score due to excellent fit"
        }
    ]
    
    results = []
    
    for scenario in scenarios:
        print(f"\n{scenario['name']}")
        print(f"📄 Description: {scenario['description']}")
        print(f"🎯 Expected: {scenario['expected_result']}")
        print("-" * 80)
        
        try:
            scores, detailed_result = matcher.evaluate_candidate(
                scenario['jd_file'], 
                scenario['resume_file']
            )
            
            # Store results for comparison
            results.append({
                'scenario': scenario['name'],
                'overall_score': scores.overall_score,
                'recommendation': scores.recommendation,
                'key_scores': {
                    'job_title_alignment': scores.job_title_alignment,
                    'must_have_skills': scores.must_have_skills,
                    'role_description_fit': scores.role_description_fit,
                    'minimum_years_experience': scores.minimum_years_experience
                }
            })
            
            print(f"🎯 OVERALL SCORE: {scores.overall_score:.2f}/10")
            print(f"📋 RECOMMENDATION: {scores.recommendation}")
            print(f"👤 Job Title Alignment: {scores.job_title_alignment:.1f}/10")
            print(f"🔴 Must Have Skills: {scores.must_have_skills:.1f}/10")
            print(f"📝 Role Fit: {scores.role_description_fit:.1f}/10")
            print(f"⏰ Experience: {scores.minimum_years_experience:.1f}/10")
            
        except Exception as e:
            print(f"❌ Error in {scenario['name']}: {str(e)}")
    
    # Comparative analysis
    print(f"\n{'='*100}")
    print("COMPARATIVE ANALYSIS")
    print("="*100)
    
    if len(results) >= 2:
        print(f"\n📊 SCORE COMPARISON:")
        for i, result in enumerate(results, 1):
            print(f"   {i}. {result['scenario']}: {result['overall_score']:.2f}/10 ({result['recommendation']})")
        
        score_difference = abs(results[0]['overall_score'] - results[1]['overall_score'])
        print(f"\n📈 Score Difference: {score_difference:.2f} points")
        
        if score_difference > 2.0:
            print("   💡 Significant difference - system effectively distinguishes role fit!")
        elif score_difference > 1.0:
            print("   💡 Moderate difference - good discrimination capability")
        else:
            print("   💡 Small difference - candidates are similarly suitable")

def show_system_capabilities():
    """Show the key capabilities and benefits of the matching system"""
    
    print(f"\n{'='*100}")
    print("SYSTEM CAPABILITIES & BENEFITS")
    print("="*100)
    
    capabilities = [
        {
            "feature": "🎯 Intelligent Role Matching",
            "description": "Evaluates job title alignment considering career progression",
            "benefit": "Prevents role mismatches and unrealistic expectations"
        },
        {
            "feature": "🔴 Critical Skills Assessment", 
            "description": "Heavily weights must-have skills with experience depth analysis",
            "benefit": "Ensures candidates can perform core job functions"
        },
        {
            "feature": "📊 Weighted Scoring System",
            "description": "Different criteria have different importance levels",
            "benefit": "Reflects real hiring priorities and decision factors"
        },
        {
            "feature": "🧠 Experience Requirements Validation",
            "description": "Matches specific skill experience against job requirements", 
            "benefit": "Validates proficiency levels for critical technologies"
        },
        {
            "feature": "🎁 Bonus Point System",
            "description": "Rewards nice-to-have skills without penalizing absence",
            "benefit": "Identifies standout candidates with extra value"
        },
        {
            "feature": "📝 Detailed Analysis & Reasoning",
            "description": "Provides explanations for every score and recommendation",
            "benefit": "Enables informed decision-making and feedback"
        }
    ]
    
    print("\n🚀 KEY FEATURES:")
    for cap in capabilities:
        print(f"\n   {cap['feature']}")
        print(f"   📋 What: {cap['description']}")
        print(f"   💼 Benefit: {cap['benefit']}")

def show_scoring_weights():
    """Display the scoring weights used in the system"""
    
    print(f"\n{'='*100}")
    print("SCORING WEIGHTS & METHODOLOGY")  
    print("="*100)
    
    matcher = ResumeJDMatcher("dummy")  # Just to access weights
    
    print(f"\n⚖️ CRITERIA WEIGHTS (Total: 100%):")
    
    # Sort by weight (highest to lowest)
    sorted_weights = sorted(matcher.weights.items(), key=lambda x: x[1], reverse=True)
    
    for criterion, weight in sorted_weights:
        weight_pct = weight * 100
        
        # Add emojis based on weight importance
        if weight >= 0.20:
            importance = "🔴 CRITICAL"
        elif weight >= 0.10:
            importance = "🟡 HIGH"
        elif weight >= 0.05:
            importance = "🟢 MEDIUM"
        else:
            importance = "💎 BONUS"
        
        formatted_name = criterion.replace('_', ' ').title()
        print(f"   {formatted_name}: {weight_pct:.1f}% {importance}")
    
    print(f"\n📋 SCORING PHILOSOPHY:")
    print("   • Must-have skills carry the highest weight (25%) - these are non-negotiable")
    print("   • Key duties & responsibilities (15%) - can they do the job?")
    print("   • General skills (12%) & Role fit (12%) - supporting capabilities")
    print("   • Experience requirements (11%) & Minimum experience (10%) - qualification baseline")
    print("   • Nice-to-have items (location, certifications, bonus skills) carry lower weights")
    print("   • System balances technical fit with practical considerations")

def generate_hiring_recommendations():
    """Generate actionable hiring recommendations based on scoring"""
    
    print(f"\n{'='*100}")
    print("HIRING DECISION FRAMEWORK")
    print("="*100)
    
    framework = [
        {
            "score_range": "9.0 - 10.0",
            "decision": "🟢 STRONG ACCEPT",
            "action": "Fast-track to final rounds",
            "description": "Excellent fit across all criteria"
        },
        {
            "score_range": "7.5 - 8.9", 
            "decision": "🟡 ACCEPT",
            "action": "Proceed with technical interview",
            "description": "Good fit with minor gaps"
        },
        {
            "score_range": "6.0 - 7.4",
            "decision": "🟠 CONSIDER", 
            "action": "Deep dive on key concerns",
            "description": "Decent fit but significant gaps to evaluate"
        },
        {
            "score_range": "4.0 - 5.9",
            "decision": "🔴 WEAK CONSIDER",
            "action": "Only if desperate or candidate shows high potential",
            "description": "Poor fit with multiple gaps"
        },
        {
            "score_range": "0.0 - 3.9",
            "decision": "❌ REJECT", 
            "action": "Politely decline",
            "description": "Fundamental misalignment"
        }
    ]
    
    print(f"\n📊 DECISION MATRIX:")
    for level in framework:
        print(f"\n   Score {level['score_range']}: {level['decision']}")
        print(f"   🎯 Action: {level['action']}")
        print(f"   📝 Rationale: {level['description']}")
    
    print(f"\n💡 ADDITIONAL CONSIDERATIONS:")
    print("   • Always review detailed analysis for context")
    print("   • Pay special attention to must-have skills scores")
    print("   • Consider candidate growth potential and learning ability")
    print("   • Factor in team needs and cultural fit indicators")
    print("   • Use scoring as guidance, not absolute decision")

if __name__ == "__main__":
    # Run comprehensive demonstration
    run_comparative_analysis()
    show_system_capabilities()
    show_scoring_weights()
    generate_hiring_recommendations()
    
    print(f"\n{'='*100}")
    print("🎉 DEMONSTRATION COMPLETE!")
    print("💼 The Resume-JD Matching System provides:")
    print("   • Objective, data-driven candidate evaluation")
    print("   • Consistent scoring across all applicants") 
    print("   • Detailed insights for informed hiring decisions")
    print("   • Scalable solution for high-volume recruitment")
    print("="*100)
