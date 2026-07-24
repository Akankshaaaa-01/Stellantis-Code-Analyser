import networkx as nx
from analyzers.blast_radius import calculate

def test_blast_radius_includes_dependents():
    graph = nx.DiGraph()
    graph.add_edge("services/base.py", "routers/api.py")
    graph.add_edge("services/base.py", "services/worker.py")

    result = calculate(graph, ["services/base.py"])

    assert "services/base.py" in result["files"]
    assert "routers/api.py" in result["files"]
    assert "services/worker.py" in result["files"]
    assert "services" in result["modules"]
    assert result["api_endpoints_affected"] >= 1

def test_blast_radius_unknown_file_still_counted():
    graph = nx.DiGraph()
    result = calculate(graph, ["new_feature.py"])
    assert "new_feature.py" in result["files"]

def test_blast_radius_no_propagation_for_isolated():
    graph = nx.DiGraph()
    graph.add_node("isolated.py")
    result = calculate(graph, ["isolated.py"])
    assert result["files"] == ["isolated.py"]
    assert result["api_endpoints_affected"] == 0
