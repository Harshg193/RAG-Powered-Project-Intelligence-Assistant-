import re
from pptx import Presentation
import json
import os

def extract_project_data(ppt_path):
    prs = Presentation(ppt_path)
    projects = {}
    
    current_project_id = None
    
    for i, slide in enumerate(prs.slides):
        slide_text = []
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text = shape.text.strip()
                if text:
                    # Clean up special characters like replacement characters
                    text = text.replace('\ufffd', "-")
                    slide_text.append(text)
        
        full_text = "\n".join(slide_text)
        
        # Try to find a project ID like P001, P002
        match = re.search(r'(P\d{3})', full_text)
        
        if match:
            current_project_id = match.group(1)
        
        if current_project_id:
            if current_project_id not in projects:
                projects[current_project_id] = {
                    "project_id": current_project_id,
                    "slides": [],
                    "raw_text": ""
                }
            projects[current_project_id]["slides"].append(i + 1)
            projects[current_project_id]["raw_text"] += f"\n--- Slide {i+1} ---\n" + full_text

    # Basic structured extraction based on keywords
    structured_projects = []
    
    for pid, data in projects.items():
        text = data["raw_text"]
        
        # Extract fields using regex or simple string splitting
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
            
        # Extract Name (usually first line after P00X)
        name_match = re.search(f'{pid}\\s*-\\s*(.*?)\\n', text)
        if not name_match:
            name_match = re.search(f'{pid}\\n(.*?)\\n', text)
        project_name = name_match.group(1).strip() if name_match else ""

        problem = extract_between(["PROBLEM STATEMENT", "PROBLEM CONTEXT"], ["SOLUTION APPROACH", "PROJECT DETAILS", "EXPECTED OUTCOMES", "---"])
        solution = extract_between(["SOLUTION APPROACH"], ["PROJECT DETAILS", "EXPECTED OUTCOMES", "TECHNOLOGY STACK", "---"])
        outcomes = extract_between(["EXPECTED OUTCOMES", "KEY METRICS & BUSINESS IMPACT"], ["---", "PROJECT DETAILS"])
        
        # Tech stack
        tech_stack = extract_between(["TECHNOLOGY STACK", "FULL TECHNOLOGY BREAKDOWN"], ["EXPECTED OUTCOMES", "KEY METRICS & BUSINESS IMPACT", "---"])
        tech_list = [t.strip() for t in tech_stack.replace("\n", " ").split("-") if t.strip()]
        
        # Attributes
        team_size_match = re.search(r'(\d+)\s*(people|Team Size)', text, re.IGNORECASE)
        team_size = int(team_size_match.group(1)) if team_size_match else 0
        
        duration_match = re.search(r'(\d+)\s*(months|Duration)', text, re.IGNORECASE)
        duration = int(duration_match.group(1)) if duration_match else 0
        
        domain_match = re.search(r'Domain\s*([A-Za-z/ ]+)', text, re.IGNORECASE)
        domain = domain_match.group(1).strip() if domain_match else ""

        structured_projects.append({
            "id": pid,
            "name": project_name,
            "problem": problem,
            "solution": solution,
            "outcomes": outcomes,
            "technologies": tech_list,
            "domain": domain,
            "team_size": team_size,
            "duration": duration,
            "slides": data["slides"],
            "raw_text": text
        })
        
    return structured_projects

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        ppt_path = sys.argv[1]
        projects = extract_project_data(ppt_path)
        with open("parsed_projects.json", "w") as f:
            json.dump(projects, f, indent=2)
        print(f"Extracted {len(projects)} projects.")
    else:
        print("Usage: python ppt_parser.py <path_to_ppt>")
