import os
import tree_sitter_python as tspython
from tree_sitter import Language, Parser

def get_python_parser():
    py_language = Language(tspython.language())
    parser = Parser(py_language)
    return parser

def extract_dependencies(file_path: str):
    if not file_path.endswith(".py"):
        return {"imports": [], "definitions": []}
        
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
    except Exception:
        return {"imports": [], "definitions": []}
        
    parser = get_python_parser()
    tree = parser.parse(bytes(code, "utf8"))
    
    imports = set()
    definitions = set()
    
    def traverse(node):
        if node.type == "import_statement":
            for child in node.children:
                if child.type == "dotted_name":
                    imports.add(code[child.start_byte:child.end_byte])
                elif child.type == "aliased_import":
                    for sub in child.children:
                        if sub.type == "dotted_name":
                            imports.add(code[sub.start_byte:sub.end_byte])
        elif node.type == "import_from_statement":
            for child in node.children:
                if child.type in ("dotted_name", "relative_import"):
                    module = code[child.start_byte:child.end_byte].lstrip(".")
                    if module:
                        imports.add(module)
        elif node.type in ("function_definition", "class_definition"):
            for child in node.children:
                if child.type == "identifier":
                    definitions.add(code[child.start_byte:child.end_byte])
                    break
                    
        for child in node.children:
            traverse(child)
            
    traverse(tree.root_node)
    
    return {
        "imports": list(imports),
        "definitions": list(definitions),
    }
