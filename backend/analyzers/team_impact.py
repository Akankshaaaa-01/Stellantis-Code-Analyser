import os

def analyze(repo_path: str, blast_radius: dict) -> dict:
    affected_teams = set()
    suggested_reviewers = set()
    
    # Try reading CODEOWNERS
    codeowners_path = os.path.join(repo_path, ".github", "CODEOWNERS")
    if not os.path.exists(codeowners_path):
        codeowners_path = os.path.join(repo_path, "CODEOWNERS")
        
    if os.path.exists(codeowners_path):
        with open(codeowners_path, "r") as f:
            lines = f.readlines()
            for file in blast_radius["files"]:
                for line in lines:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    parts = line.split()
                    if len(parts) >= 2:
                        pattern = parts[0]
                        owners = parts[1:]
                        # Simplistic matching for MVP
                        if pattern.replace("*", "") in file:
                            for owner in owners:
                                if owner.startswith("@"):
                                    if "/" in owner:
                                        affected_teams.add(owner)
                                    else:
                                        suggested_reviewers.add(owner)
    else:
        # Infer from folders if no CODEOWNERS
        for mod in blast_radius["modules"]:
            affected_teams.add(f"team-{mod}")
            suggested_reviewers.add(f"@lead-{mod}")
            
    return {
        "affected_teams": list(affected_teams) or ["team-core"],
        "suggested_reviewers": list(suggested_reviewers) or ["@repo-admin"]
    }
