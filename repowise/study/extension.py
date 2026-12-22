"""DeepSeek study entry points. Colab cells run only in the student's session."""

import ast
import inspect
import json
import sys
from pathlib import Path

from study.notebook import build
from study.import_gpu import verify
from study.paired import BATCH, CLI, DEEP_LOCAL, LOCAL, check, digest, read
from study.paired import DEEP_MODEL, DEEP_REV, ROOT, MODEL, REMOTE, deep_render, local
from study.inspect_outputs import summarize


def notebook():
    nb = json.loads(build())
    cells = nb["cells"]

    def replace(i, text):
        cells[i]["source"] = text.splitlines(keepends=True)

    def get(i):
        return "".join(cells[i]["source"])

    for i in range(len(cells)):
        replace(
            i,
            get(i)
            .replace("repowise70-", "deepseek70-")
            .replace("study-checkpoint-", "deepseek-checkpoint-"),
        )
    replace(0, get(0).replace("70-case study", "DeepSeek-Coder 6.7B | 70 cases"))
    replace(
        4,
        "## 3. Load DeepSeek-Coder 6.7B Instruct\nCheck the pinned revision, NF4 settings and all prompt lengths. Stop on any error.",
    )
    code = (
        get(5)
        .split("def checked_prompt")[0]
        .replace(MODEL, DEEP_MODEL)
        .replace(REMOTE, DEEP_REV)
    )
    replace(
        5,
        code
        + inspect.getsource(deep_render)
        + """
assert tok.bos_token_id is not None and tok.eos_token_id is not None
def encode(t):
    return tok(tok.bos_token+deep_render(t),add_special_tokens=False,return_tensors="pt")
counts=[encode(t).input_ids.shape[1] for t in tasks]
assert max(counts)+256<=2048
assert tok.convert_tokens_to_ids("<|EOT|>")==tok.eos_token_id
print("Prompt tokens",min(counts),max(counts))
""",
    )
    code = get(7)
    code = (
        code[: code.index("        chat = [")]
        + '        x = encode(t).to("cuda")\n'
        + code[code.index("        n = x.input_ids") :]
    )
    code = code.replace(
        'int(y[-1]) in (tok.eos_token_id, tok.convert_tokens_to_ids("<|endoftext|>"))',
        "int(y[-1]) == tok.eos_token_id",
    ).replace(
        "pad_token_id=tok.eos_token_id",
        "eos_token_id=tok.eos_token_id, pad_token_id=tok.eos_token_id",
    )
    replace(7, code)
    for i in range(1, 12, 2):
        ast.parse(get(i))
    return json.dumps(nb, indent=1, ensure_ascii=True) + "\n"


def local_report(folder):
    mode = folder.name
    check(mode in ("deep", "deep-schema", "qwen-schema"), "unknown configuration")
    deep = mode.startswith("deep")
    constrained = mode.endswith("schema")
    model = (
        "deepseek-coder-1.3b-instruct.Q4_K_M.gguf"
        if deep
        else "qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
    )
    revision = DEEP_LOCAL if deep else LOCAL
    name = model + ("#schema-v1" if constrained else "")
    path = folder / "local.jsonl"
    meta = json.loads((folder / "local-manifest.json").read_bytes())
    rows = read(path, name, revision)
    expected = dict(
        batch=BATCH,
        revision=revision,
        cli=CLI,
        results_sha256=digest(path),
        prompt_tokens=[r["prompt_tokens"] for r in rows],
        seconds_scope="process including load",
        max_new_tokens=256,
        format="schema-v1" if constrained else "unconstrained",
        temperature=0,
        seed=42,
    )
    check(meta == expected, "local manifest mismatch")
    return summarize(rows)


def main(mode, *paths):
    if mode == "build":
        (ROOT / "DeepSeek70.ipynb").write_bytes(notebook().encode())
    elif mode == "import":
        rows = verify(*map(Path, paths), model=DEEP_MODEL, revision=DEEP_REV)
        print(json.dumps(summarize(rows), indent=2))
    elif mode == "report":
        print(json.dumps(local_report(Path(paths[0])), indent=2))
    elif mode in ("deep", "deep-schema", "qwen-schema"):
        exe, weights, out = map(Path, paths)
        local(
            exe,
            weights,
            out / mode,
            deep=mode.startswith("deep"),
            structured=mode.endswith("schema"),
        )
    else:
        raise ValueError("unknown experiment")


if __name__ == "__main__":
    main(*sys.argv[1:])
