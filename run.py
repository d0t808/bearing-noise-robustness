"""Reproduce the notebook from a fresh Python kernel."""
from pathlib import Path
import json
from tempfile import TemporaryDirectory
import sys

import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager

ROOT = Path(__file__).resolve().parent


def main():
    path = ROOT / "project.ipynb"
    notebook = nbformat.read(path, as_version=4)
    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.outputs = []
            cell.execution_count = None
    with TemporaryDirectory() as runtime:
        spec_dir = Path(runtime) / "project-python"
        spec_dir.mkdir()
        (spec_dir / "kernel.json").write_text(json.dumps({
            "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "language": "python", "display_name": "Project Python",
        }), encoding="utf-8")
        kernel = KernelManager(kernel_name="project-python",
                               kernel_spec_manager=KernelSpecManager(kernel_dirs=[runtime]),
                               connection_file=str(Path(runtime) / "connection.json"))
        NotebookClient(notebook, km=kernel, timeout=600, allow_errors=False,
                       record_timing=False).execute(cwd=str(ROOT))
    nbformat.validate(notebook)
    nbformat.write(notebook, path)
    print("Notebook completed; outputs and results saved.")


if __name__ == "__main__":
    main()
