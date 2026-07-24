import pytest
from services.graph_service import resolve_import, _build_file_index
import os
import tempfile

def test_resolve_import_finds_module():
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "services"))
        with open(os.path.join(tmp, "services", "git_service.py"), "w") as f:
            f.write("x = 1\n")
        index = _build_file_index(tmp)
        resolved = resolve_import("services.git_service", "main.py", index)
        assert resolved == "services/git_service.py"

def test_resolve_import_skips_stdlib():
    index = {}
    assert resolve_import("os", "main.py", index) is None
    assert resolve_import("json", "main.py", index) is None
