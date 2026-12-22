"""Validate one proposed function replacement on a disposable file copy."""

import ast
import json
import operator
import os
import subprocess
import tempfile
import textwrap
from pathlib import Path

from .context import canonical, digest
from .scan import scan, linked, excluded
from .providers import validate

ORDERS = "3ddf4236b48efa10d80b63dd23ee85b746d6ffa672130e1d310cd61957cabf7e"
RATES = "e2e9a3ffe71fc9e1ff28ee3ee7aca49d1863091b06276472deaea5360e55d5ba"
CASES = ((0, 40), (100, 140), (499, 539), (500, 500), (501, 501))
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul}


def read_source(root, item):
    root = Path(root).absolute()
    path = root / item["path"]
    if (
        not path.is_relative_to(root)
        or Path(item["path"]).anchor
        or ".." in path.parts
        or any(
            excluded(x) for x in path.parents if x != root and x.is_relative_to(root)
        )
        or any(linked(x) for x in (path, *path.parents))
        or excluded(path)
        or not path.is_file()
    ):
        raise ValueError("unsafe path")
    data = path.read_bytes()
    if digest(data) != item["sha256"]:
        raise ValueError("source changed, rescan")
    return data


def prepare(root, report, p, r):
    t = p["target"]
    if r["status"] != "preview" or digest(canonical(p).encode()) != r["input_sha256"]:
        raise ValueError("unmatched preview")
    index = {f["path"]: f for f in report["files"]}
    for item in [t, *p["definitions"]]:
        file = index.get(item["path"])
        if (
            not file
            or file["sha256"] != item["sha256"]
            or {k: item[k] for k in ("name", "start", "end")} not in file["functions"]
        ):
            raise ValueError("target outside scan")
        raw = read_source(root, item)
        if (
            "\n".join(raw.decode("utf8").splitlines()[item["start"] - 1 : item["end"]])
            != item["source"]
        ):
            raise ValueError("span changed")
    data = read_source(root, t)
    if validate(r["answer"], t) != "preview":
        raise ValueError("invalid replacement")
    lines = data.decode().splitlines(keepends=True)
    start, end = t["start"] - 1, t["end"]
    if start < 0 or end > len(lines) or start >= end:
        raise ValueError("invalid span")
    indent = lines[start][: len(lines[start]) - len(lines[start].lstrip())]
    newline = "\r\n" if lines[start].endswith("\r\n") else "\n"
    code = textwrap.dedent(r["answer"]["replacement"]).strip()
    replacement = textwrap.indent(code, indent).replace("\n", newline)
    if lines[end - 1].endswith("\n"):
        replacement += newline
    updated = ("".join(lines[:start]) + replacement + "".join(lines[end:])).encode()
    # Require the module AST to equal the old tree with exactly one node swapped.
    tree = ast.parse(data)
    nodes = [
        n
        for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        and n.lineno == start + 1
        and n.end_lineno == end
    ]
    if len(nodes) != 1:
        raise ValueError("ambiguous span")
    old = nodes[0]
    new = ast.parse(code).body[0]
    if new.decorator_list:
        raise ValueError("decorator changes unsupported")
    new.decorator_list = old.decorator_list

    class Replace(ast.NodeTransformer):
        def visit(self, node):
            return new if node is old else super().visit(node)

    expected = Replace().visit(tree)
    actual = ast.parse(updated)
    compile(actual, "<copy>", "exec")
    if ast.dump(expected) != ast.dump(actual):
        raise ValueError("change outside target")
    return data, updated


def shop_checks(data):
    """Evaluate only the operator in an otherwise fixed AST. No eval or exec."""
    expr = ast.parse(data).body[1]
    for kind, fn in OPS.items():
        template = ast.parse(
            "def order_total(price):\n    return price - delivery_fee(price)"
        ).body[0]
        template.body[0].value.op = kind()
        if ast.dump(template) == ast.dump(expr):
            values = [fn(price, 0 if price >= 500 else 40) for price, _ in CASES]
            return dict(
                operator=kind.__name__,
                values=values,
                passed=sum(v == expected for v, (_, expected) in zip(values, CASES)),
            )
    return None


def docker_check(original, changed, rates, docker):
    """No host mounts, downloads or arbitrary fixture. Only pinned shop shapes."""
    if digest(original) != ORDERS or digest(rates) != RATES or not shop_checks(changed):
        raise ValueError("unapproved fixture")
    template = ast.parse(original)
    template.body[1] = ast.parse(changed).body[1]
    if ast.dump(template) != ast.dump(ast.parse(changed)):
        raise ValueError("module changed")
    script = """import json,sys,types
rates=types.ModuleType("rates")
sys.modules["rates"]=rates
helper,original,changed,prices=json.load(sys.stdin)
exec(helper,rates.__dict__)
results=[]
for source in (original,changed):
    scope={}
    exec(source,scope)
    results.append([scope["order_total"](p) for p in prices])
print(json.dumps(results))
"""
    try:
        image = subprocess.check_output(
            [docker, "image", "inspect", "python:3.12.10-slim", "--format", "{{.Id}}"],
            stderr=subprocess.DEVNULL,
            timeout=5,
            text=True,
        ).strip()
        if not image.startswith("sha256:"):
            return {"status": "unavailable"}
        name = "repowise-" + os.urandom(8).hex()
        cmd = [
            docker,
            "run",
            "--name",
            name,
            "--pull=never",
            "--rm",
            "-i",
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--user=65534:65534",
            "--pids-limit=16",
            "--memory=128m",
            "--cpus=0.5",
            "--ulimit",
            "cpu=5:5",
            "--entrypoint",
            "python",
            image,
            "-I",
            "-S",
            "-B",
            "-c",
            script,
        ]
        args = [
            rates.decode(),
            original.decode(),
            changed.decode(),
            [p for p, _ in CASES],
        ]
        try:
            out = subprocess.run(
                cmd,
                input=json.dumps(args).encode(),
                capture_output=True,
                check=True,
                timeout=15,
            )
        except subprocess.TimeoutExpired:
            subprocess.run([docker, "rm", "-f", name], timeout=5, capture_output=True)
            return {"status": "timeout"}
        before, after = json.loads(out.stdout)
        if before != shop_checks(original)["values"]:
            return {"status": "baseline_error"}
        return dict(
            status="passed" if after == [e for _, e in CASES] else "failed",
            image=image,
            before=before,
            after=after,
        )
    except (ValueError, OSError, subprocess.SubprocessError):
        return {"status": "unavailable"}


def trial(root, report, p, r, *, approved=False, docker=None):
    if approved is not True:
        raise PermissionError("review and approve first")
    before, after = prepare(root, report, p, r)
    record = dict(
        original=digest(before),
        candidate=digest(after),
        syntax="passed",
        python_tests={"status": "not_run"},
    )
    with tempfile.TemporaryDirectory() as d:
        staging = Path(d)
        if staging.resolve().is_relative_to(Path(root).resolve()):
            raise ValueError("temporary folder inside repository")
        work = staging / "work"
        work.mkdir()
        backup = staging / "original.bak"
        backup.write_bytes(before)
        path = work / "target.py"
        path.write_bytes(before)

        def warnings():
            result = scan(work)
            if result["errors"] or len(result["files"]) != 1:
                raise ValueError("copy rescan failed")
            return [h["rule"] for h in result["files"][0]["findings"]]

        record["rules_before"] = warnings()
        try:
            path.write_bytes(after)
            record["rules_after"] = warnings()
            if (
                record["original"] == ORDERS
                and p["target"]["name"] == "order_total"
                and len(p["definitions"]) == 1
                and p["definitions"][0]["sha256"] == RATES
            ):
                check = shop_checks(path.read_bytes())
                if check:
                    record.update(
                        cases=CASES,
                        baseline=shop_checks(before),
                        candidate_checks=check,
                    )
                    if docker:
                        record["python_tests"] = docker_check(
                            before,
                            after,
                            read_source(root, p["definitions"][0]),
                            docker,
                        )
        finally:
            path.write_bytes(backup.read_bytes())
            if path.read_bytes() != before:
                raise RuntimeError("rollback failed")
            record["rollback"] = "byte-identical"
        if read_source(root, p["target"]) != before:
            raise ValueError("source changed")
        record["original_unchanged"] = True
    return record
