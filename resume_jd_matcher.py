import json
import os
from typing import Dict, Any, Tuple
from openai import OpenAI
from dataclasses import dataclass

@dataclass
class MatchingScores:
    """Data class to hold all matching scores"""
    job_title_alignment: float
    role_description_fit: float
    minimum_years_experience: float
    key_duties_responsibilities: float
    must_have_skills: float
    general_skills: float
    nice_to_have_skills: float
    job_location: float
    education: float
    soft_skills: float
    nice_to_have_certifications: float
    skills_with_experience_requirements: float
    overall_score: float
    recommendation: str
    detailed_analysis: str

class ResumeJDMatcher:
    def __init__(self, api_key: str):
        """Initialize the matcher with OpenAI API key"""
        self.client = OpenAI(api_key=api_key)
        
        # Define weights for different criteria (total = 1.0)
        self.weights = {
            'job_title_alignment': 0.08,
            'role_description_fit': 0.10,
            'minimum_years_experience': 0.09,
            'key_duties_responsibilities': 0.13,
            'must_have_skills': 0.22,  # Highest weight - most critical
            'general_skills': 0.12,
            'nice_to_have_skills': 0.03,  # Bonus points
            'job_location': 0.02,  # Bonus points
            'education': 0.06,
            'soft_skills': 0.04,
            'nice_to_have_certifications': 0.02,  # Bonus points
            'skills_with_experience_requirements': 0.09
        }

    def create_matching_prompt(self, jd_data: Dict[str, Any], resume_data: Dict[str, Any]) -> str:
        """Create an expert prompt for candidate-JD matching evaluation"""
        
        prompt = f"""
SYSTEM: You are an expert HR recruiter and technical hiring manager with 15+ years of experience in talent acquisition. Your task is to evaluate how well a candidate matches a specific job description by providing detailed scoring across multiple criteria.

USER: Please conduct a comprehensive candidate-job fit analysis. You must evaluate each criterion independently and provide scores out of 10 for each category, along with detailed reasoning.

=== JOB DESCRIPTION ===
{json.dumps(jd_data, indent=2)}

=== CANDIDATE PROFILE ===
{json.dumps(resume_data, indent=2)}

=== EVALUATION CRITERIA ===

**CRITICAL INSTRUCTIONS:**
1. Score each criterion independently on a scale of 0-10
2. Provide detailed reasoning for each score
3. Be objective and consider industry standards
4. Account for career progression and growth potential
5. Consider context and domain transfers

**SCORING FRAMEWORK:**

1. **JOB TITLE ALIGNMENT (0-10)**
   - Compare JD job_title with candidate's designation
   - Consider natural career progression (Data Scientist → Senior Data Scientist = good fit)
   - Penalize major role mismatches (Data Scientist → React Developer = 0-2 points)
   - Account for seniority levels and experience alignment
   - 8-10: Perfect/natural progression match
   - 5-7: Related but different seniority/focus
   - 2-4: Different but transferable domain
   - 0-1: Complete mismatch

2. **ROLE DESCRIPTION FIT (0-10)**
   - Analyze candidate's profile_summary, candidate_specialization, project_domains
   - Check alignment with role_description requirements
   - Consider key_projects relevance and certifications
   - Evaluate if candidate can fulfill the described role
   - Look for domain expertise and technology stack alignment

3. **MINIMUM YEARS EXPERIENCE (0-10)**
   - Compare candidate's working_experience with minimum_years_experience
   - Scoring logic:
     * Meets or exceeds requirement: 10/10
     * 20% less than required: 7/10
     * 40% less than required: 5/10
     * 50% or more less than required: 0/10
   - Consider quality of experience over just quantity

4. **KEY DUTIES & RESPONSIBILITIES (0-10)**
   - Evaluate candidate's capability to handle key_duties_responsibilities
   - Analyze: profile_summary, skills_acquired_during_education, project_domains
   - Review: candidate_specialization, key_projects, skills, awards
   - Assess leadership experience if role requires it
   - Consider hands-on vs management experience alignment

5. **MUST HAVE SKILLS (0-10)** [CRITICAL - HIGHEST IMPACT]
   - Check if candidate possesses ALL must_have_skills
   - Analyze skill_years_experience for proficiency depth
   - Consider skills_acquired_during_education for foundational knowledge
   - Scoring approach:
     * Has all skills with extensive experience: 10/10
     * Has most skills with good experience: 7-8/10
     * Has some skills or limited experience: 4-6/10
     * Missing critical must-have skills: 0-3/10
   - Weight experience quality and recency

6. **GENERAL SKILLS (0-10)**
   - Check how many general_skills the candidate possesses
   - More forgiving than must_have_skills
   - Consider complementary and transferable skills
   - 60%+ match with good experience: 8-10/10
   - 40-60% match: 6-7/10
   - 20-40% match: 3-5/10
   - <20% match: 0-2/10

7. **NICE TO HAVE SKILLS (0-10)** [BONUS CATEGORY]
   - Reward candidate for having nice_to_have skills
   - No penalty for missing these skills
   - More nice-to-have skills = higher score
   - Consider how these skills add value to the role

8. **JOB LOCATION (0-10)** [BONUS CATEGORY]
   - Compare current_working_location with job_location
   - Perfect match: 10/10
   - Same country/region: 7-8/10
   - Remote work compatibility: 5-6/10
   - Relocation required: 3-4/10
   - No penalty for location mismatch

9. **EDUCATION (0-10)**
   - Compare candidate's highest_degree with required education
   - Higher than required: 10/10
   - Meets exactly: 8-9/10
   - Slightly lower but relevant experience: 6-7/10
   - Significantly lower: 3-5/10
   - Consider experience as education substitute

10. **SOFT SKILLS (0-10)**
    - Infer soft skills from awards, certifications, leadership roles
    - Analyze project descriptions for teamwork, communication
    - Consider management experience and cross-functional work
    - Look for innovation awards, mentoring, presentations

11. **NICE TO HAVE CERTIFICATIONS (0-10)** [BONUS CATEGORY]
    - Compare candidate's certifications with nice_to_have_certifications
    - Relevant certifications add value
    - Consider recency and credibility of certifications
    - No penalty for missing these

12. **SKILLS WITH EXPERIENCE REQUIREMENTS (0-10)**
    - Match skill_years_experience against skills_with_experience_requirements
    - Check if candidate meets or exceeds specific experience requirements
    - Consider progression and depth of experience
    - Weight based on how critical each skill is to the role

=== OUTPUT FORMAT ===

Provide your evaluation in the following JSON format:

{{
    "job_title_alignment": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "role_description_fit": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "minimum_years_experience": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "key_duties_responsibilities": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "must_have_skills": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "general_skills": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "nice_to_have_skills": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "job_location": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "education": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "soft_skills": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "nice_to_have_certifications": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "skills_with_experience_requirements": {{
        "score": <0-10>,
        "reasoning": "Detailed explanation of score"
    }},
    "overall_assessment": {{
        "recommendation": "ACCEPT / CONSIDER / REJECT",
        "confidence_level": "HIGH / MEDIUM / LOW",
        "key_strengths": ["strength1", "strength2", "strength3"],
        "key_concerns": ["concern1", "concern2", "concern3"],
        "detailed_analysis": "Comprehensive analysis of candidate fit"
    }}
}}

**IMPORTANT:** 
- Be objective and data-driven in your evaluation
- Consider industry context and role requirements
- Provide specific examples from the candidate's profile
- Balance current skills with learning potential
- Consider cultural fit indicators
- Return ONLY valid JSON format
"""
        return prompt

    def calculate_weighted_score(self, scores: Dict[str, float]) -> float:
        """Calculate weighted overall score based on criteria importance"""
        weighted_score = 0.0
        
        for criterion, weight in self.weights.items():
            if criterion in scores:
                weighted_score += scores[criterion] * weight
        
        return round(weighted_score, 2)

    def evaluate_candidate(self, jd_file_path: str, resume_file_path: str) -> MatchingScores:
        """Evaluate candidate against job description and return comprehensive scores"""
        
        # Load data files
        try:
            with open(jd_file_path, 'r') as f:
                jd_data = json.load(f)
            
            with open(resume_file_path, 'r') as f:
                resume_data = json.load(f)
        except Exception as e:
            raise Exception(f"Error loading data files: {str(e)}")

        # Create and send prompt to OpenAI
        try:
            prompt = self.create_matching_prompt(jd_data, resume_data)
            
            response = self.client.responses.create(
                model="gpt-5-mini",
                input=[
                    {
                        "type": "message",
                        "role": "user",
                        "content": prompt
                    }
                ],
                text={
                    "format": {
                        "type": "text"
                    },
                    "verbosity": "medium"
                },
                reasoning={
                    "effort": "high"  # Use high effort for complex evaluation
                },
                tools=[],
                store=True
            )
            
            # Extract response content
            response_content = ""
            if hasattr(response, 'output') and response.output:
                for output_item in response.output:
                    if hasattr(output_item, 'type') and output_item.type == 'message':
                        if hasattr(output_item, 'content') and output_item.content:
                            for content_item in output_item.content:
                                if hasattr(content_item, 'text'):
                                    response_content = content_item.text
                                    break
                            break
            
            if not response_content:
                raise Exception("No response content received from OpenAI")
            
            # Parse JSON response
            evaluation_result = json.loads(response_content)
            
            # Extract scores
            scores = {}
            for criterion in self.weights.keys():
                if criterion in evaluation_result and 'score' in evaluation_result[criterion]:
                    scores[criterion] = evaluation_result[criterion]['score']
                else:
                    scores[criterion] = 0  # Default score if missing
            
            # Calculate weighted overall score
            overall_score = self.calculate_weighted_score(scores)
            
            # Extract overall assessment
            overall_assessment = evaluation_result.get('overall_assessment', {})
            
            # Create MatchingScores object
            matching_scores = MatchingScores(
                job_title_alignment=scores['job_title_alignment'],
                role_description_fit=scores['role_description_fit'],
                minimum_years_experience=scores['minimum_years_experience'],
                key_duties_responsibilities=scores['key_duties_responsibilities'],
                must_have_skills=scores['must_have_skills'],
                general_skills=scores['general_skills'],
                nice_to_have_skills=scores['nice_to_have_skills'],
                job_location=scores['job_location'],
                education=scores['education'],
                soft_skills=scores['soft_skills'],
                nice_to_have_certifications=scores['nice_to_have_certifications'],
                skills_with_experience_requirements=scores['skills_with_experience_requirements'],
                overall_score=overall_score,
                recommendation=overall_assessment.get('recommendation', 'UNKNOWN'),
                detailed_analysis=overall_assessment.get('detailed_analysis', 'No analysis provided')
            )
            
            return matching_scores, evaluation_result
            
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing OpenAI response as JSON: {str(e)}")
        except Exception as e:
            raise Exception(f"Error during evaluation: {str(e)}")

    def print_evaluation_results(self, scores: MatchingScores, detailed_result: Dict[str, Any]):
        """Print comprehensive evaluation results"""
        
        print("=" * 80)
        print("CANDIDATE-JD MATCHING EVALUATION RESULTS")
        print("=" * 80)
        
        print(f"\n🎯 OVERALL SCORE: {scores.overall_score:.2f}/10")
        print(f"📋 RECOMMENDATION: {scores.recommendation}")
        
        print(f"\n📊 DETAILED SCORING:")
        print("-" * 50)
        
        # Print individual scores with reasoning
        criteria_names = {
            'job_title_alignment': '👤 Job Title Alignment',
            'role_description_fit': '📝 Role Description Fit', 
            'minimum_years_experience': '⏰ Minimum Years Experience',
            'key_duties_responsibilities': '🎯 Key Duties & Responsibilities',
            'must_have_skills': '🔴 Must Have Skills (Critical)',
            'general_skills': '🟡 General Skills',
            'nice_to_have_skills': '🟢 Nice to Have Skills',
            'job_location': '📍 Job Location',
            'education': '🎓 Education',
            'soft_skills': '🤝 Soft Skills',
            'nice_to_have_certifications': '🏆 Nice to Have Certifications',
            'skills_with_experience_requirements': '⚡ Skills with Experience Requirements'
        }
        
        for criterion, name in criteria_names.items():
            score = getattr(scores, criterion)
            weight = self.weights[criterion] * 100
            
            # Color coding for scores
            if score >= 8:
                status = "🟢 EXCELLENT"
            elif score >= 6:
                status = "🟡 GOOD"
            elif score >= 4:
                status = "🟠 FAIR"
            else:
                status = "🔴 POOR"
            
            print(f"{name}: {score:.1f}/10 ({weight:.1f}% weight) {status}")
            
            # Print reasoning if available
            if criterion in detailed_result and 'reasoning' in detailed_result[criterion]:
                reasoning = detailed_result[criterion]['reasoning']
                print(f"   💭 {reasoning[:100]}..." if len(reasoning) > 100 else f"   💭 {reasoning}")
            print()
        
        # Print overall assessment
        if 'overall_assessment' in detailed_result:
            assessment = detailed_result['overall_assessment']
            
            if 'key_strengths' in assessment:
                print("✅ KEY STRENGTHS:")
                for strength in assessment['key_strengths']:
                    print(f"   • {strength}")
                print()
            
            if 'key_concerns' in assessment:
                print("⚠️ KEY CONCERNS:")
                for concern in assessment['key_concerns']:
                    print(f"   • {concern}")
                print()
        
        print(f"📋 DETAILED ANALYSIS:")
        print(f"   {scores.detailed_analysis}")
        
        print("=" * 80)

def main():
    """Main function to run the candidate evaluation"""
    
    # Configuration - Get API key from environment variable
    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        raise ValueError("OPENAI_API_KEY environment variable is not set. Please set it before running the script.")
    
    # File paths
    JD_FILE = "extracted_jd_data.json"  # ML Engineer JD (better match)
    RESUME_FILE = "extracted_resume_data.json"  # Ashish's Resume (Data Scientist)
    
    # Check if files exist
    if not os.path.exists(JD_FILE):
        print(f"Error: JD file not found at {JD_FILE}")
        return
    
    if not os.path.exists(RESUME_FILE):
        print(f"Error: Resume file not found at {RESUME_FILE}")
        return
    
    try:
        # Initialize matcher
        matcher = ResumeJDMatcher(API_KEY)
        
        print(f"Evaluating candidate against job description...")
        print(f"JD File: {JD_FILE}")
        print(f"Resume File: {RESUME_FILE}")
        
        # Evaluate candidate
        scores, detailed_result = matcher.evaluate_candidate(JD_FILE, RESUME_FILE)
        
        # Print results
        matcher.print_evaluation_results(scores, detailed_result)
        
        # Save detailed results
        output_file = "candidate_evaluation_results.json"
        with open(output_file, 'w') as f:
            json.dump(detailed_result, f, indent=2)
        
        print(f"\nDetailed evaluation saved to: {output_file}")
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()
