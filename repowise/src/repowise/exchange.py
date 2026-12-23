"""Bounded, data-only imports. No HTTP client or credential access."""

import hashlib
import json
import math
import re
from pathlib import Path
from .context import digest, canonical
from .providers import validate, render, SYSTEM
from .validation import read_source
from .agents import TEAM_SYSTEM

BASE = Path(__file__).resolve().parents[2]
BATCH = "502ae548194b7357d5e7dd00c2921115f8e5e779e9b7466765fb53765de14d12"
MODEL = "Qwen/Qwen2.5-Coder-7B-Instruct"


def checksum(value):
    return digest(canonical(value).encode())


def approved():
    tasks = json.loads((BASE / "evidence/colab-input.json").read_text(encoding="utf8"))
    if checksum(tasks) != BATCH:
        raise ValueError("development batch altered")
    return {x["case_id"]: x for x in tasks}


def export(path):
    with path.open("x", encoding="utf8") as f:
        json.dump(list(approved().values()), f, indent=2)


def same_input(root, p, r):
    if (r["input_sha256"], r["prompt"]) != (checksum(p), render(p)) or r["system"] not in (SYSTEM, TEAM_SYSTEM):
        raise ValueError("review settings changed")
    for item in [p["target"], *p["definitions"]]:
        read_source(root, item)


def approved_task(p):
    for task in approved().values():
        if (
            task["input_sha256"] == checksum(p)
            and task["prompt"] == render(p)
            and task["system"] == SYSTEM
        ):
            return task
    raise ValueError("only the three approved shop prompts are eligible")


def mock_remote(
    p,
    *,
    consent=False,
    credential_present=False,
    requests=0,
    output_tokens=256,
    send=None,
):
    """Simulate one approved request using a test double. Never read an API key."""
    if consent is not True:
        return "denied"
    task = approved_task(p)
    if re.search(
        r"(?i)password|api[_-]?key|bearer\s|private key|sk-[a-z0-9]{12}",
        canonical(task),
    ):
        return "filtered"
    if not credential_present:
        return "missing_key"
    if (
        requests != 1
        or not 1 <= output_tokens <= 256
        or len(canonical(task).encode()) > 1600
    ):
        return "budget_blocked"
    if send is None:
        return "disabled"
    return send(
        dict(
            system=task["system"],
            prompt=task["prompt"],
            max_output_tokens=output_tokens,
        )
    )


def load_results(path, manifest=None):
    with path.open("rb") as f:
        data = f.read(128001)
    if len(data) > 128000:
        raise ValueError("file too large")
    tasks = approved()
    seen = set()
    result = []
    config = None
    for line in data.decode("utf8").splitlines():
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError("expected a JSON object")
        if row.pop("row_sha256", None) != checksum(row):
            raise ValueError("damaged checkpoint")
        k = row["case_id"]
        if k not in tasks or k in seen:
            raise ValueError("duplicate or unknown case")
        task = tasks[k]
        if (
            any(row[key] != task[key] for key in ("input_sha256", "request_sha256"))
            or row["batch"] != BATCH
        ):
            raise ValueError("wrong input")
        if row["model"] != MODEL or not re.fullmatch("[0-9a-f]{40}", row["revision"]):
            raise ValueError("wrong model")
        if config and row["revision"] != config:
            raise ValueError("mixed revisions")
        config = row["revision"]
        if row["result_id"] != checksum([MODEL, config, task["request_sha256"]]):
            raise ValueError("wrong result ID")
        if (
            type(row["seconds"]) not in (float, int)
            or not math.isfinite(row["seconds"])
            or row["seconds"] < 0
        ):
            raise ValueError("invalid time")
        if (
            not isinstance(row["raw"], str)
            or len(row["raw"]) > 8192
            or row["stop"] not in ("eos", "limit")
        ):
            raise ValueError("invalid response")
        p = json.loads((BASE / "evidence" / (k + ".json")).read_text())["evidence"]
        if checksum(p) != task["input_sha256"]:
            raise ValueError("stale local packet")
        status = "incomplete"
        if row["stop"] == "eos":
            try:
                    raw = row["raw"].strip()
                    block = re.fullmatch(r"```json\r?\n(.*?)\r?\n```", raw, re.S)
                    answer = json.loads(block[1] if block else raw)
                    status = validate(answer, p["target"])
            except (SyntaxError, TypeError, ValueError, RecursionError):
                status = "invalid"
        result.append(
            {
                **{
                    key: row[key]
                    for key in (
                        "case_id",
                        "model",
                        "revision",
                        "result_id",
                        "seconds",
                        "raw",
                        "stop",
                        "input_sha256",
                    )
                },
                "status": status,
                "source": "Colab import",
            }
        )
        seen.add(k)
    if seen != set(tasks):
        raise ValueError("incomplete batch")
    if manifest is not None:
        with manifest.open("rb") as stream:
            payload = stream.read(16385)
        if len(payload) > 16384:
            raise ValueError("manifest too large")
        meta = json.loads(payload)
        expected = dict(
            results_sha256=hashlib.sha256(data).hexdigest(),
            batch=BATCH,
            model=MODEL,
            revision=config,
            quantization="NF4",
            max_new_tokens=256,
            do_sample=False,
            format="unconstrained",
        )
        if not isinstance(meta, dict) or any(
            type(meta.get(k)) is not type(v) or meta[k] != v
            for k, v in expected.items()
        ):
            raise ValueError("manifest mismatch")
    return result


def comparison(p, reviews, imports):
    key = checksum(p)
    rows = [
        dict(r, source="Local team" if r.get("system") == TEAM_SYSTEM else "Local")
        for packet, r in reviews
        if checksum(packet) == key
        and r["input_sha256"] == key
        and r["prompt"] == render(p)
        and r["system"] in (SYSTEM, TEAM_SYSTEM)
    ]
    return rows + [r for r in imports if r["input_sha256"] == key]
