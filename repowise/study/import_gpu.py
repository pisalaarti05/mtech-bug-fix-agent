"""Check the student-run pair as inert data. No code generation or execution here."""

import json
import sys
from collections import Counter
from pathlib import Path
from study.paired import MODEL, REMOTE, BATCH, check, digest, read


def verify(path, manifest, *, model=MODEL, revision=REMOTE):
    check(manifest.stat().st_size <= 16384, "manifest size")
    meta = json.loads(manifest.read_bytes())
    expected = dict(
        model=model,
        revision=revision,
        batch=BATCH,
        quantization="NF4",
        max_new_tokens=256,
        do_sample=False,
        format="unconstrained",
        results_sha256=digest(path),
    )
    check(
        all(type(meta.get(k)) is type(v) and meta[k] == v for k, v in expected.items()),
        "manifest mismatch",
    )
    rows = read(path, model, revision)
    for row in rows:
        check(
            type(row["output_tokens"]) is int
            and 1 <= row["output_tokens"] <= 256
            and (row["stop"] == "eos" or row["output_tokens"] == 256)
            and type(row["peak_bytes"]) is int
            and row["peak_bytes"] > 0
            and isinstance(row["gpu"], str)
            and row["gpu"],
            "GPU metrics",
        )
        for k, v in dict(
            transformers="5.27.1", bitsandbytes="0.51.0", accelerate="1.16.0"
        ).items():
            check(row["versions"][k] == v == meta["versions"][k], "version mismatch")
    return rows


if __name__ == "__main__":
    results = verify(*map(Path, sys.argv[1:]))
    print(
        len(results),
        Counter(r["stop"] for r in results),
        Counter(r["gpu"] for r in results),
    )
