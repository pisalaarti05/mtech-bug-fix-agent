"""Small dependency-free BM25 retriever for Python source files."""
from __future__ import annotations
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|\d+")
SKIP_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "build", "dist", "node_modules",
    "site-packages", "test", "tests", "testing", "docs", "doc", "examples",
    "example", ".snippets",
}

def _tokens(text: str) -> list[str]:
    normalized = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return [part.lower() for token in TOKEN_RE.findall(normalized) for part in token.split("_") if part]

@dataclass(frozen=True)
class CodeChunk:
    path: str
    start_line: int
    end_line: int
    text: str
    @property
    def tokens(self) -> list[str]:
        return _tokens(self.text)

def collect_chunks(root: Path, chunk_lines: int = 80, overlap: int = 12) -> list[CodeChunk]:
    """Read Python files into stable, line-addressable chunks."""
    if chunk_lines < 1 or overlap < 0 or overlap >= chunk_lines:
        raise ValueError("Require chunk_lines > overlap >= 0.")
    chunks: list[CodeChunk] = []
    for path in sorted(root.rglob("*.py")):
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            continue
        relative = path.relative_to(root)
        if any(part.lower() in SKIP_DIRS for part in relative.parts):
            continue
        filename = path.name.lower()
        if filename.startswith("test_") or filename.endswith("_test.py"):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        step = chunk_lines - overlap
        for start in range(0, len(lines), step):
            end = min(start + chunk_lines, len(lines))
            content = "\n".join(lines[start:end]).strip()
            if content:
                chunks.append(CodeChunk(relative.as_posix(), start + 1, end, content))
            if end == len(lines):
                break
    return chunks

def retrieve(query: str, chunks: list[CodeChunk], limit: int = 6) -> list[tuple[CodeChunk, float]]:
    """Rank chunks with BM25; return score-descending results with stable ties."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    query_terms = _tokens(query)
    if not query_terms or not chunks:
        return []
    tokenized = [chunk.tokens for chunk in chunks]
    average_length = sum(map(len, tokenized)) / len(tokenized) or 1.0
    document_frequency: Counter[str] = Counter()
    for tokens in tokenized:
        document_frequency.update(set(tokens))
    total = len(chunks)
    k1, b = 1.5, 0.75
    ranked: list[tuple[CodeChunk, float, int]] = []
    for index, (chunk, tokens) in enumerate(zip(chunks, tokenized)):
        counts = Counter(tokens)
        score = 0.0
        for term in query_terms:
            frequency = counts[term]
            if not frequency:
                continue
            inverse_frequency = math.log(1 + (total - document_frequency[term] + 0.5) / (document_frequency[term] + 0.5))
            denominator = frequency + k1 * (1 - b + b * len(tokens) / average_length)
            score += inverse_frequency * frequency * (k1 + 1) / denominator
        if score > 0:
            ranked.append((chunk, score, index))
    ranked.sort(key=lambda item: (-item[1], item[0].path, item[0].start_line, item[2]))
    return [(chunk, score) for chunk, score, _ in ranked[:limit]]


def eligible_chunks(root, target, test_file):
    """Use only ordinary buggy source, never links, fixtures or held-out files."""
    blocked = {"test", "tests", "testing", "fixtures", "docs", "doc", "examples",
               "reference", "references", "patches", "solutions", "goldset", "benchmarks"}
    paths = {Path(target).as_posix().lower(), Path(test_file).as_posix().lower()}
    def allowed(chunk):
        p = Path(chunk.path.lower())
        return (p.as_posix() not in paths and not blocked.intersection(p.parts)
                and not p.stem.startswith(("test", "conftest", "reference", "solution"))
                and not p.stem.endswith(("_test", "_tests", "_fixture", "_fixed", "_reference"))
                and not any(part.startswith(".") for part in p.parts))
    return [c for c in collect_chunks(root) if allowed(c)]


def match_contexts(task, tokenizers, config, measure):
    """Choose the same B/C snippets across models. Measure complete chat deltas."""
    import random
    chunks = [CodeChunk(**item) for item in task["chunks"]]
    query = task["spec"] + "\n" + task["source_before"]
    ranked = retrieve(query, chunks, limit=max(1, len(chunks)))
    models = sorted(tokenizers)
    base = {m: measure(m, []) for m in models}
    if min(base.values()) < 0:
        raise ValueError("mandatory target or revision reserve exceeds budget")
    chosen, scores = [], []
    for c, score in ranked:
        if any(x.path == c.path for x in chosen):
            continue
        if all(measure(m, chosen+[c]) >= 0 for m in models):
            chosen.append(c)
            scores.append(score)
        if len(chosen) == 3:
            break
    if not chosen:
        raise ValueError("no fitting positive BM25 context")
    pool = [c for c in chunks if all(c.path != b.path for b in chosen)]
    if len({c.path for c in pool}) < len(chosen):
        raise ValueError("too few independent context files")
    goal = {m: measure(m, chosen)-base[m] for m in models}
    if min(goal.values()) <= 0:
        raise ValueError("invalid formatted token delta")
    rng = random.Random(f"{config['seed']}:{task['fingerprint']}")
    best = None
    for trial in range(1, config["random_trials"]+1):
        sample = rng.sample(pool, len(chosen))
        if len({x.path for x in sample}) != len(chosen):
            continue
        delta = {m: measure(m, sample)-base[m] for m in models}
        deviation = {m: (delta[m]-goal[m])/goal[m] for m in models}
        error = max(map(abs, deviation.values()))
        best = error if best is None else min(error, best)
        if error <= config["tolerance"]:
            return {"A": [], "B": chosen, "C": sample}, dict(
                baseline=base, bm25=goal, random=delta, deviation=deviation, trial=trial, scores=scores)
    raise ValueError(f"no joint length match after {config['random_trials']} trials; best={best}")

