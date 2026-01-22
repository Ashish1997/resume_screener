# Resume Extractor

A Python script that extracts structured information from PDF resumes using OpenAI's GPT-4 API.

## Features

- Extracts 20+ fields from resume PDFs including:
  - Personal information (name, contact, LinkedIn, GitHub)
  - Work experience and current organization
  - Education details and graduation year
  - Skills and programming languages
  - Projects and specializations
  - Certifications and awards
  - Career gaps analysis

## Requirements

- Python 3.8+
- OpenAI API key
- PDF resume file

## Installation

1. Install required packages:
```bash
pip install openai pydantic python-dotenv PyMuPDF
```

2. Update the API key and resume path in `resume_extractor.py`:
```python
API_KEY = "your-openai-api-key-here"
RESUME_PATH = "/path/to/your/resume.pdf"
```

## Usage

1. Place your PDF resume file in an accessible location
2. Update the `RESUME_PATH` variable in the script
3. Run the script:

```bash
python resume_extractor.py
```

The script will:
- Extract text from the PDF
- Send it to OpenAI for structured parsing
- Display the extracted information in the terminal
- Save the results to `extracted_resume_data.json`

## Key Features

### Anti-Hallucination Prompt Engineering
- Uses specific instructions to minimize AI hallucination
- Returns "Not mentioned" for unavailable information
- Low temperature setting (0.1) for consistent results
- Structured JSON output validation using Pydantic

### Robust PDF Processing
- Uses PyMuPDF (fitz) for reliable PDF text extraction
- Handles multi-page documents
- Error handling for corrupted or password-protected PDFs

### Structured Output
The script extracts the following fields:
- `name`: Full name of the candidate
- `contact_number`: Phone/contact number
- `email`: Email address
- `linkedin_url`: LinkedIn profile URL
- `github_url`: GitHub profile URL
- `personal_profile_url`: Personal website or portfolio URL
- `current_or_last_organization`: Current or most recent employer
- `current_working_location`: Current work location or city
- `working_experience`: Total years of work experience
- `year_of_bachelor_degree`: Year of completion of bachelor's degree
- `highest_degree`: Highest educational qualification
- `skills`: Technical and non-technical skills
- `programming_languages`: Programming languages known
- `key_projects`: Brief description of key projects undertaken
- `career_gap`: Any gaps in career/employment history
- `college`: Educational institution/college name
- `certifications`: Professional certifications
- `awards`: Awards and recognitions
- `designation`: Current or last job title/designation
- `candidate_specialization`: Area of specialization based on projects and experience
- `skill_years_experience`: Years of experience for each major skill
- `project_domains`: Domains/industries of projects
- `company_timeline`: Timeline for each company with calculated duration
- `skills_acquired_during_education`: Skills acquired during higher education
- **`profile_summary`**: **2-line executive summary of candidate's expertise and impact**

## Example Output

```json
{
  "name": "Ashish Jindal",
  "profile_summary": "Senior data scientist specialized in computer vision, MLOps, and generative AI/LLMs with strong expertise in building production ML systems and video perception for ADAS. Delivered high-impact projects across Semiconductor, Automotive, FinTech and InsurTech — including an RT-DETR vision system improving mAP to 0.95, automated data pipelines reducing update cycles from 4 months to 15 days, and KYC/transaction systems that cut costs and processing time substantially.",
  "email": "ashishjindal1997@gmail.com",
  "contact_number": "+91 8107259905",
  "linkedin_url": "https://www.linkedin.com/in/ashish-jindal-cv/",
  "current_or_last_organization": "Applied Materials",
  "working_experience": "6+ years",
  "programming_languages": "Python",
  "skills": "MLOps, Generative AI, Computer Vision, Kubernetes, PostgreSQL, Python, FastAPI, LangChain",
  "highest_degree": "B.Tech in Computer Science",
  "year_of_bachelor_degree": "2018",
  "college": "BK Birla Institute of Engineering and Technology Pilani",
  "designation": "Lead Data Scientist",
  "candidate_specialization": "Computer Vision, Video Perception for Autonomous Vehicles, MLOps, Generative AI/LLMs"
}
```

## Notes

- Ensure your OpenAI API key has sufficient credits
- The script uses GPT-4 which provides better accuracy but costs more than GPT-3.5
- PDF files should be text-based (not scanned images) for best results
- Large PDFs may take longer to process due to API rate limits

## Future Enhancements

This script is designed to be part of a larger resume screening system that will:
- Accept multiple resume formats (PDF, DOCX)
- Implement FastAPI for web service functionality
- Add job description matching and scoring
- Provide candidate acceptance/rejection recommendations 