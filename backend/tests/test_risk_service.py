import networkx as nx
from services.risk_service import calculate_risk

def test_high_risk_many_affected_files():
    graph = nx.DiGraph()
    blast = {
        "files": [f"file{i}.py" for i in range(15)],
        "modules": ["a", "b"],
        "api_endpoints_affected": 2,
    }
    result = calculate_risk(graph, ["changed.py"], blast)
    assert result["score"] >= 70
    assert result["level"] == "High"

def test_low_risk_isolated_change():
    graph = nx.DiGraph()
    graph.add_node("utils/helper.py")
    blast = {
        "files": ["utils/helper.py"],
        "modules": ["utils"],
        "api_endpoints_affected": 0,
    }
    result = calculate_risk(graph, ["utils/helper.py"], blast)
    assert result["score"] < 40
    assert result["level"] == "Low"

def test_medium_risk_moderate_files():
    graph = nx.DiGraph()
    blast = {
        "files": [f"f{i}.py" for i in range(8)],
        "modules": ["mod"],
        "api_endpoints_affected": 1,
    }
    result = calculate_risk(graph, ["f0.py"], blast)
    assert 40 <= result["score"] < 70
    assert result["level"] == "Medium"

def test_high_fan_in_dependency():
    graph = nx.DiGraph()
    changed = "core/base.py"
    graph.add_node(changed)
    for i in range(8):
        dep = f"consumer{i}.py"
        graph.add_node(dep)
        graph.add_edge(changed, dep)
    blast = {
        "files": [changed] + [f"consumer{i}.py" for i in range(8)],
        "modules": ["core"],
        "api_endpoints_affected": 0,
    }
    result = calculate_risk(graph, [changed], blast)
    assert result["score"] >= 40
    assert any("depended" in r.lower() for r in result["reasons"])
