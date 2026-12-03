"""Check that every Python package and CLI tool the project needs is available.

Usage:  python scripts/setup/env_check.py        (exit 1 if anything is missing)
"""
import importlib.util
import os
import shutil
import sys

PYTHON_MODULES = {
    # PDF / OCR / MCP helpers in the base env (marker-pdf lives in the paper-mcp env, see MCP_ENV_PY)
    "mcp": "mcp", "pymupdf4llm": "pymupdf4llm", "fitz": "pymupdf", "PIL": "Pillow",
    "httpx": "httpx", "pydantic": "pydantic", "pytesseract": "pytesseract", "ocrmypdf": "ocrmypdf",
    # project scripts and tests
    "pytest": "pytest", "jsonschema": "jsonschema", "pikepdf": "pikepdf", "bibtexparser": "bibtexparser",
    "pybtex": "pybtex", "spylls": "spylls", "pypdf": "pypdf", "scipy": "scipy", "pandas": "pandas",
    "matplotlib": "matplotlib", "requests": "requests", "yaml": "pyyaml", "playwright": "playwright",
    # Project/ app
    "flask": "flask", "google.genai": "google-genai", "dotenv": "python-dotenv",
}
TEX_BIN = r"D:\texlive\2026\bin\windows"
CLI_TOOLS = ["git", "python3", "pdftoppm", "pdftotext", "pandoc", "java", "tesseract", "gswin64c"]
VERAPDF = r"D:\tools\verapdf\verapdf.bat"  # PDF/A validator (ADR-001, check 11)
MCP_ENV_PY = r"C:\Users\Daenox\miniconda3\envs\paper-mcp\python.exe"
MCP_ENV_IMPORTS = "import mcp, marker, pymupdf4llm, fitz, PIL, httpx, pydantic"
TEX_TOOLS = ["pdflatex", "lualatex", "biber", "latexmk", "kpsewhich"]


def missing_modules():
    out = []
    for mod, pkg in PYTHON_MODULES.items():
        try:
            if importlib.util.find_spec(mod) is None:
                out.append(pkg)
        except (ImportError, ValueError):
            out.append(pkg)
    return out


def missing_tools(names, extra_path=None):
    path = os.environ.get("PATH", "")
    if extra_path:
        path = extra_path + os.pathsep + path
    return [n for n in names if shutil.which(n, path=path) is None]


def mcp_env_problem():
    import subprocess
    if not os.path.exists(MCP_ENV_PY):
        return "paper-mcp env missing (" + MCP_ENV_PY + ")"
    r = subprocess.run([MCP_ENV_PY, "-c", MCP_ENV_IMPORTS], capture_output=True, text=True)
    return None if r.returncode == 0 else "paper-mcp env imports failed: " + (r.stderr.strip().splitlines() or ["?"])[-1]


def tesseract_ukr_problem():
    import subprocess
    exe = shutil.which("tesseract")
    if not exe:
        return None  # already reported as a missing CLI tool
    env = dict(os.environ)
    env.setdefault("TESSDATA_PREFIX", r"C:\Users\Daenox\miniconda3\share\tessdata")
    r = subprocess.run([exe, "--list-langs"], capture_output=True, text=True, env=env)
    return None if "ukr" in (r.stdout + r.stderr).split() else "tesseract has no 'ukr' language data"


def main():
    problems = []
    mods = missing_modules()
    if mods:
        problems.append("python packages missing: " + ", ".join(mods))
    tools = missing_tools(CLI_TOOLS)
    if tools:
        problems.append("CLI tools missing: " + ", ".join(tools))
    tex = missing_tools(TEX_TOOLS, TEX_BIN)
    if tex:
        problems.append("TeX tools missing: " + ", ".join(tex))
    if not os.path.exists(VERAPDF):
        problems.append("veraPDF missing (" + VERAPDF + ")")
    for check in (mcp_env_problem, tesseract_ukr_problem):
        msg = check()
        if msg:
            problems.append(msg)
    if problems:
        print("env_check: PROBLEMS")
        for p in problems:
            print("  -", p)
        return 1
    print("env_check: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
