"""
Test script to demonstrate JD parser capabilities with different file formats
"""

import os
from jd_parser import JDParser

def test_jd_parser():
    """Test the JD parser with different file formats"""
    
    import os
    API_KEY = os.getenv("OPENAI_API_KEY")
    if not API_KEY:
        raise ValueError("OPENAI_API_KEY environment variable is not set. Please set it before running the script.")
    
    # Initialize parser
    parser = JDParser(API_KEY)
    
    # Test files (update paths as needed)
    test_files = [
        "/Users/himanshijindal/Downloads/SeniorMLJD.pdf",
        "sample_jd.txt"  # Test the sample TXT file we created
    ]
    
    for file_path in test_files:
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            continue
            
        print(f"\n{'='*80}")
        print(f"TESTING: {os.path.basename(file_path)}")
        print(f"{'='*80}")
        
        try:
            # Extract JD data
            jd_data = parser.extract_jd_data(file_path)
            
            # Print results
            parser.print_extracted_jd_data(jd_data)
            
            # Save with unique filename
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            output_file = f"extracted_jd_{base_name}.json"
            
            import json
            with open(output_file, "w") as f:
                json.dump(jd_data, f, indent=2)
            
            print(f"\nData saved to: {output_file}")
            
        except Exception as e:
            print(f"Error processing {file_path}: {str(e)}")

def create_sample_jd_txt():
    """Create a sample JD in TXT format for testing"""
    sample_jd = """
Software Engineer - Backend Development

We are looking for a passionate Backend Software Engineer to join our growing team.

Responsibilities:
- Design and develop scalable backend systems
- Work with databases and APIs
- Collaborate with frontend teams
- Write clean, maintainable code

Requirements:
- 3+ years of experience in backend development
- Strong proficiency in Python or Java
- Experience with SQL databases
- Knowledge of REST APIs
- Familiarity with cloud platforms (AWS, Azure)

Nice to have:
- Experience with microservices
- Knowledge of Docker and Kubernetes
- Previous startup experience

Location: San Francisco, CA (Remote friendly)
Working Hours: 9 AM - 6 PM PST
Notice Period: 30 days maximum
Education: Bachelor's degree in Computer Science or equivalent

Benefits:
- Competitive salary
- Health insurance
- 401k matching
"""
    
    with open("sample_jd.txt", "w") as f:
        f.write(sample_jd)
    
    print("Created sample_jd.txt for testing")

if __name__ == "__main__":
    # Create sample file
    create_sample_jd_txt()
    
    # Test parser
    test_jd_parser()
