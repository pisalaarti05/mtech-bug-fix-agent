"""Reconstruct full modules from a private zip and pinned Git blob cache. No imports."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import sys
import zipfile

from inventory import rows

HERE = Path(__file__).resolve().parent


def inspect(task, record, source):
    before = record["prompt"].split("\nBUGGY CODE TO REPLACE:\n", 1)[1].split(
        "\n\nReturn only the complete corrected replacement", 1)[0]
    code = record["model_response"]
    if not before or source.count(before) != 1:
        return "ambiguous or missing", ""
    if task["granularity"] == "file":
        if before != source:
            return "partial file", ""
    else:
        nodes = [n for n in ast.walk(ast.parse(source)) if isinstance(
            n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == task["unit"]]
        if not any(ast.get_source_segment(source, n) in before for n in nodes):
            return "boundary unknown", ""
    updated = source.replace(before, code, 1)
    digest = hashlib.sha256(updated.encode()).hexdigest()
    if updated == source:
        return "unchanged", digest
    try:
        compile(updated, "<modified>", "exec")
    except SyntaxError as exc:
        return f"{type(exc).__name__} L{exc.lineno}", digest
    return "compiles", digest


def main(archive, cache):
    tasks = rows(HERE.parent / "protocol/goldset-evaluation-sample.csv")
    with (HERE / "replay.csv").open() as f:
        records = list(csv.DictReader(f))
    with zipfile.ZipFile(archive) as z:
        for r in records:
            fp, arm = r["fingerprint"], r["arm"]
            name, = [n for n in z.namelist() if n.endswith(f"_{fp}_{arm}.json")]
            d = json.loads(z.read(name))
            t = tasks[fp]
            if (d["requested_commit"] != t["parent"] or d["condition"] != arm
                    or hashlib.sha256(d["model_response"].encode()).hexdigest() != r["extracted_sha256"]):
                raise ValueError(name)
            blob = json.loads((Path(cache) / (fp + ".json")).read_text(encoding="utf8"))
            raw = blob["content"].encode()
            if hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() != blob["sha"]:
                raise ValueError("corrupt cached blob")
            source = raw.decode().replace("\r\n", "\n")
            check, digest = inspect(t, d, source)
            r.update(path=blob["path"], parent_blob=blob["sha"], full_check=check,
                     applied_sha256=digest, output_tokens=d["generation_usage"]["output_tokens"],
                     v1_diagnostic="collection" if "error during collection" in d.get("failure_reason", "")
                     else ("other setup" if r["v1_stage"] == "post_replacement_test_setup" else ""))
    with (HERE / "screen.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    main(*sys.argv[1:])
