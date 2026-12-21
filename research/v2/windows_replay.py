"""Windows entry point for private, sequential v1 replay. No uploads."""
from collections import defaultdict
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = Path.home() / "Downloads/goldset-final-run-records.zip"


def validate(log):
    controls = defaultdict(set)
    results = set()
    with log.open(encoding="utf8") as stream:
        for line in stream:
            parts = line.strip().split()
            if len(parts) < 3:
                continue
            if parts[0] == "CONTROL":
                _, fp, label, verdict, payload = line.strip().split(" ", 4)
                e = json.loads(payload)
                if label in controls[fp]:
                    raise ValueError("duplicate report")
                controls[fp].add(label)
                if verdict == "pass" and (not e["calls"] or e["disk"] != e["loads"][0][2]):
                    raise ValueError("inconsistent evidence")
                for arm in ("retrieval", "no_retrieval"):
                    if label == arm+"1" and verdict != "pass" or label == arm+"2":
                        results.add((fp, arm))
            elif parts[2] == "unchanged":
                results.add(tuple(parts[:2]))
    complete = sum({"buggy1","buggy2","developer1","developer2"} <= s for s in controls.values())
    print(f"Control pairs: {complete}/28. Candidate records: {len(results)}/56.")
    return complete == 28 and len(results) == 56


def main():
    os.chdir(ROOT)
    if not ARCHIVE.is_file():
        raise FileNotFoundError(ARCHIVE)
    cli = Path.home() / "AppData/Local/Programs/DockerDesktop/resources/bin"
    os.environ["PATH"] = str(cli) + os.pathsep + os.environ["PATH"]
    for name in ("git", "docker"):
        if not shutil.which(name):
            raise RuntimeError(name + " is missing from PATH")
    os.environ.pop("DOCKER_HOST", None)
    os.environ["DOCKER_CONTEXT"] = "desktop-linux"
    endpoint = subprocess.check_output(["docker","context","inspect","desktop-linux",
        "--format","{{.Endpoints.docker.Host}}"], text=True).strip()
    if endpoint != "npipe:////./pipe/dockerDesktopLinuxEngine":
        raise RuntimeError("Expected the local Docker Desktop Linux engine")
    if subprocess.check_output(["docker","info","--format","{{.OSType}}"], text=True).strip() != "linux":
        raise RuntimeError("Start the Docker Desktop Linux engine")
    os.environ.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="2",
                      GIT_CONFIG_KEY_0="core.autocrlf", GIT_CONFIG_VALUE_0="false",
                      GIT_CONFIG_KEY_1="core.longpaths", GIT_CONFIG_VALUE_1="true",
                      PYTHONUTF8="1")
    subprocess.run(["git","ls-remote","https://github.com/bastikr/boolean.py.git","HEAD"],
                   timeout=35, check=True)
    out = ROOT.parent / "private-phase1"
    out.mkdir(exist_ok=True)
    log = out / datetime.now().strftime("replay-%Y%m%d-%H%M%S.log")
    print("Private log:", log, flush=True)
    with log.open("x", encoding="utf8") as stream:
        with subprocess.Popen([sys.executable,"-u",str(HERE/"private_replay.py"),str(ARCHIVE)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                encoding="utf8", errors="replace") as proc:
            for line in proc.stdout:
                stream.write(line)
                stream.flush()
                print(line.split(" {",1)[0].strip(), flush=True)
    if proc.returncode or not validate(log):
        raise SystemExit("Incomplete replay. Retain the private log for diagnosis.")
    print("Evidence collected. Review verdicts before scoring.")


if __name__ == "__main__":
    main()
