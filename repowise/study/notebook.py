"""Build a self-contained student notebook without answers or tests."""

import ast
import json
from study.paired import ROOT, BATCH, REMOTE, tasks, check


def build():
    nb = json.loads((ROOT.parent / "RepoWise_Colab.ipynb").read_text(encoding="utf8"))
    cells = nb["cells"]

    def get(i):
        return "".join(cells[i]["source"])

    def put(i, s):
        cells[i]["source"] = s.splitlines(keepends=True)
        if i % 2:
            ast.parse(s)
            cells[i].update(execution_count=None, outputs=[])

    put(
        0,
        "## 1. RepoWise AI | 70-case study\nChoose a free T4 GPU. Stop if payment is requested. Run the six code cells in order. Never execute model responses.",
    )
    put(
        2,
        "## 2. Verify the frozen inputs\nLeave RESUME false for a new run. After disconnection set it to True and upload your latest study checkpoint only. No Drive, repository or credentials are needed.",
    )
    prefix = get(3).split("tasks =")[0]
    payload = json.dumps(tasks(), ensure_ascii=True, indent=1)
    put(
        3,
        prefix
        + "tasks = "
        + payload
        + "\n"
        + f"""
batch = "{BATCH}"
assert len(tasks) == 70 and sha([{{k:v for k,v in t.items() if k!='request_sha256'}} for t in tasks]) == batch
assert all(sha({{k:v for k,v in t.items() if k!='request_sha256'}})==t['request_sha256'] for t in tasks)
print(len(tasks),batch)
saved=[]
if RESUME:
    upload=files.upload()
    assert len(upload)==1
    saved=[json.loads(line) for line in next(iter(upload.values())).splitlines()]
    assert 0<len(saved)<=70 and [r['case_id'] for r in saved]==[t['case_id'] for t in tasks[:len(saved)]]
""",
    )
    code = (
        get(5)
        .replace("model_id = ", "setup_start=time.perf_counter()\nmodel_id = ")
        .replace("from huggingface_hub import model_info", "")
        .replace(
            'saved[0]["revision"] if saved else model_info(model_id, token=False).sha',
            repr(REMOTE),
        )
    )
    put(
        5,
        code
        + """
manifest["setup_seconds"]=time.perf_counter()-setup_start
manifest["resumed_rows"]=len(saved)
torch.manual_seed(42)
def checked_prompt(t):
    chat=[dict(role="system",content=t["system"]),dict(role="user",content=t["prompt"])]
    text=tok.apply_chat_template(chat,tokenize=False,add_generation_prompt=True)
    expected="<|im_start|>system\\n"+t["system"]+"<|im_end|>\\n<|im_start|>user\\n"+t["prompt"]+"<|im_end|>\\n<|im_start|>assistant\\n"
    assert text==expected, "Chat template changed"
    return len(tok(text, add_special_tokens=False).input_ids)
counts=[checked_prompt(t) for t in tasks]
assert max(counts)+256<=2048
print("Prompt tokens",min(counts),max(counts))
""",
    )
    put(
        6,
        "## 4. Start or restore\nCheck the case ID and stop status. Save your first checkpoint. A token limit is a recorded outcome. Do not retry it.",
    )
    code = (
        get(7)
        .split("run(tasks[0])")[0]
        .replace(
            'print(k, done[k]["stop"], done[k]["raw"])', 'print(k, done[k]["stop"])'
        )
        .replace(
            "seconds=seconds,",
            'seconds=seconds, gpu=manifest["gpu"], versions=manifest["versions"],',
        )
        .replace(
            "int(y[-1]) in tok.all_special_ids",
            'int(y[-1]) in (tok.eos_token_id, tok.convert_tokens_to_ids("<|endoftext|>"))',
        )
    )
    put(
        7,
        code
        + """
if not done:
    run(tasks[0])
    save("study-checkpoint-1.jsonl")
else:
    print("Restored",len(done))
""",
    )
    put(
        8,
        "## 5. Complete the batch\nAllow multiple downloads. A checkpoint is saved every ten cases. If downloads are blocked, use the Files pane. Keep the latest checkpoint.",
    )
    put(
        9,
        """for t in tasks:
    if t["case_id"] in done:
        continue
    run(t)
    if len(done)%10==0:
        save(f"study-checkpoint-{len(done)}.jsonl")
assert len(done)==70
""",
    )
    put(
        10,
        "## 6. Export both files\nKeep repowise70-results.jsonl and repowise70-manifest.json. Confirm both before disconnecting and deleting the runtime.",
    )
    put(11, get(11).replace("repowise-", "repowise70-"))
    for c in cells:
        if c["cell_type"] == "code":
            ast.parse("".join(c["source"]))
            check(not c["outputs"], "embedded output")
    return json.dumps(nb, indent=1, ensure_ascii=True) + "\n"


if __name__ == "__main__":
    (ROOT / "RepoWise70.ipynb").write_bytes(build().encode())
