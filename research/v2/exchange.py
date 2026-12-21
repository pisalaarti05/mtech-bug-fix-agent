"""Allow-listed JSON transport between an isolated evaluator and one model session."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from bugfix_agent.v2 import digest, load, save


def exchange(folder, model, file, direction):
    plan = load(folder/"plan.json")
    allowed = {"plan.json"}
    for arm in "ABC":
        allowed.add(f"{model}/{arm}/schedule.json")
        for label in ("first","feedback","neutral"):
            allowed.add(f"{model}/{arm}/{label}.json")
            allowed.add(f"{model}/{arm}/{label}.result.json")
    if direction == "export":
        bundle = {}
        for rel in sorted(allowed):
            if (folder/rel).is_file():
                data = load(folder/rel)
                bundle[rel] = dict(data=data, checksum=digest(data))
        with file.open("x",encoding="utf8") as out:
            json.dump(bundle,out)
        return
    bundle = json.loads(file.read_text(encoding="utf8"))
    if not set(bundle) <= allowed or bundle.get("plan.json",{}).get("data") != plan:
        raise ValueError("wrong model, path or task")
    for rel, item in bundle.items():
        if digest(item["data"]) != item["checksum"]:
            raise ValueError("corrupt bundle")
        dest = folder/rel
        if dest.is_symlink() or not dest.resolve().is_relative_to(folder.resolve()):
            raise ValueError("invalid destination")
        if dest.exists():
            if load(dest) != item["data"]:
                raise ValueError("existing checkpoint differs")
        elif rel.endswith(".result.json"):
            raise ValueError("only the CPU evaluator may create verdicts")
    for rel, item in bundle.items():
        if not (folder/rel).exists():
            save(folder/rel,item["data"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("direction", choices=["import","export"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("model", choices=["qwen","deepseek"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    exchange(args.folder, args.model, args.file, args.direction)
