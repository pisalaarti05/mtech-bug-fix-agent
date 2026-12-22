"""Single source of counts for the desktop, SQLite and redacted PDF."""

import collections
from contextlib import closing
import json
import sqlite3
import subprocess
import sys
from pathlib import Path


def summary(report, reviews):
    hits = [h for f in report["files"] for h in f["findings"]]
    considered = {
        p["target"]["path"] for p, r in reviews if r["status"] in {"preview", "abstain"}
    }
    return dict(
        **report["summary"],
        rules=dict(collections.Counter(h["rule"] for h in hits)),
        bugs=sum(h["category"] == "potential_bug" for h in hits),
        attempted=len(reviews),
        previews=sum(r["status"] == "preview" for p, r in reviews),
        copies=sum("validation" in r for p, r in reviews),
        passed=sum(
            r.get("validation", {}).get("python_tests", {}).get("status") == "passed"
            for p, r in reviews
        ),
        untouched=report["summary"]["scanned"] - len(considered),
        ruff=report["ruff"],
    )


def remember(db, s):
    db.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db)) as c, c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS audits (stamp DEFAULT CURRENT_TIMESTAMP, counts TEXT)"
        )
        c.execute("INSERT INTO audits(counts) VALUES (?)", (json.dumps(s),))
        c.execute(
            "DELETE FROM audits WHERE rowid NOT IN (SELECT rowid FROM audits ORDER BY rowid DESC LIMIT 20)"
        )
        return c.execute(
            "SELECT stamp,counts FROM audits ORDER BY rowid DESC"
        ).fetchall()


def export(path, s):
    from importlib.util import find_spec

    runtime = (
        Path(sys.executable)
        if find_spec("reportlab")
        else Path.home()
        / ".cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
    )
    pdf = subprocess.run(
        [runtime, "-I", "-B", Path(__file__).resolve()],
        input=json.dumps(s).encode(),
        capture_output=True,
        timeout=30,
        check=True,
    ).stdout
    if not pdf.startswith(b"%PDF"):
        raise ValueError("PDF renderer unavailable")
    with path.open("xb") as out:
        out.write(pdf)


def draw(s, stream):
    from reportlab.pdfgen.canvas import Canvas
    from datetime import datetime

    c = Canvas(stream, pagesize=(595, 842))
    c.setTitle("RepoWise AI | Python audit")
    navy, teal, gray = "#10283F", "#007763", "#506477"

    def label(x, y, t, size=11, color=navy, bold=False):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, str(t))

    c.setFillColor(navy)
    c.rect(0, 704, 595, 138, fill=1, stroke=0)
    label(40, 799, "REPOWISE   /   AI", 12, "#67E5CB", True)
    label(40, 748, "Python repository audit", 26, "white", True)
    label(405, 799, datetime.now().strftime("%d %b %Y   %H:%M"), 10, "white")
    for n, (key, title) in enumerate(
        [
            ("scanned", "Files scanned"),
            ("functions", "Functions"),
            ("findings", "Ruff findings"),
            ("errors", "Scan errors"),
        ]
    ):
        x = 40 + 132 * n
        label(x, 648, s[key], 24, teal, True)
        label(x, 628, title, 10, gray)
    label(40, 579, "Static analysis", 16, navy, True)
    label(
        40,
        553,
        f"Ruff {s['ruff']}   /   Potential bugs  {s['bugs']}   /   Maintenance  {s['findings'] - s['bugs']}   /   Skipped entries  {s['skipped']}",
    )
    top = max(s["rules"].values(), default=1)
    for i, (rule, count) in enumerate(sorted(s["rules"].items(), key=lambda x: -x[1])):
        y = 521 - 20 * i
        label(40, y, rule, 10, gray, True)
        c.setFillColor("#DDEDEB")
        c.rect(106, y, 376, 8, fill=1, stroke=0)
        c.setFillColor(teal)
        c.rect(106, y, 376 * count / top, 8, fill=1, stroke=0)
        label(504, y, count, 10)
    if not s["rules"]:
        label(
            40,
            510,
            "No selected rule triggered. Logic errors can still exist.",
            11,
            gray,
        )
    offset = min(130, 20 * (11 - len(s["rules"])))
    label(40, 265 + offset, "AI coverage", 16, navy, True)
    label(
        40,
        235 + offset,
        f"Requests  {s['attempted']}   /   Previews  {s['previews']}   /   Files without a usable response  {s['untouched']}",
    )
    label(
        40,
        210 + offset,
        "AI reviews individual functions. A response does not cover the entire file.",
        10,
        gray,
    )
    c.setFillColor("#ECF5F4")
    if offset >= 120:
        available = s["scanned"] - s["untouched"]
        c.rect(40, 305, 510, 9, fill=1, stroke=0)
        c.setFillColor(teal)
        if available:
            c.rect(40, 305, 510 * available / s["scanned"], 9, fill=1, stroke=0)
        label(
            40,
            280,
            f"{available} of {s['scanned']} files with at least one usable response",
            10,
            gray,
        )
        c.setFillColor("#ECF5F4")
    c.rect(40, 94, 515, 80, stroke=0, fill=1)
    label(
        55,
        148,
        f"Copy checks  {s.get('copies', 0)}   /   Isolated Python test suites passed  {s.get('passed', 0)}",
        11,
        teal,
        True,
    )
    label(
        55,
        125,
        "Original files are unchanged. Arithmetic checks alone do not verify Python repairs.",
        10,
    )
    label(
        40, 45, "Local audit   /   Source code, filenames and prompts omitted", 9, gray
    )
    c.save()


if __name__ == "__main__":
    draw(json.load(sys.stdin), sys.stdout.buffer)
