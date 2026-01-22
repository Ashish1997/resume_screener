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

class JobDescriptionData(BaseModel):
    """Structured model for job description data extraction"""
    job_title: Optional[str] = Field(None, description="Job title/position name")
    role_description: Optional[str] = Field(None, description="Brief role description (1-2 lines max)")
    minimum_years_experience: Optional[str] = Field(None, description="Minimum years of industry experience required")
    key_duties_responsibilities: Optional[str] = Field(None, description="Key duties and responsibilities")
    must_have_skills: Optional[str] = Field(None, description="Mandatory skills - candidate must have ALL of these")
    general_skills: Optional[str] = Field(None, description="General skills - candidate should have at least 60% of these")
    nice_to_have: Optional[str] = Field(None, description="Nice to have skills - extra consideration")
    job_location: Optional[str] = Field(None, description="Job location/work location")
    work_timings: Optional[str] = Field(None, description="Work timings/schedule")
    maximum_notice_period: Optional[str] = Field(None, description="Maximum acceptable notice period")
    education: Optional[str] = Field(None, description="Minimum required education")
    soft_skills: Optional[str] = Field(None, description="Required soft skills")
    nice_to_have_certifications: Optional[str] = Field(None, description="Preferred certifications")
    skills_with_experience_requirements: Optional[str] = Field(None, description="Skills with specific minimum years of experience (e.g., 'Python: 3+ years, AWS: 2+ years')")

class JDParser:
    def __init__(self, api_key: str):
        """Initialize the JD parser with OpenAI API key"""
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
        """Extract text content from PDF file with OCR fallback"""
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

    def extract_text_from_docx(self, docx_path: str) -> str:
        """Extract text content from DOCX file"""
        try:
            from docx import Document
            doc = Document(docx_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            return text.strip()
        except ImportError:
            raise Exception("python-docx library not installed. Please install with: pip install python-docx")
        except Exception as e:
            raise Exception(f"Error reading DOCX file: {str(e)}")

    def extract_text_from_txt(self, txt_path: str) -> str:
        """Extract text content from TXT file"""
        try:
            with open(txt_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(txt_path, 'r', encoding='latin-1') as file:
                    return file.read().strip()
            except Exception as e:
                raise Exception(f"Error reading TXT file with multiple encodings: {str(e)}")
        except Exception as e:
            raise Exception(f"Error reading TXT file: {str(e)}")

    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from file based on extension"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_extension == '.docx':
            return self.extract_text_from_docx(file_path)
        elif file_extension == '.txt':
            return self.extract_text_from_txt(file_path)
        else:
            raise Exception(f"Unsupported file format: {file_extension}. Supported formats: .pdf, .docx, .txt")

    def create_jd_extraction_prompt(self, jd_text: str) -> str:
        """Create a structured prompt for extracting job description information"""
        prompt = f"""
SYSTEM: You are an expert HR job description parser that extracts information accurately without hallucination. Always return valid JSON format.

USER: You are an expert HR analyst. Your task is to extract specific information from the provided job description text and structure it according to the given template with maximum accuracy and minimal hallucination.

CRITICAL INSTRUCTIONS:
1. ONLY extract information that is explicitly mentioned in the job description
2. If information is not found, return "Not mentioned" for that field
3. Do NOT infer, assume, or hallucinate any information
4. For skills, use intelligent categorization based on role criticality:
   - MUST HAVE: Core technical skills absolutely required (programming languages like Python/Java, primary frameworks like TensorFlow/Django, databases like SQL/PostgreSQL, domain-specific tools)
   - GENERAL: Supporting technical skills, methodologies, secondary tools, industry knowledge (cloud platforms, version control, testing frameworks, data analysis, project management)
   - NICE TO HAVE: Soft skills, company values, personal attributes (communication, willingness to learn, adaptability, teamwork, problem-solving, company culture fit, leadership)
5. For skills_with_experience_requirements: Extract any skills mentioned with specific years (e.g., "3+ years Python", "minimum 2 years AWS")
6. For experience, extract the minimum years mentioned
7. For role description, keep it concise (1-2 lines maximum)
8. Extract location, timings, notice period if mentioned
9. Identify educational requirements clearly
10. Separate technical skills from soft skills properly
11. Look for certification requirements or preferences

JOB DESCRIPTION TEXT:
{jd_text}

Please extract the following information and return it in JSON format:

{{
    "job_title": "Job title/position name",
    "role_description": "Brief role description (1-2 lines maximum)",
    "minimum_years_experience": "Minimum years of industry experience required",
    "key_duties_responsibilities": "Key duties and responsibilities of the role",
    "must_have_skills": "Core technical skills absolutely required - programming languages, primary frameworks, databases (comma-separated)",
    "general_skills": "Supporting technical skills, methodologies, secondary tools, industry knowledge (comma-separated)", 
    "nice_to_have": "Soft skills, company values, willingness to learn, adaptability, bonus technical skills (comma-separated)",
    "job_location": "Job location/work location",
    "work_timings": "Work timings/schedule/working hours",
    "maximum_notice_period": "Maximum acceptable notice period",
    "education": "Minimum required education/degree",
    "soft_skills": "Required soft skills (comma-separated)",
    "nice_to_have_certifications": "Preferred/nice to have certifications (comma-separated)",
    "skills_with_experience_requirements": "Skills with specific minimum years of experience (e.g., 'Python: 3+ years, AWS: 2+ years')"
}}

IMPORTANT: Return ONLY valid JSON. Use "Not mentioned" for any field where information is not explicitly available in the job description.
"""
        return prompt

    def extract_jd_data(self, file_path: str) -> Dict[str, Any]:
        """Extract structured data from job description file"""
        response_content = ""  # Initialize for error handling
        try:
            # Extract text from file
            jd_text = self.extract_text_from_file(file_path)
            
            # Debug: Print extracted text length
            print(f"Extracted text length: {len(jd_text)} characters")
            
            if len(jd_text.strip()) < 20:
                raise Exception(f"JD text extraction failed or returned very little text ({len(jd_text)} chars). The file might be corrupted or empty.")
            
            # Create extraction prompt
            prompt = self.create_jd_extraction_prompt(jd_text)
            
            # Call OpenAI API using gpt-5-mini structure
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
            jd_data = JobDescriptionData(**extracted_data)
            
            return jd_data.model_dump()
            
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing JSON response from OpenAI. Response was: '{response_content}'. Error: {str(e)}")
        except Exception as e:
            raise Exception(f"Error extracting JD data: {str(e)}")

    def print_extracted_jd_data(self, data: Dict[str, Any]):
        """Print extracted JD data in a formatted way"""
        print("=" * 80)
        print("JOB DESCRIPTION EXTRACTION RESULTS")
        print("=" * 80)
        
        field_mappings = {
            'job_title': 'Job Title',
            'role_description': 'Role Description',
            'minimum_years_experience': 'Minimum Years of Experience',
            'key_duties_responsibilities': 'Key Duties/Responsibilities',
            'must_have_skills': 'Must Have Skills',
            'general_skills': 'General Skills',
            'nice_to_have': 'Nice to Have',
            'job_location': 'Job Location',
            'work_timings': 'Work Timings',
            'maximum_notice_period': 'Maximum Notice Period',
            'education': 'Education',
            'soft_skills': 'Soft Skills',
            'nice_to_have_certifications': 'Nice to Have Certifications',
            'skills_with_experience_requirements': 'Skills with Experience Requirements'
        }
        
        for key, value in data.items():
            formatted_key = field_mappings.get(key, key.replace('_', ' ').title())
            print(f"{formatted_key}: {value}")
        
        print("=" * 80)

def main():
    """Main function to run the JD extraction"""
    # Configuration - Get API key from environment variable
    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        raise ValueError("OPENAI_API_KEY environment variable is not set. Please set it before running the script.")
    JD_PATH = "/Users/himanshijindal/Downloads/SeniorMLJD.pdf"
    
    # Check if file exists
    if not os.path.exists(JD_PATH):
        print(f"Error: JD file not found at {JD_PATH}")
        print("Please ensure the file exists at the specified location.")
        print("You can update the JD_PATH variable in the script to point to your JD file.")
        return
    
    try:
        # Initialize parser
        parser = JDParser(API_KEY)
        
        # Extract data
        print(f"Processing job description: {JD_PATH}")
        extracted_data = parser.extract_jd_data(JD_PATH)
        
        # Display results
        parser.print_extracted_jd_data(extracted_data)
        
        # Save to JSON file for future reference
        output_filename = "extracted_jd_data.json"
        with open(output_filename, "w") as f:
            json.dump(extracted_data, f, indent=2)
        
        print(f"\nData saved to: {output_filename}")
        
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()
