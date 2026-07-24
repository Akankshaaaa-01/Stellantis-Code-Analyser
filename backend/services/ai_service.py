import os
import json
import re
import google.generativeai as genai

GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")

def generate_summary(changed_files: list[str], blast_radius: dict, risk_score: dict) -> dict:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return _rule_based_summary(changed_files, blast_radius, risk_score)
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        prompt = f"""
Analyze the following code change impact for a software engineering team.
Changed Files: {changed_files}
Affected Files: {blast_radius['files']}
Affected Modules: {blast_radius['modules']}
API Endpoints Potentially Affected: {blast_radius.get('api_endpoints_affected', 0)}
Risk Score: {risk_score['score']} ({risk_score['level']})
Risk Reasons: {risk_score.get('reasons', [])}

Respond ONLY with valid JSON (no markdown) containing:
- impact_summary: 2-3 sentences summarizing the overall impact.
- deployment_recommendation: e.g., "Safe to deploy", "Requires manual QA", etc.
- explanation: A short explanation of WHY the risk is what it is.
- reviewer_summary: What should reviewers focus on?
"""
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        json_match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))
        return json.loads(text)
    except Exception as e:
        print(f"Gemini AI failed: {e}")
        return _rule_based_summary(changed_files, blast_radius, risk_score)

def recommend_tests(blast_radius: dict) -> list[dict]:
    tests = []
    
    if blast_radius.get("api_endpoints_affected", 0) > 0:
        tests.append({
            "category": "API Tests",
            "tests": ["run_api_integration_tests()"],
            "reason": f"Changes impact {blast_radius['api_endpoints_affected']} API endpoints.",
        })
        
    if len(blast_radius.get("modules", [])) > 1:
        tests.append({
            "category": "Integration Tests",
            "tests": [f"test_integration_{m}()" for m in blast_radius["modules"][:5]],
            "reason": "Changes span across multiple modules.",
        })
        
    py_files = [f for f in blast_radius.get("files", []) if f.endswith(".py")]
    tests.append({
        "category": "Unit Tests",
        "tests": [f"test_{f.split('/')[-1].replace('.py', '')}()" for f in py_files[:5]],
        "reason": "Direct unit tests for modified and dependent files.",
    })
    
    return tests

def _rule_based_summary(changed_files, blast_radius, risk_score):
    return {
        "impact_summary": (
            f"Changes in {len(changed_files)} file(s) may affect "
            f"{len(blast_radius['files'])} file(s) across "
            f"{len(blast_radius['modules'])} module(s)."
        ),
        "deployment_recommendation": (
            "Requires manual QA before production."
            if risk_score["score"] > 50
            else "Safe to deploy to staging."
        ),
        "explanation": " / ".join(risk_score.get("reasons", [])),
        "reviewer_summary": "Focus on API boundary changes and module inter-dependencies.",
    }
