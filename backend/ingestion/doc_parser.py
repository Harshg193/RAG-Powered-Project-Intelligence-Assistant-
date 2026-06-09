import re
import docx
import json
import os

def extract_project_data(doc_path):
    doc = docx.Document(doc_path)
    
    full_text = ""
    for p in doc.paragraphs:
        if p.text.strip():
            full_text += p.text.strip() + "\n"

    # Split the document by projects. Projects start with P00X:
    project_blocks = re.split(r'\n(P\d{3}:.*?)\n', full_text)
    
    structured_projects = []
    
    # project_blocks[0] will be the intro. The rest will be alternating title and content.
    for i in range(1, len(project_blocks), 2):
        title_line = project_blocks[i]
        content = project_blocks[i+1] if i+1 < len(project_blocks) else ""
        
        # P001: Customer Churn Prediction Engine
        match = re.match(r'(P\d{3}):\s*(.*)', title_line)
        if not match:
            continue
            
        pid = match.group(1)
        project_name = match.group(2).strip()
        
        text = title_line + "\n" + content
        
        def extract_between(start_kws, end_kws, default=""):
            for start_kw in start_kws:
                if start_kw in text:
                    start_idx = text.find(start_kw) + len(start_kw)
                    end_idx = len(text)
                    for end_kw in end_kws:
                        idx = text.find(end_kw, start_idx)
                        if idx != -1 and idx < end_idx:
                            end_idx = idx
                    return text[start_idx:end_idx].strip()
            return default

        problem = extract_between(["Problem Statement:", "Problem Statement & Context"], ["Solution Approach:", "Solution Architecture & Approach"])
        solution = extract_between(["Solution Approach:", "Solution Architecture & Approach"], ["Technology Stack:", "Technology Stack Breakdown", "| Category |"])
        tech_stack = extract_between(["Technology Stack:", "Technology Stack Breakdown", "| Category |"], ["Expected Outcomes:", "Expected Outcomes & Key Metrics", "Business Impact & Outcomes:"])
        outcomes = extract_between(["Expected Outcomes:", "Expected Outcomes & Key Metrics", "Business Impact & Outcomes:"], ["P00", "P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09", "\n\n", "Team Size", "3. Repository Index"])
        
        # Clean up any trailing text that might have been caught from the document footer
        if "3. Repository Index" in outcomes:
            outcomes = outcomes.split("3. Repository Index")[0].strip()

        tech_list = [t.strip() for t in re.split(r'[,|]', tech_stack.replace("Languages:", "").replace("Models:", "").replace("Infrastructure:", "").replace("Data Streaming:", "").replace("Database:", "").replace("Frameworks:", "").replace("Frontend:", "").replace("Integration:", "").replace("------", "").replace("Core Model", "").replace("Technology Component", "").replace("Language/Framework", "").replace("Interface/Integration", "").replace("Language/Data Pipeline", "").replace("Visualization", "")) if t.strip() and len(t.strip()) > 1]
        
        team_size_match = re.search(r'Team Size,(\d+)\s*people', text, re.IGNORECASE)
        if not team_size_match:
            team_size_match = re.search(r'(\d+)\s*people', text, re.IGNORECASE)
        team_size = int(team_size_match.group(1)) if team_size_match else 0
        
        duration_match = re.search(r'Duration,(\d+)\s*(months|weeks|month|week)', text, re.IGNORECASE)
        if not duration_match:
            duration_match = re.search(r'(\d+)\s*(months|weeks|month|week)', text, re.IGNORECASE)
            
        if duration_match:
            val = int(duration_match.group(1))
            unit = duration_match.group(2).lower()
            duration = val if 'month' in unit else max(1, round(val / 4.0))
        else:
            duration = 0
        
        domain_match = re.search(r'Domain,([A-Za-z0-9/ &\-]+)', text, re.IGNORECASE)
        if not domain_match:
            domain_match = re.search(r'Domain:\s*([A-Za-z0-9/ &\-]+)', text, re.IGNORECASE)
        domain = domain_match.group(1).strip() if domain_match else ""
        
        project_type_match = re.search(r'Project Type,([A-Za-z0-9/ &\-]+)', text, re.IGNORECASE)
        if not project_type_match:
            project_type_match = re.search(r'Project Type:\s*([A-Za-z0-9/ &\-]+)', text, re.IGNORECASE)
        project_type = project_type_match.group(1).strip() if project_type_match else "Other"

        structured_projects.append({
            "id": pid,
            "name": project_name,
            "problem": problem,
            "solution": solution,
            "outcomes": outcomes,
            "technologies": tech_list,
            "domain": domain,
            "project_type": project_type,
            "team_size": team_size,
            "duration": duration,
            "slides": [1], # Docx doesn't have slides, default to 1
            "raw_text": text
        })
        
    return structured_projects

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        doc_path = sys.argv[1]
        projects = extract_project_data(doc_path)
        with open("parsed_docx_projects.json", "w") as f:
            json.dump(projects, f, indent=2)
        print(f"Extracted {len(projects)} projects.")
    else:
        print("Usage: python doc_parser.py <path_to_docx>")
