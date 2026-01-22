# Job Description Parser

A comprehensive Python script that parses job descriptions from multiple file formats (PDF, DOCX, TXT) and extracts structured information according to a standardized HR template.

## Features

- **Multi-format Support**: PDF, DOCX, TXT files
- **OCR Capabilities**: Handles image-based PDFs
- **Clickable Link Extraction**: Extracts URLs from PDF hyperlinks
- **Structured Output**: Standardized JD template with 13 key fields
- **AI-Powered Parsing**: Uses OpenAI GPT-5-mini for intelligent extraction

## Installation

```bash
pip install openai python-docx pydantic python-dotenv pytesseract Pillow PyMuPDF
```

## Usage

### Basic Usage

```python
from jd_parser import JDParser

# Initialize parser
parser = JDParser(api_key="your-openai-api-key")

# Parse JD file
jd_data = parser.extract_jd_data("/path/to/job_description.pdf")

# Print results
parser.print_extracted_jd_data(jd_data)
```

### Command Line Usage

```bash
python jd_parser.py
```

Update the `JD_PATH` variable in the script to point to your job description file.

## Supported File Formats

- **PDF**: Text-based and image-based (with OCR)
- **DOCX**: Microsoft Word documents
- **TXT**: Plain text files

## JD Template Fields

The parser extracts the following standardized fields:

| Field | Description | Resume Screening Use |
|-------|-------------|---------------------|
| `job_title` | Job title/position name | Role matching |
| `role_description` | Brief role description (1-2 lines max) | Context understanding |
| `minimum_years_experience` | Minimum years of industry experience | Experience filtering |
| `key_duties_responsibilities` | Key duties and responsibilities | Skill context |
| `must_have_skills` | **Core technical skills** (programming languages, frameworks, databases) | **MANDATORY - All required** |
| `general_skills` | Supporting technical skills, methodologies, tools | **60%+ match required** |
| `nice_to_have` | Soft skills, company values, personal attributes | **Bonus scoring** |
| `skills_with_experience_requirements` | Skills with specific years (e.g., "Python: 3+ years") | **Experience validation** |
| `job_location` | Job location/work location | Location compatibility |
| `work_timings` | Work timings/schedule | Schedule compatibility |
| `maximum_notice_period` | Maximum acceptable notice period | Availability filtering |
| `education` | Minimum required education | Education filtering |
| `soft_skills` | Required soft skills | Culture fit assessment |
| `nice_to_have_certifications` | Preferred certifications | Additional qualifications |

## Example Output

```json
{
  "job_title": "Senior ML Engineer",
  "role_description": "Senior Machine Learning Engineer in R&D to design, develop, and deploy AI/ML models...",
  "minimum_years_experience": "2 years",
  "must_have_skills": "Python, TensorFlow, PyTorch, scikit-learn, SQL",
  "general_skills": "Pandas, NumPy, statistical analysis, data modeling techniques, production deployment experience",
  "nice_to_have": "Excellent interpersonal skills, willingness to learn, adaptability, company core values",
  "skills_with_experience_requirements": "Python: 2+ years (production environments); AI/ML: 5+ years",
  "job_location": "India - Remote",
  "work_timings": "2:30 PM to 11:30 PM IST",
  "maximum_notice_period": "45 days",
  "education": "Bachelor's degree in Technology or related field"
}
```

## Intelligent Skill Categorization

The parser uses advanced AI logic to categorize skills into three tiers:

### 🔴 Must Have Skills (Mandatory)
- **Core technical skills absolutely required**
- Programming languages (Python, Java, JavaScript)
- Primary frameworks (TensorFlow, Django, React)
- Databases (SQL, PostgreSQL, MongoDB)
- Domain-specific tools
- **Screening Logic**: Candidate MUST have ALL these skills

### 🟡 General Skills (60%+ Required)
- **Supporting technical skills and methodologies**
- Cloud platforms (AWS, Azure, GCP)
- Version control (Git, GitHub)
- Testing frameworks
- Data analysis tools
- Project management methodologies
- **Screening Logic**: Candidate should have 60%+ of these skills

### 🟢 Nice to Have (Bonus Scoring)
- **Soft skills and personal attributes**
- Communication and interpersonal skills
- Willingness to learn and adaptability
- Company culture fit indicators
- Leadership and teamwork
- **Screening Logic**: Bonus points for additional considerations

### ⏱️ Skills with Experience Requirements
- **Skills requiring specific years of experience**
- Format: "Python: 3+ years", "AWS: 2+ years"
- **Screening Logic**: Minimum years validation per skill

## Key Benefits

1. **Intelligent Categorization**: AI-powered skill classification for precise screening
2. **Standardization**: Converts any JD format into a consistent structure
3. **Experience Validation**: Captures skill-specific experience requirements
4. **Automation**: Eliminates manual JD parsing and data entry
5. **Accuracy**: AI-powered extraction with validation
6. **Integration Ready**: Structured output perfect for resume screening systems
7. **Scalable**: Handles multiple file formats and large volumes

## Integration with Resume Screener

This JD parser is designed to work seamlessly with the resume screening system by:

- Providing standardized job requirements for candidate matching
- Enabling skill-based filtering using `must_have_skills` and `general_skills`
- Supporting experience-based screening via `minimum_years_experience`
- Facilitating location and notice period filtering

## Error Handling

The parser includes comprehensive error handling for:
- File format validation
- OCR fallback for image-based PDFs
- API response validation
- JSON parsing errors
- File access issues

## Future Enhancements

- Support for additional file formats (RTF, HTML)
- Bulk processing capabilities
- Custom field extraction
- Integration with ATS systems
- Advanced skill categorization
