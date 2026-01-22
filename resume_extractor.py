import os
import json
import io
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
import fitz  # PyMuPDF
from openai import OpenAI
from dotenv import load_dotenv
import pytesseract
from PIL import Image

# Load environment variables
load_dotenv()

class ResumeData(BaseModel):
    """Structured model for resume data extraction"""
    name: Optional[str] = Field(None, description="Full name of the candidate")
    contact_number: Optional[str] = Field(None, description="Phone/contact number")
    email: Optional[str] = Field(None, description="Email address")
    linkedin_url: Optional[str] = Field(None, description="LinkedIn profile URL")
    github_url: Optional[str] = Field(None, description="GitHub profile URL")
    personal_profile_url: Optional[str] = Field(None, description="Personal website or portfolio URL")
    current_or_last_organization: Optional[str] = Field(None, description="Current or most recent employer")
    current_working_location: Optional[str] = Field(None, description="Current work location or city")
    working_experience: Optional[str] = Field(None, description="Total years of work experience")
    year_of_bachelor_degree: Optional[str] = Field(None, description="Year of completion of bachelor's degree")
    highest_degree: Optional[str] = Field(None, description="Highest educational qualification")
    skills: Optional[str] = Field(None, description="Technical and non-technical skills")
    programming_languages: Optional[str] = Field(None, description="Programming languages known")
    key_projects: Optional[str] = Field(None, description="Key projects undertaken by the candidate")
    career_gap: Optional[str] = Field(None, description="Any gaps in career/employment history")
    college: Optional[str] = Field(None, description="Educational institution/college name")
    certifications: Optional[str] = Field(None, description="Professional certifications")
    awards: Optional[str] = Field(None, description="Awards and recognitions")
    designation: Optional[str] = Field(None, description="Current or last job title/designation")
    candidate_specialization: Optional[str] = Field(None, description="Area of specialization based on projects and experience")
    skill_years_experience: Optional[str] = Field(None, description="Years of experience for each major skill (e.g., 'Python: 5 years, Machine Learning: 3 years, Django: 2 years')")
    project_domains: Optional[str] = Field(None, description="Domains/industries of projects (comma-separated, e.g., FinTech, HealthTech)")
    company_timeline: Optional[str] = Field(None, description="List of companies with timeline (e.g., 'Company A: Jan 2018 - Feb 2019 (1.1 years), Company B: Mar 2019 - Present (5.8 years)')")
    skills_acquired_during_education: Optional[str] = Field(None, description="Skills acquired during PhD, Masters, or other higher education projects")
    profile_summary: Optional[str] = Field(None, description="2-line executive summary of candidate's expertise, experience, and capabilities")

class ResumeExtractor:
    def __init__(self, api_key: str):
        """Initialize the resume extractor with OpenAI API key"""
        self.client = OpenAI(api_key=api_key)
        
    def extract_links_from_pdf(self, pdf_path: str) -> str:
        """Extract clickable links from PDF"""
        try:
            doc = fitz.open(pdf_path)
            links = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                link_list = page.get_links()
                
                for link in link_list:
                    if 'uri' in link:
                        url = link['uri']
                        if url and url not in links:
                            links.append(url)
            
            doc.close()
            
            if links:
                return "\n\nEXTRACTED CLICKABLE LINKS:\n" + "\n".join(links) + "\n"
            return ""
        except Exception as e:
            print(f"Warning: Could not extract links from PDF: {str(e)}")
            return ""

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text content from PDF file with OCR fallback and link extraction"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            
            # First, try normal text extraction
            for page in doc:
                text += page.get_text() + "\n"
            
            # If very little text extracted, likely image-based PDF - use OCR
            if len(text.strip()) < 50:
                print("PDF appears to be image-based. Using OCR...")
                text = ""
                for page_num in range(len(doc)):
                    page = doc[page_num]
                    # Convert page to image
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
                    img_data = pix.tobytes("png")
                    
                    # Convert to PIL Image and use OCR
                    img = Image.open(io.BytesIO(img_data))
                    page_text = pytesseract.image_to_string(img, lang='eng')
                    text += page_text + "\n"
                    
                    # Clean up
                    pix = None
            
            # Extract clickable links and append them
            links_text = self.extract_links_from_pdf(pdf_path)
            text += links_text
            
            doc.close()
            return text.strip()
        except Exception as e:
            raise Exception(f"Error reading PDF file: {str(e)}")
    
    def create_extraction_prompt(self, resume_text: str) -> str:
        """Create a structured prompt for extracting resume information"""
        prompt = f"""
SYSTEM: You are an expert resume parser that extracts information accurately without hallucination. Always return valid JSON format.

USER: You are an expert resume parser. Your task is to extract specific information from the provided resume text with maximum accuracy and minimal hallucination.

CRITICAL INSTRUCTIONS:
1. ONLY extract information that is explicitly mentioned in the resume
2. If information is not found, return "Not mentioned" for that field
3. Do NOT infer, assume, or hallucinate any information
4. For URLs, extract complete URLs if present
5. For experience, extract the total years mentioned or calculate from job history if dates are clear
6. For skills and programming languages, list them as comma-separated values
7. For projects, provide a brief description of key projects mentioned
8. For skill_years_experience: Calculate years of experience for each major skill by:
   - Identifying which companies/roles the candidate used each skill
   - Calculating duration worked at each company where that skill was used
   - Summing the years for each skill across relevant companies (NOT total career years)
   - Example: If worked 2 years at Company A (Django), 3 years at Company B (NLP, FastAPI), 4 years at Company C (NLP, Python), then:
     * Django: 2 years (only Company A)
     * NLP: 7 years (Company B: 3 + Company C: 4)
     * FastAPI: 3 years (only Company B)
     * Python: 4 years (only Company C, unless mentioned elsewhere)
9. For project_domains: Identify the industry/domain for each project (FinTech, HealthTech, EdTech, E-commerce, AI, Manufacturing, etc.)
10. For company_timeline: Extract the timeline for each company where the candidate worked, including:
    - Company name
    - Start date and end date (or "Present" if current)
    - Calculate duration in years/months
    - Example: "Company A: Jan 2018 - Feb 2019 (1.1 years), Company B: Mar 2019 - Present (5.8 years)"
11. For skills_acquired_during_education: Identify skills acquired during PhD, Masters, research projects, academic work, thesis, or educational projects
12. For LinkedIn/GitHub URLs: Check both the resume text AND the "EXTRACTED CLICKABLE LINKS" section (if present) to find complete URLs
13. For profile_summary: Create a concise 2-line executive summary that captures:
    - What the candidate knows (key technical skills and expertise)
    - What they have accomplished (experience highlights and major projects)
    - Their domain expertise and what value they can bring
    - Keep it professional and impactful, like an elevator pitch

RESUME TEXT:
{resume_text}

Please extract the following information and return it in JSON format:

{{
    "name": "Full name of the candidate",
    "contact_number": "Phone/contact number",
    "email": "Email address", 
    "linkedin_url": "LinkedIn profile URL",
    "github_url": "GitHub profile URL",
    "personal_profile_url": "Personal website or portfolio URL if mentioned",
    "current_or_last_organization": "Current or most recent employer",
    "current_working_location": "Current work location or city",
    "working_experience": "Total years of work experience",
    "year_of_bachelor_degree": "Year of completion of bachelor's degree (B.Tech, B.E., B.Sc., etc.)",
    "highest_degree": "Highest educational qualification",
    "skills": "Technical and non-technical skills (comma-separated)",
    "programming_languages": "Programming languages known (comma-separated)",
    "key_projects": "Brief description of key projects undertaken",
    "career_gap": "Any gaps in career/employment history mentioned",
    "college": "Educational institution/college name",
    "certifications": "Professional certifications (comma-separated)",
    "awards": "Awards and recognitions (comma-separated)",
    "designation": "Current or last job title/designation",
    "candidate_specialization": "Area of specialization based on projects and experience",
    "skill_years_experience": "Years of experience for each major skill calculated by summing years worked at companies where that skill was used (e.g., 'Python: 5 years, Machine Learning: 3 years, Django: 2 years')",
    "project_domains": "Domains/industries of projects (comma-separated, e.g., FinTech, HealthTech, EdTech, E-commerce, AI, etc.)",
    "company_timeline": "Timeline for each company with calculated duration (e.g., 'Company A: Jan 2018 - Feb 2019 (1.1 years), Company B: Mar 2019 - Present (5.8 years)')",
    "skills_acquired_during_education": "Skills acquired during PhD, Masters, research projects, academic work, or educational projects",
    "profile_summary": "Concise 2-line executive summary capturing candidate's expertise, accomplishments, and value proposition"
}}

IMPORTANT: Return ONLY valid JSON. Use "Not mentioned" for any field where information is not explicitly available in the resume.
"""
        return prompt
    
    def extract_resume_data(self, pdf_path: str) -> Dict[str, Any]:
        """Extract structured data from resume PDF"""
        response_content = ""  # Initialize for error handling
        try:
            # Extract text from PDF
            resume_text = self.extract_text_from_pdf(pdf_path)
            
            # Debug: Print extracted text length (remove for production)
            print(f"Extracted text length: {len(resume_text)} characters")
            
            if len(resume_text.strip()) < 50:
                raise Exception(f"PDF text extraction failed or returned very little text ({len(resume_text)} chars). The PDF might be image-based, corrupted, or password-protected.")
            
            # Create extraction prompt
            prompt = self.create_extraction_prompt(resume_text)
            
            # Call OpenAI API using the new gpt-5-mini structure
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
                    "effort": "medium"
                },
                tools=[],
                store=True
            )
            
            # Extract content from gpt-5-mini response structure
            response_content = ""
            if hasattr(response, 'output') and response.output:
                # Find the message output in the response
                for output_item in response.output:
                    if hasattr(output_item, 'type') and output_item.type == 'message':
                        if hasattr(output_item, 'content') and output_item.content:
                            for content_item in output_item.content:
                                if hasattr(content_item, 'text'):
                                    response_content = content_item.text
                                    break
                            break
                if not response_content:
                    response_content = str(response.output)
            else:
                response_content = str(response)
            
            # Debug: Print response length
            print(f"Extracted response length: {len(response_content)} characters")
            
            if not response_content or response_content.strip() == "":
                raise Exception("OpenAI returned an empty response. Check your model name and API key.")
            
            # Parse the JSON response
            extracted_data = json.loads(response_content)
            
            # Validate using Pydantic model
            resume_data = ResumeData(**extracted_data)
            
            return resume_data.model_dump()
            
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing JSON response from OpenAI. Response was: '{response_content}'. Error: {str(e)}")
        except Exception as e:
            raise Exception(f"Error extracting resume data: {str(e)}")
    
    def print_extracted_data(self, data: Dict[str, Any]):
        """Print extracted data in a formatted way"""
        print("=" * 60)
        print("RESUME EXTRACTION RESULTS")
        print("=" * 60)
        
        # Display profile summary prominently at the top
        if 'profile_summary' in data and data['profile_summary'] != 'Not mentioned':
            print(f"\n📝 PROFILE SUMMARY:")
            print(f"   {data['profile_summary']}")
            print("-" * 60)
        
        for key, value in data.items():
            # Skip profile_summary as we already displayed it
            if key == 'profile_summary':
                continue
            formatted_key = key.replace('_', ' ').title()
            print(f"{formatted_key}: {value}")
        
        print("=" * 60)

def main():
    """Main function to run the resume extraction"""
    import sys
    
    # Configuration - Get API key from environment variable
    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        raise ValueError("OPENAI_API_KEY environment variable is not set. Please set it before running the script.")
    
    # Get resume path from command line argument or use default
    if len(sys.argv) > 1:
        RESUME_PATH = sys.argv[1]
    else:
        RESUME_PATH = "/Users/himanshijindal/Downloads/Ashish_resume_AMAT.pdf"
    
    # Check if file exists
    if not os.path.exists(RESUME_PATH):
        print(f"Error: Resume file not found at {RESUME_PATH}")
        print("Please ensure the PDF file exists at the specified location.")
        print("You can update the RESUME_PATH variable in the script to point to your PDF file.")
        return
    
    try:
        # Initialize extractor
        extractor = ResumeExtractor(API_KEY)
        
        # Extract data
        print(f"Processing resume: {RESUME_PATH}")
        extracted_data = extractor.extract_resume_data(RESUME_PATH)
        
        # Display results
        extractor.print_extracted_data(extracted_data)
        
        # Save to JSON file for future reference
        with open("extracted_resume_data.json", "w") as f:
            json.dump(extracted_data, f, indent=2)
        
        print(f"\nData saved to: extracted_resume_data.json")
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main() 