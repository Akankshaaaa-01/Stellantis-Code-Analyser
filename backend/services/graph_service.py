import networkx as nx
import os
from parser.ast_parser import extract_dependencies

STDLIB_TOP_LEVEL = {
    "os", "sys", "re", "json", "math", "time", "datetime", "typing", "pathlib",
    "collections", "itertools", "functools", "subprocess", "shutil", "tempfile",
    "uuid", "logging", "asyncio", "abc", "copy", "enum", "io", "hashlib", "base64",
    "urllib", "http", "email", "html", "xml", "csv", "sqlite3", "unittest", "pytest",
    "dataclasses", "contextlib", "warnings", "traceback", "inspect", "importlib",
}

def _build_file_index(repo_path: str) -> dict[str, str]:
    index: dict[str, str] = {}
    for root, _, files in os.walk(repo_path):
        if ".git" in root.split(os.sep):
            continue
        for file in files:
            if not file.endswith(".py"):
                continue
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, repo_path).replace("\\", "/")
            module_path = rel_path[:-3].replace("/", ".")
            index[module_path] = rel_path
            index[rel_path] = rel_path
            basename = file[:-3]
            if basename not in index:
                index[basename] = rel_path
    return index

def resolve_import(import_name: str, source_file: str, file_index: dict[str, str]) -> str | None:
    if not import_name or import_name.startswith("."):
        return None

    top = import_name.split(".")[0]
    if top in STDLIB_TOP_LEVEL:
        return None

    candidates = [
        import_name,
        import_name.replace(".", "/") + ".py",
        import_name.replace(".", "/") + "/__init__.py",
    ]

    for candidate in candidates:
        if candidate in file_index:
            return file_index[candidate]

    path_candidate = import_name.replace(".", "/") + ".py"
    if path_candidate in file_index.values():
        return path_candidate

    for mod_path, rel_path in file_index.items():
        if mod_path.endswith("." + import_name) or mod_path == import_name:
            return rel_path

    return None

def build_graph(repo_path: str) -> nx.DiGraph:
    graph = nx.DiGraph()
    file_index = _build_file_index(repo_path)
    python_files = [p for p in file_index.values() if p.endswith(".py")]
    python_files = list(dict.fromkeys(python_files))

    for rel_path in python_files:
        graph.add_node(rel_path, type="file")
        file_path = os.path.join(repo_path, rel_path)
        deps = extract_dependencies(file_path)

        for imp in deps["imports"]:
            target = resolve_import(imp, rel_path, file_index)
            if target and target != rel_path:
                graph.add_node(target, type="file")
                graph.add_edge(target, rel_path, type="imports")

    return graph

def extract_subgraph(graph: nx.DiGraph, affected_files: list[str], changed_files: list[str]) -> nx.DiGraph:
    """Return only nodes/edges relevant to the impact zone."""
    focus = set(affected_files) | set(changed_files)
    focus = {f for f in focus if f in graph or f.endswith(".py")}

    for f in list(focus):
        if f not in graph:
            graph.add_node(f, type="file", orphan=True)
            focus.add(f)

    subgraph = graph.subgraph(focus).copy()

    if subgraph.number_of_nodes() == 0 and changed_files:
        for f in changed_files:
            subgraph.add_node(f, type="file", changed=True)

    return subgraph

def graph_to_dict(graph: nx.DiGraph) -> dict:
    return {
        "nodes": [{"id": node, **data} for node, data in graph.nodes(data=True)],
        "edges": [{"source": u, "target": v, **data} for u, v, data in graph.edges(data=True)],
    }
