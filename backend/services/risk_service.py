import networkx as nx

def calculate_risk(graph: nx.DiGraph, changed_files: list[str], blast_radius: dict) -> dict:
    score = 0
    reasons = []
    
    affected_files = len(blast_radius["files"])
    
    if affected_files > 10:
        score += 40
        reasons.append("High number of files affected (>10).")
    elif affected_files > 3:
        score += 20
        reasons.append("Moderate number of files affected.")
        
    if blast_radius["api_endpoints_affected"] > 0:
        score += 30
        reasons.append(f"{blast_radius['api_endpoints_affected']} API endpoints potentially affected.")
        
    # Dependency fan-in check
    max_fan_in = 0
    for f in changed_files:
        if f in graph:
            fan_in = graph.out_degree(f) # how many files depend on this changed file
            if fan_in > max_fan_in:
                max_fan_in = fan_in
                
    if max_fan_in > 5:
        score += 30
        reasons.append("Highly depended-upon file was modified.")
        
    score = min(score, 100)
    
    level = "Low"
    if score >= 70:
        level = "High"
    elif score >= 40:
        level = "Medium"
        
    return {
        "score": score,
        "level": level,
        "reasons": reasons if reasons else ["Change is isolated with low impact."]
    }
