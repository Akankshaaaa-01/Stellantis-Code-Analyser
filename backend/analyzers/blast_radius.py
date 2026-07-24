import networkx as nx

def calculate(graph: nx.DiGraph, changed_files: list[str]) -> dict:
    affected_files = set()
    
    # BFS to find all descendants (affected by changes)
    for file in changed_files:
        affected_files.add(file)
        if file in graph:
            descendants = nx.descendants(graph, file)
            affected_files.update(descendants)
            
    # Derive affected modules (folders)
    affected_modules = set()
    for f in affected_files:
        parts = f.split('/')
        if len(parts) > 1:
            affected_modules.add(parts[0])
            
    return {
        "files": list(affected_files),
        "modules": list(affected_modules),
        "api_endpoints_affected": sum(1 for f in affected_files if "router" in f or "api" in f)
    }
