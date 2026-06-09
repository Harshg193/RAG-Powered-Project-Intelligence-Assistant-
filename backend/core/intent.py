import re

def parse_intent(query: str):
    """
    Parses a natural language query into ChromaDB metadata filters.
    Returns the cleaned semantic query and a metadata filter dict.
    """
    filters = {}
    query_lower = query.lower()
    
    # Extract Team Size constraint (e.g. "under 5 people", "team size less then 3", "more than 3 members")
    team_size_match_lt = re.search(r'(?:under|less than|less then|<)\s*(\d+)', query_lower)
    team_size_match_gt = re.search(r'(?:over|more than|more then|greater than|>)\s*(\d+)', query_lower)
    team_size_match_eq = re.search(r'(?:team size|team of|with|exact|exactly|of|have|has|only|just|are)\s*(\d+)\s*(?:people|members)?', query_lower)
    
    if team_size_match_lt:
        filters["team_size"] = {"$lt": int(team_size_match_lt.group(1))}
    elif team_size_match_gt:
        filters["team_size"] = {"$gt": int(team_size_match_gt.group(1))}
    elif team_size_match_eq and "less than" not in query_lower and "less then" not in query_lower and "more than" not in query_lower and "more then" not in query_lower:
        filters["team_size"] = {"$eq": int(team_size_match_eq.group(1))}
        
    # Extract Duration constraint (e.g. "under 3 months", "less than 6 months", "more than 2 months")
    duration_match_lt = re.search(r'(?:under|less than|less then|<)\s*(\d+)\s*(?:months|duration)?', query_lower)
    duration_match_gt = re.search(r'(?:over|more than|more then|greater than|>)\s*(\d+)\s*(?:months|duration)?', query_lower)
    duration_match_eq = re.search(r'(?:duration of|lasting|exactly)\s*(\d+)\s*months', query_lower)
    
    if duration_match_lt:
        filters["duration"] = {"$lt": int(duration_match_lt.group(1))}
    elif duration_match_gt:
        filters["duration"] = {"$gt": int(duration_match_gt.group(1))}
    elif duration_match_eq and "less than" not in query_lower and "less then" not in query_lower and "more than" not in query_lower and "more then" not in query_lower:
        filters["duration"] = {"$eq": int(duration_match_eq.group(1))}
        
    # Extract Domain/Sector constraints
    domains = ["healthcare", "pharma", "fintech", "telecom", "legal", "manufacturing", "supply chain"]
    found_domains = []
    for d in domains:
        if d in query_lower:
            found_domains.append(d)
            
    if found_domains:
        # ChromaDB allows $in for multiple options, or $eq for single
        if len(found_domains) == 1:
            d = found_domains[0]
            if d in ["healthcare", "pharma"]:
                filters["domain"] = {"$in": ["Healthcare", "Pharma", "Healthcare / Pharma", "FinTech / Healthcare", "Healthcare / Data Platform", "Healthcare / Insurance", "Pharma / Healthcare", "Pharma / Life Sciences"]}
            elif d in ["legal", "fintech"]:
                filters["domain"] = {"$in": ["Legal / FinTech", "Legal", "FinTech", "FinTech / Banking", "FinTech / Capital Markets", "FinTech / RegTech", "FinTech / Wealth Management", "FinTech / Data Platform", "FinTech / Development Finance", "Banking / FinTech", "Legal / Government", "Legal / Compliance"]}
            elif d == "supply chain":
                filters["domain"] = {"$in": ["Logistics / Supply Chain", "Manufacturing / Supply Chain", "Food & Beverage / Supply Chain"]}
            elif d == "manufacturing":
                filters["domain"] = {"$in": ["Manufacturing", "Manufacturing / Supply Chain", "Manufacturing / Procurement", "Manufacturing / Energy", "Manufacturing / MRO", "Manufacturing / Risk"]}
            elif d == "telecom":
                filters["domain"] = {"$in": ["Telecom", "Telecom / Data Platform"]}
            else:
                filters["domain"] = {"$eq": d.title()}
        else:
            # multiple domains requested, though rare
            mapped_domains = []
            for d in found_domains:
                if d == "supply chain": mapped_domains.extend(["Logistics / Supply Chain", "Manufacturing / Supply Chain", "Food & Beverage / Supply Chain"])
                elif d == "healthcare": mapped_domains.extend(["Healthcare", "Healthcare / Pharma", "FinTech / Healthcare"])
                elif d == "pharma": mapped_domains.extend(["Pharma / Life Sciences", "Pharma / Healthcare", "Healthcare / Pharma"])
                else: mapped_domains.append(d.title())
            filters["domain"] = {"$in": mapped_domains}

    # Extract common technology stack constraints
    tech_keywords = ["kafka", "azure", "aws", "python", "pytorch", "tensorflow", "react", "fastapi", "snowflake", "dbt", "neo4j", "spark", "kubernetes", "redis", "postgresql", "docker"]
    found_techs = [t for t in tech_keywords if re.search(r'\b' + t + r'\b', query_lower)]
    
    constraints = []
    if "team_size" in filters: constraints.append({"team_size": filters["team_size"]})
    if "duration" in filters: constraints.append({"duration": filters["duration"]})
    if "domain" in filters: constraints.append({"domain": filters["domain"]})
    
    # If multiple filters exist, wrap them in $and for ChromaDB metadata filters
    final_where = None
    if len(constraints) == 1:
        final_where = constraints[0]
    elif len(constraints) > 1:
        final_where = {"$and": constraints}
        
    # For technologies, we return the list of keywords to filter manually in Python
    # because ChromaDB's $contains operator is case-sensitive and unreliable.
    
    # Remove the constraint text from the query to get pure semantic meaning
    semantic_query = re.sub(r'(?:under|less than|less then|<)\s*\d+\s*(?:people|team size|team|members|months|duration)?', '', query_lower)
    semantic_query = re.sub(r'(?:team size|team of|with|exact|exactly|of|have|has|only|just|are)\s*\d+\s*(?:people|members)?', '', semantic_query)
    semantic_query = re.sub(r'(?:over|more than|more then|greater than|>)\s*\d+\s*(?:people|team size|team|members|months|duration)?', '', semantic_query)
    semantic_query = re.sub(r'(?:duration of|lasting)\s*\d+\s*months', '', semantic_query)
        
    return semantic_query.strip(), final_where, found_techs
