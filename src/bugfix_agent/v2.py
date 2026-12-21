"""Phase 2 prompt planning and private, restartable generation. No candidate execution."""
from dataclasses import asdict
from hashlib import sha256
from itertools import permutations
import ast
import json
from math import ceil
import os
from pathlib import Path
import random
import re
import tempfile

from .model import chat_ids
from .retrieval import match_contexts


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def save(path, value):
    """Single writer. Atomic publication and a corruption check for interruptions."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as f:
        json.dump({"checksum": digest(value), "data": value}, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def load(path):
    data = json.loads(path.read_text(encoding="utf8"))
    if digest(data["data"]) != data["checksum"]:
        raise ValueError("Corrupt checkpoint")
    return data["data"]


def order(index):
    return tuple(permutations("ABC"))[index % 6]


def model_order(batch):
    return ("qwen", "deepseek")[::1 if batch % 2 == 0 else -1]


def prompt(task, snippets, previous=None, feedback=None):
    parts = ["Repair the supplied Python " + task["granularity"] +
             ". Return the complete replacement only. Preserve indentation and all unrelated definitions.",
             "Specification:\n" + task["spec"], "Buggy target:\n" + task["source_before"]]
    for s in snippets:
        parts.append(f"Repository context {s['path']}:{s['start_line']}-{s['end_line']}\n{s['text']}")
    if previous is not None:
        parts += ["Previous attempt:\n" + previous,
                  "Review the previous attempt and return a complete corrected replacement."]
        if feedback is not None:
            parts.append("Diagnostic: " + feedback)
    return "\n\n".join(parts)


def output_budget(target_length, cap):
    return min(cap, max(1024, ceil(1.5 * target_length) + 128))


def prepare(task, tokenizers, config, index):
    if set(tokenizers) != set(config["models"]):
        raise ValueError("both tokenizers required before selection")
    limits, budgets, reserves = {}, {}, {}
    for name, tok in tokenizers.items():
        length = len(tok.encode(task["source_before"], add_special_tokens=False))
        budget = output_budget(length, config["output_cap"])
        budgets[name] = budget
        limits[name] = min(config["input_limit"], config["context_window"] - budget)
        overhead = len(chat_ids(tok, prompt(task, [], "", ""))) - len(chat_ids(tok, prompt(task, [])))
        reserves[name] = budget + config["feedback_limit"] + max(0, overhead) + 16

    def measure(name, chunks):
        ids = chat_ids(tokenizers[name], prompt(task, list(map(asdict, chunks))))
        return len(ids) if len(ids) + reserves[name] <= limits[name] else -1

    contexts, match = match_contexts(task, tokenizers, config, measure)
    return dict(task={k: task[k] for k in ("spec", "source_before", "fingerprint", "granularity")},
                inputs=digest(task), config=digest(config), order=list(order(index)),
                contexts={k: list(map(asdict, v)) for k, v in contexts.items()},
                match=match, budgets=budgets, limits=limits, reserves=reserves,
                templates={k: digest(t.chat_template) for k, t in tokenizers.items()})


MESSAGES = {
    "syntax": "Invalid Python syntax or indentation.",
    "extraction": "Return only a single complete Python replacement without Markdown.",
    "incomplete": "The replacement omits a required definition. Restore the complete target.",
    "unchanged": "The replacement did not change the buggy target.",
    "assertion": "A designated regression assertion failed. Recheck behavior against the specification.",
    "collection": "The replacement prevented test collection. Check imports and public definitions."
}


def diagnostic(result, tokenizer, limit):
    kind = result["verdict"]
    message = MESSAGES[kind]
    line = result.get("line")
    if kind == "syntax" and type(line) is int and 0 < line <= 1000000:
        message += f" Module line {line}."
    if len(tokenizer.encode(message, add_special_tokens=False)) > limit:
        raise ValueError("diagnostic exceeds budget")
    return message


def extract(raw, source):
    match = re.fullmatch(r"\s*```(?:python|py)?[ \t]*\r?\n([\s\S]*?)\r?\n```\s*", raw, re.I)
    code = (match.group(1) if match else raw).strip("\r\n")
    if not code.strip() or any(line.strip().startswith("```") for line in code.splitlines()):
        return code, "extraction", "unknown"
    def names(value):
        return {(type(n).__name__, n.name) for n in ast.parse(value).body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    try:
        missing = names(source) - names(code)
    except SyntaxError:
        return code, "fenced" if match else "plain", "needs_module"
    return code, "fenced" if match else "plain", "missing_definition" if missing else "structure_only"


def branches(result, config, key):
    if result["verdict"] not in MESSAGES:
        return []
    names = ["feedback", "neutral"] if config["neutral_control"] else ["feedback"]
    random.Random(str(config["seed"]) + key).shuffle(names)
    return names


def generate(plan, model, name, arm, config, folder, branch="first", parent=None, result=None):
    task = plan["task"]
    tok = model.tokenizer
    if (digest(config) != plan["config"] or digest(tok.chat_template) != plan["templates"][name]
            or model.spec != config["models"][name]):
        raise ValueError("model, template or configuration drift")
    first = branch == "first"
    if first != (parent is None and result is None):
        raise ValueError("invalid parent")
    if not first:
        if (not parent or not result or parent["branch"] != "first" or parent["arm"] != arm
                or parent["model"] != name or parent["plan"] != digest(plan)
                or result["attempt"] != digest(parent) or branch not in branches(result, config, parent["key"])):
            raise ValueError("revision must descend from the same failed first attempt")
    feedback = diagnostic(result, tok, config["feedback_limit"]) if branch == "feedback" else None
    text = prompt(task, plan["contexts"][arm], None if first else parent["code"], feedback)
    ids = chat_ids(tok, text)
    if len(ids) > plan["limits"][name]:
        raise ValueError("rendered prompt exceeds budget; no truncation permitted")
    key = digest([plan, name, arm, branch, digest(parent), feedback, ids])
    path = Path(folder) / f"{branch}.json"
    if path.exists():
        saved = load(path)
        if saved["key"] != key:
            raise ValueError("attempt identity changed")
        return saved
    cap = plan["budgets"][name]
    raw, usage = model.generate_ids(ids, cap)
    code, extraction, completeness = extract(raw, task["source_before"])
    attempt = dict(key=key, plan=digest(plan), model=name, arm=arm, branch=branch,
                   parent=None if first else digest(parent), feedback=feedback,
                   feedback_type=result["verdict"] if feedback else None,
                   prompt=text, input_ids=ids, input_tokens=len(ids), cap=cap,
                   raw=raw, code=code, extraction=extraction, completeness=completeness,
                   review_cap=usage["cap_hit"], usage=usage)
    save(path, attempt)
    return attempt
