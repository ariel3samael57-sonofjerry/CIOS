import ast
import re

STUB_PATTERNS = [
    re.compile(r"TODO", re.IGNORECASE),
    re.compile(r"FIXME", re.IGNORECASE),
    re.compile(r"placeholder", re.IGNORECASE),
    re.compile(r"pass\s*$", re.MULTILINE),
    re.compile(r"\.\.\.\s*$", re.MULTILINE),
    re.compile(r"197,656,817"),
]

def validate_python_syntax(content: str) -> bool:
    try:
        ast.parse(content)
        return True
    except SyntaxError:
        return False

def detect_stubs(content: str) -> bool:
    for pattern in STUB_PATTERNS:
        if pattern.search(content):
            return True
    return False

def gate_new_file(path: str, content: str) -> bool:
    if not content or not content.strip():
        return False
    
    if path.endswith(".py"):
        if not validate_python_syntax(content):
            return False
        if detect_stubs(content):
            return False
            
    return True

def ingest_colab_job(job_id: int, content: str) -> bool:
    if not gate_new_file(f"job_{job_id}.py", content):
        return False
    
    spec = {"author_backend": "colab"}
    try:
        from traceability_backfill import ensure_at_landing
        ensure_at_landing(job_id, spec=spec)
        return True
    except Exception:
        return False

