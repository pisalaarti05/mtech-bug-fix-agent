"""Read-only quick scan. Python 3.12+ and pinned Ruff in this environment."""

import argparse
import ast
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path

RULES = "F821,F823,F601,F602,F811,B006,B012,B023,B032,F401,F841"
SKIP = {
    "venv",
    "env",
    "node_modules",
    "site-packages",
    "dist",
    "build",
    "vendor",
    "generated",
    "__pycache__",
    "__pypackages__",
    "third_party",
}
LIMIT = 1024 * 1024


def linked(p):
    return p.is_symlink() or p.is_junction()


def excluded(p):
    name = p.name.lower()
    if linked(p):
        return "link"
    if (
        name.startswith(".")
        or name in SKIP
        or (p.is_dir() and (p / "pyvenv.cfg").exists())
    ):
        return "excluded"
    if p.is_dir():
        return None
    if not p.is_file() or p.suffix.lower() != ".py":
        return "non_python"
    if re.search(
        r"secret|credential|password|private_key|_pb2(_grpc)?\.py$|generated", name
    ):
        return "sensitive_or_generated"
    if p.stat().st_size > LIMIT:
        return "oversize"


def symbols(tree):
    result = []

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            scope = prefix
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                scope = prefix + child.name + "."
                if not isinstance(child, ast.ClassDef):
                    result.append(
                        dict(name=scope[:-1], start=child.lineno, end=child.end_lineno)
                    )
            visit(child, scope)

    visit(tree, "")
    return result


def inspect_file(p, path, ruff, cwd):
    with p.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("size changed")
    encoding = tokenize.detect_encoding(io.BytesIO(data).readline)[0]
    source = data.decode(encoding)
    tree = ast.parse(source)
    compile(tree, "<scan>", "exec")
    funcs = symbols(tree)
    proc = subprocess.run(
        [
            ruff,
            "check",
            "--isolated",
            "--no-cache",
            "--ignore-noqa",
            "--target-version",
            "py312",
            "--select",
            RULES,
            "--output-format",
            "json",
            "-",
        ],
        input=source.encode(),
        capture_output=True,
        cwd=cwd,
        timeout=10,
    )
    if proc.returncode not in (0, 1):
        raise RuntimeError
    findings = []
    for item in json.loads(proc.stdout):
        rule = item["code"]
        line, col = (item["location"]["row"], item["location"]["column"])
        fn = next(
            (f["name"] for f in reversed(funcs) if f["start"] <= line <= f["end"]), None
        )
        key = json.dumps([path, rule, line, col, item["message"]], ensure_ascii=True)
        findings.append(
            dict(
                id=hashlib.sha256(key.encode()).hexdigest()[:20],
                rule=rule,
                line=line,
                column=col,
                function=fn,
                category="maintenance" if rule in ("F401", "F841") else "potential_bug",
                message=item["message"],
            )
        )
    return dict(
        path=path,
        sha256=hashlib.sha256(data).hexdigest(),
        functions=funcs,
        findings=findings,
    )


def scan(root, progress=None):
    root = Path(root).absolute()
    if any(linked(p) for p in (root, *root.parents)) or not root.is_dir():
        raise ValueError("Select a local directory without links")
    ruff = Path(sys.executable).with_name("ruff.exe" if os.name == "nt" else "ruff")
    files, skips, errors = [], [], []
    with tempfile.TemporaryDirectory() as cwd:
        if (
            subprocess.check_output([ruff, "--version"], cwd=cwd, timeout=10).strip()
            != b"ruff 0.11.12"
        ):
            raise RuntimeError("Expected Ruff 0.11.12")
        pending = [root]
        while pending:
            folder = pending.pop()
            try:
                entries = sorted(folder.iterdir())
            except OSError:
                errors.append(
                    dict(path=folder.relative_to(root).as_posix(), kind="unreadable")
                )
                continue
            for p in entries:
                path = p.relative_to(root).as_posix()
                if progress:
                    progress(len(files), path)
                try:
                    reason = excluded(p)
                    if reason:
                        skips.append(dict(path=path, reason=reason))
                    elif p.is_dir():
                        pending.append(p)
                    else:
                        files.append(inspect_file(p, path, ruff, cwd))
                except SyntaxError as e:
                    errors.append(dict(path=path, kind="syntax", line=e.lineno))
                except (
                    OSError,
                    ValueError,
                    LookupError,
                    RuntimeError,
                    subprocess.TimeoutExpired,
                ) as e:
                    errors.append(dict(path=path, kind=type(e).__name__))
    files.sort(key=lambda f: f["path"])
    return dict(
        ruff="0.11.12",
        rules=RULES,
        summary=dict(
            scanned=len(files),
            functions=sum(len(f["functions"]) for f in files),
            findings=sum(len(f["findings"]) for f in files),
            skipped=len(skips),
            errors=len(errors),
        ),
        files=files,
        skipped=skips,
        errors=errors,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?")
    args = parser.parse_args()
    if not args.folder:
        from tkinter.filedialog import askdirectory

        args.folder = askdirectory(
            title="RepoWise AI | Select Python repository", mustexist=True
        )
        if not args.folder:
            raise SystemExit()
    result = scan(args.folder)
    print(json.dumps(result, indent=2))
    sys.exit(1 if result["errors"] else 0)
