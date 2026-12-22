"""Read pinned public archives as data only. Never import repository code."""

import hashlib
import json
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path
from src.repowise.scan import scan, LIMIT

HERE = Path(__file__).resolve().parent


def blob(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def review(row, archive, root):
    prefix = row["repo"].split("/")[1] + "-" + row["parent"] + "/"
    if sum(f.file_size for f in archive.infolist()) > 150_000_000:
        raise ValueError("Archive too large")
    for name, key in [("LICENSE", "license_blob"), (row["path"], "blob")]:
        if blob(archive.read(prefix + name)) != row[key]:
            raise ValueError("Source or license mismatch")
    excluded = []
    for item in archive.infolist():
        if not item.filename.endswith(".py"):
            continue
        name = item.filename.removeprefix(prefix)
        dest = (root / name).resolve()
        if (
            name == item.filename
            or not dest.is_relative_to(root)
            or ":" in name
            or "\\" in name
            or dest.exists()
            or any(Path(part).is_reserved() for part in name.split("/"))
        ):
            raise ValueError("Unexpected archive path")
        if item.file_size > LIMIT or (item.external_attr >> 16) & 0o170000 == 0o120000:
            excluded.append(name)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(archive.read(item))
    start = time.perf_counter()
    report = scan(root)
    return dict(
        repo=row["repo"],
        parent=row["parent"],
        excluded=excluded,
        seconds=round(time.perf_counter() - start, 4),
        report=report,
    )


def main():
    out = HERE.parent.parent / "phase6-review"
    out.mkdir(exist_ok=True)
    for row in json.loads((HERE / "study/public-sample.json").read_text("utf8")):
        url = "https://codeload.github.com/{}/zip/{}".format(row["repo"], row["parent"])
        print("Scanning", row["repo"], flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.zip"
            urllib.request.urlretrieve(url, path)
            with zipfile.ZipFile(path) as archive:
                result = review(row, archive, (Path(tmp) / "src").resolve())
            print(result["report"]["summary"])
            (out / (row["parent"] + ".json")).write_text(json.dumps(result), "utf8")
    print("Five reports saved in", out)


if __name__ == "__main__":
    main()
