"""Validate locally downloaded smoke envelopes and print only aggregate fields."""
import json
import sys
from pathlib import Path
from math import isfinite

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"src"))
from bugfix_agent.model import generation_stats
from bugfix_agent.v2 import digest, load


def checked(path):
    config = json.loads((HERE.parents[1]/"configs/v2.yaml").read_text())
    data = load(path)
    names = [k for k, model in config["models"].items() if data["model"] == model]
    if len(names)!=1 or data["config"] != digest(config) or data["output_digest"] == digest(""):
        raise ValueError("wrong model/config or empty output")
    usage = data["usage"]
    if usage["packages"] != config["packages"] or data["model"]["eos_id"] not in usage["stop_ids"]:
        raise ValueError("package or stop configuration mismatch")
    derived = generation_stats(usage["output_ids"], usage["stop_ids"], 128)
    if any(usage[k]!=v for k,v in derived.items()):
        raise ValueError("inconsistent generation evidence")
    if any(not isfinite(x) or x<=0 for x in (usage["peak_bytes"], usage["generation_seconds"],
                                            usage["load_seconds"], data["input_tokens"])):
        raise ValueError("bad timing, token or memory measurement")
    return dict(model=names[0], revision=data["revision"], input_tokens=data["input_tokens"],
                gpu=usage["gpu"], peak_bytes=usage["peak_bytes"],
                generation_seconds=usage["generation_seconds"], load_seconds=usage["load_seconds"],
                output_digest=data["output_digest"], **derived)


if __name__ == "__main__":
    print(json.dumps([checked(Path(p)) for p in sys.argv[1:]],indent=2))
