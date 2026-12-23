import difflib
import json
import os
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog
from .scan import scan
from .context import packet
from .providers import review
from .agents import review_team, TEAM_SYSTEM
from .reports import summary, remember, export
from .validation import prepare, trial
from . import exchange

BASE = Path(__file__).resolve().parents[2]
DEMO = BASE / "examples/shop"
ISSUE = "Order total must add the delivery fee to the price. For price 100 expected 140 but got 60. Identify the incorrect operator in order_total."
NAVY = "#10283f"
TEAL = "#007763"
BG = "#edf2f6"
GRAY = "#526678"


def label(parent, text, size=10, fg=NAVY, bold=False):
    return tk.Label(
        parent,
        text=text,
        font=("Segoe UI", size, "bold" if bold else "normal"),
        bg=parent["bg"],
        fg=fg,
        anchor="w",
    )


def button(parent, text, command, primary=False):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=("Segoe UI", 10, "bold"),
        padx=12,
        pady=6,
        bd=0,
        cursor="hand2",
        bg=TEAL if primary else "#e0eaf0",
        fg="white" if primary else NAVY,
    )


def box(parent, title):
    panel = tk.Frame(parent, bg="white", padx=12, pady=8)
    panel.pack(side="left", fill="both", expand=True, padx=3)
    label(panel, title, 10, TEAL, True).pack(fill="x")
    t = tk.Text(
        panel,
        width=1,
        height=2,
        wrap="word",
        bg="#f5f8fa",
        fg=NAVY,
        relief="flat",
        padx=10,
        pady=8,
        font=("Consolas", 10),
        state="disabled",
    )
    t.pack(fill="both", expand=True, pady=5)
    return t


def show(t, value):
    t.config(state="normal")
    t.delete("1.0", "end")
    t.insert("end", value)
    t.config(state="disabled")


class App(tk.Tk):
    def __init__(self, db=None):
        super().__init__()
        self.title("RepoWise AI   |   Repository review")
        self.geometry("1120x710")
        self.minsize(900, 600)
        self.configure(bg=BG)
        self.db = (
            db
            or Path(os.environ.get("LOCALAPPDATA", Path.home()))
            / "RepoWise"
            / "counts.sqlite"
        )
        self.events = queue.Queue()
        self.busy = False
        self.report = None
        self.reviews = []
        self.root = DEMO
        self.exe = BASE.parent.parent / "pilot-runtime/llama-completion.exe"
        self.model = Path.home() / "Downloads/qwen2.5-coder-1.5b-instruct-q4_k_m.gguf"
        self.issue = tk.StringVar(value=ISSUE)
        self.mode = tk.StringVar(value="Quick scan")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            rowheight=30,
            font=("Segoe UI", 10),
            background="white",
            foreground=NAVY,
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#e5edf3",
            foreground=NAVY,
        )
        style.map(
            "Treeview",
            background=[("selected", TEAL)],
            foreground=[("selected", "white")],
        )
        style.configure("TNotebook.Tab", padding=(12, 7), font=("Segoe UI", 10, "bold"))
        style.map(
            "TNotebook.Tab",
            background=[("selected", "white")],
            foreground=[("selected", TEAL)],
        )

        def row(bg=BG):
            f = tk.Frame(self, bg=bg, padx=18, pady=5)
            f.pack(fill="x")
            return f

        head = row(NAVY)
        label(head, "RepoWise AI", 18, "white", True).pack(side="left", pady=6)
        label(
            head, "   /   Your Repository. Your Model. Your Control.", 10, "#afc6d8"
        ).pack(side="left")
        label(head, "●   LOCAL    /    READ ONLY", 9, "#67e5cb", True).pack(
            side="right"
        )
        bar = row("white")
        button(bar, "Choose folder", self.choose).pack(side="left")
        self.location = label(bar, "", 10)
        self.location.pack(side="left", fill="x", expand=True, padx=8)
        button(bar, "Analyze repository", self.analyze, True).pack(side="right")
        ttk.Combobox(
            bar,
            textvariable=self.mode,
            state="readonly",
            width=20,
            values=["Quick scan", "Scan + local AI", "Scan + agent team"],
        ).pack(side="right", padx=8)
        bar = row("white")
        label(bar, "Issue", 10, GRAY, True).pack(side="left", padx=6)
        tk.Entry(
            bar, textvariable=self.issue, bg=BG, relief="flat", font=("Segoe UI", 10)
        ).pack(side="left", fill="x", expand=True, ipady=6, padx=6)
        button(bar, "Load example", lambda: self.select(DEMO)).pack(side="right")
        button(bar, "Runtime", lambda: self.select_file("exe")).pack(
            side="right", padx=4
        )
        button(bar, "GGUF model", lambda: self.select_file("model")).pack(side="right")
        self.model_info = label(row(), "", 9, GRAY)
        self.model_info.pack(fill="x")
        metrics = row()
        self.cards = []
        for i, title in enumerate(
            [
                "Files scanned",
                "Functions",
                "Ruff findings",
                "Scan errors",
                "No AI response¹",
            ]
        ):
            metrics.columnconfigure(i, weight=1, uniform="card")
            card = tk.Frame(metrics, bg="white", padx=12, pady=5)
            card.grid(row=0, column=i, sticky="ew", padx=3)
            label(card, title, 9, GRAY, True).pack(fill="x")
            val = label(card, "—", 18, TEAL, True)
            val.pack(fill="x")
            self.cards.append(val)
        bar = row()
        self.status = label(bar, "Ready", 10, GRAY)
        self.status.pack(side="left", fill="x", expand=True)
        for title, fn in [
            ("Export PDF", self.save),
            ("Cancel", self.cancel),
            ("Pause", self.pause),
        ]:
            b = button(bar, title, fn)
            b.pack(side="right", padx=3)
            if title == "Pause":
                self.pause_btn = b
        label(
            self,
            "¹ Files without a usable AI response. Only passing isolated Python tests count as verified for a fixture.",
            9,
            GRAY,
        ).pack(side="bottom", fill="x", padx=22, pady=5)
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=20)

        def tab(title):
            p = tk.Frame(self.tabs, bg="white")
            self.tabs.add(p, text=title)
            return p

        self.tables = []
        for title, cols in [
            ("Findings", ["Type", "Rule", "Location", "Message"]),
            ("File heatmap", ["Count", "Intensity", "Functions", "File"]),
        ]:
            page = tab(title)
            note = (
                "Double-click a function warning to review with local AI."
                if not self.tables
                else "Darker rows have more warnings. Double-click a file to filter findings."
            )
            label(page, note, 10, GRAY).pack(anchor="w", padx=10, pady=6)
            if not self.tables:
                button(page, "Clear file filter", lambda: self.populate()).pack(
                    side="bottom", anchor="e"
                )
            tree = ttk.Treeview(
                page, columns=cols, show="headings", selectmode="browse"
            )
            for col, width in zip(cols, [115, 115, 210, 425]):
                tree.heading(col, text=col)
                tree.column(col, width=width)
            scroll = ttk.Scrollbar(page, command=tree.yview)
            scroll.pack(side="right", fill="y")
            tree.config(yscrollcommand=scroll.set)
            tree.pack(fill="both", expand=True)
            self.tables.append(tree)
        self.tables[0].bind("<Double-1>", self.inspect)
        self.tables[1].bind("<Double-1>", self.filter)
        page = tab("AI review")
        self.explain = label(
            page, "Choose Scan + local AI or Scan + agent team to review an issue.", 10, NAVY, True
        )
        self.explain.config(wraplength=840, justify="left")
        self.explain.pack(fill="x", padx=14, pady=6)
        controls = tk.Frame(page, bg="white")
        controls.pack(fill="x", padx=12)
        self.approve = button(
            controls, "Approve copy check + rollback", self.check_copy, True
        )
        self.approve.pack(side="left")
        self.isolated = tk.BooleanVar(value=False)
        tk.Checkbutton(
            controls,
            text="Try Docker tests for approved shop fixture",
            variable=self.isolated,
            bg="white",
        ).pack(side="left", padx=6)
        self.outcome = label(page, "", 10, TEAL, True)
        self.outcome.pack(fill="x", padx=14)
        self.left = box(page, "Original")
        self.right = box(page, "Suggested   /   original protected")
        self.detail = box(
            tab("Evidence"), "Latest request and response   /   local only"
        )
        self.agent_trace = box(tab("Agent trace"), "Agent decisions / local / not test verification")
        self.scope = box(tab("Scope"), "Excluded entries and scan errors")
        self.history = box(tab("History"), "Recent scans   /   counts only, UTC")
        self.imports = []
        self.compare_page = tab("Compare")
        tools = tk.Frame(self.compare_page, bg="white")
        tools.pack(fill="x", padx=5, pady=5)
        for title, fn in [
            ("Switch GGUF", lambda: self.select_file("model")),
            ("Retry same input", self.retry),
            ("Export shop batch", self.export_batch),
            ("Import Colab", self.import_batch),
            ("Remote preview", self.preview_remote),
            ("Results", self.compare),
        ]:
            button(tools, title, fn, title == "Retry same input").pack(
                side="left", padx=3
            )
        self.compare_text = box(
            self.compare_page, "Same input only   /   Local runs and imported responses"
        )
        self.select(DEMO)
        self.timer = self.after(60, self.poll)
        self.protocol("WM_DELETE_WINDOW", self.close)

    def select_file(self, key):
        if self.busy:
            return
        f = filedialog.askopenfilename(
            title="Select trusted local file",
            filetypes=[
                ("Local file", "*.gguf" if key == "model" else "llama-completion.exe")
            ],
        )
        if f:
            setattr(self, key, Path(f))
            self.refresh()

    def refresh(self):
        self.location.config(
            text=("Example   /   " if self.root == DEMO else "") + str(self.root)[-52:]
        )
        self.model_info.config(
            text=f"Model   {self.model.name}    •    Runtime   {self.exe.name}    •    "
            + (
                "Available"
                if self.exe.is_file() and self.model.is_file()
                else "Select local files for AI"
            )
        )

    def choose(self):
        if not self.busy:
            f = filedialog.askdirectory(mustexist=True)
            if f:
                self.select(Path(f))

    def select(self, path):
        if self.busy:
            return
        self.root = path
        self.issue.set(ISSUE if path == DEMO else "")
        show(
            self.compare_text,
            "Run Scan + local AI first. Switch GGUF and retry to reuse the evidence without rescanning.",
        )
        self.refresh()
        self.report = None
        self.reviews = []
        self.approve.config(state="disabled")
        self.outcome.config(text="")
        for tree in self.tables:
            tree.delete(*tree.get_children())
        for card in self.cards:
            card.config(text="—")
        for t in [self.detail, self.left, self.right, self.scope, self.agent_trace]:
            show(t, "")
        self.explain.config(text="Choose Scan + local AI or Scan + agent team to review an issue.")
        self.status.config(text="Ready   /   Choose a scan mode")
        self.tabs.select(0)

    def pause(self):
        if self.busy and self.scanning:
            if self.gate.is_set():
                self.gate.clear()
                self.pause_btn.config(text="Resume")
                self.status.config(text="Pausing at the next entry")
            else:
                self.gate.set()
                self.pause_btn.config(text="Pause")

    def cancel(self):
        if self.busy:
            self.stop.set()
            self.gate.set()
            self.status.config(text="Cancelling after the current operation")

    def close(self):
        self.cancel()
        self.after_cancel(self.timer)
        self.destroy()

    def filter(self, event):
        i = self.tables[1].identify_row(event.y)
        if i:
            self.populate(self.paths[i])
            self.tabs.select(0)

    def inspect(self, event):
        i = self.tables[0].identify_row(event.y)
        if i and not self.busy and len(i) == 20:
            self.analyze(i)

    def retry(self):
        if self.busy or not self.reviews:
            return
        p, r = self.reviews[-1]
        try:
            exchange.same_input(self.root, p, r)
        except (ValueError, OSError):
            self.status.config(text="Evidence changed. Run a new scan.")
            return
        self.analyze(reuse=p, team_override=r.get("mode") == "multi-agent")

    def compare(self):
        if not self.reviews:
            return
        p = self.reviews[-1][0]
        rows = exchange.comparison(p, self.reviews, self.imports)
        lines = [
            f"{p['target']['path']}   /   {p['target']['name']}   /   {exchange.checksum(p)[:16]}",
            p["issue"],
        ]
        lines.append("\nModel runs   /   imported timings exclude model loading")
        for r in rows:
            lines.append(
                f"{r['source']}   |   {r['model']}   |   {r['seconds']:.3f} s   |   {r['status']}"
            )
        for r in rows:
            lines.append(
                f"\n{r['model']}   /   {r.get('model_digest', r.get('revision', ''))[:12]}"
            )
            lines.append(
                {
                    "invalid": "Malformed answer or invalid Python.",
                    "rejected": "No eligible changed function or source scope changed.",
                    "abstain": "No edit proposed. Check the explanation.",
                    "preview": "Proposed edit. See Evidence for any separate checks.",
                }.get(r["status"], r["status"])
            )
            lines.append(r.get("raw") or r.get("error", "No output"))
        show(self.compare_text, "\n".join(lines))

    def export_batch(self):
        name = filedialog.asksaveasfilename(
            initialfile="colab-input.json", defaultextension=".json"
        )
        if not name:
            return
        try:
            path = Path(name).resolve()
            if (
                path.is_relative_to(self.root.resolve())
                or path.suffix.lower() != ".json"
            ):
                raise ValueError
            exchange.export(path)
            self.status.config(
                text="Three approved example inputs exported. No upload."
            )
        except (OSError, ValueError):
            self.status.config(text="Use a new JSON file outside the selected project.")

    def import_batch(self):
        name = filedialog.askopenfilename(filetypes=[("Colab results", "*.jsonl")])
        if not name:
            return
        try:
            manifest = filedialog.askopenfilename(
                title="Select the matching repowise-manifest.json",
                initialdir=str(Path(name).parent),
                filetypes=[("Colab manifest", "*.json")],
            )
            if not manifest:
                return
            rows = exchange.load_results(Path(name), Path(manifest))
            seen = {r["result_id"] for r in self.imports}
            if any(row["result_id"] in seen for row in rows):
                raise ValueError
            self.imports.extend(rows)
            self.compare()
            self.status.config(
                text="Three recorded results loaded. Only exact input matches appear."
            )
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            RecursionError,
            OverflowError,
        ):
            self.status.config(
                text="Rejected duplicate, incomplete or mismatched Colab data."
            )

    def preview_remote(self):
        if not self.reviews:
            return
        try:
            task = exchange.approved_task(self.reviews[-1][0])
            show(
                self.compare_text,
                "REMOTE PREVIEW ONLY   /   No live connection   /   Budget $0\n\n"
                + task["system"]
                + "\n\n"
                + task["prompt"]
                + "\n\nNo credentials read or requests sent. Retry uses local GGUF only.",
            )
        except ValueError:
            show(
                self.compare_text,
                "Remote access blocked. Only fixed development examples are eligible.",
            )

    def analyze(self, finding=None, reuse=None, team_override=None):
        if self.busy:
            return
        team = self.mode.get() == "Scan + agent team" if team_override is None else team_override
        use_ai = bool(reuse or finding) or team or self.mode.get() == "Scan + local AI"
        issue = reuse["issue"] if reuse else self.issue.get().strip()
        if use_ai and (
            not self.model.is_file()
            or not self.exe.is_file()
            or not (issue or finding or reuse)
        ):
            self.status.config(text="Select a runtime, GGUF and issue for AI")
            return
        if not finding and not reuse:
            self.select(self.root)
            self.issue.set(issue)
        self.busy = True
        self.scanning = not (finding or reuse)
        self.stop = threading.Event()
        self.gate = threading.Event()
        self.gate.set()
        self.status.config(text="Starting review…")

        def progress(n, path):
            self.gate.wait()
            if self.stop.is_set():
                raise InterruptedError
            self.events.put(("progress", f"Scanned {n}   /   {path[-50:]}"))

        def work():
            try:
                report = self.report if finding or reuse else scan(self.root, progress)
                if self.stop.is_set():
                    return
                if not finding and not reuse:
                    self.events.put(("report", report))
                if use_ai:
                    self.gate.wait()
                    if self.stop.is_set():
                        return
                    self.events.put(("ai", None))
                    p = reuse or packet(self.root, report, issue, finding, extended=team)
                    if self.stop.is_set():
                        return
                    if team:
                        r = review_team(p, self.model, self.exe, cancelled=self.stop.is_set,
                                        progress=lambda stage: self.events.put(("agent", stage)))
                    else:
                        r = review(p, self.model, self.exe)
                    self.events.put(("answer", (p, r)))
                    if reuse:
                        self.events.put(("compare", None))
            except InterruptedError:
                pass
            except Exception as e:
                self.events.put(("error", str(e)[:90]))
            finally:
                self.events.put(("done", None))

        threading.Thread(target=work, daemon=True).start()

    def poll(self):
        try:
            for _ in range(250):
                kind, data = self.events.get_nowait()
                if kind == "validation":
                    self.checked(data)
                    continue
                if kind == "done":
                    self.busy = False
                    self.pause_btn.config(text="Pause")
                    if self.stop.is_set():
                        self.status.config(
                            text="Cancelled   /   completed scan retained if available"
                        )
                elif not self.stop.is_set():
                    if kind == "progress" and self.gate.is_set():
                        self.status.config(text=data)
                    if kind == "report":
                        self.report = data
                        self.populate()
                        self.metrics()
                        show(
                            self.scope,
                            json.dumps(
                                {k: data[k] for k in ("errors", "skipped")}, indent=2
                            ),
                        )
                        self.status.config(
                            text=f"Static scan complete   /   {data['summary']['skipped']} skipped"
                        )
                        if not data["summary"]["findings"]:
                            self.tabs.select(1)
                        try:
                            if self.db.resolve().is_relative_to(self.root.resolve()):
                                raise ValueError(
                                    "Selected project contains history storage"
                                )
                            rows = remember(self.db, summary(data, []))
                            show(
                                self.history,
                                "\n".join(
                                    f"{stamp}   {json.loads(s)['scanned']} files   {json.loads(s)['findings']} warnings"
                                    for stamp, s in rows
                                ),
                            )
                        except Exception:
                            show(self.history, "Local history unavailable")
                    if kind == "ai":
                        self.scanning = False
                        self.status.config(text="Reviewing one function locally…")
                    if kind == "agent":
                        self.status.config(text="Agent team: " + data)
                    if kind == "answer":
                        self.display(*data)
                    if kind == "compare":
                        self.tabs.select(self.compare_page)
                    if kind == "error":
                        self.outcome.config(text="")
                        self.status.config(text="Stopped   /   " + data)
        except queue.Empty:
            pass
        finally:
            self.timer = self.after(60, self.poll)

    def metrics(self):
        s = summary(self.report, self.reviews)
        for c, key in zip(
            self.cards, ["scanned", "functions", "findings", "errors", "untouched"]
        ):
            c.config(text=str(s[key]))

    def populate(self, path=None):
        if not self.report:
            return
        hits, heat = self.tables
        hits.delete(*hits.get_children())
        files = sorted(self.report["files"], key=lambda f: -len(f["findings"]))
        rows = [
            (f["path"], h)
            for f in files
            if path in (None, f["path"])
            for h in f["findings"]
        ]
        for name, h in sorted(
            rows, key=lambda pair: pair[1]["category"] == "maintenance"
        ):
            hits.insert(
                "",
                "end",
                iid=h["id"],
                values=(
                    h["category"].replace("_", " "),
                    h["rule"],
                    f"{name} • {h['line']}",
                    h["message"],
                ),
            )
        if not rows:
            hits.insert(
                "",
                "end",
                values=(
                    "No findings",
                    "",
                    "",
                    "Check scope for skipped files and errors.",
                ),
            )
        if path:
            return
        heat.delete(*heat.get_children())
        self.paths = {}
        for f in files:
            n = len(f["findings"])
            level = min(4, n)
            heat.tag_configure(
                str(level),
                background=["#eff9f6", "#fff2cc", "#ffdfa5", "#ffc18c", "#ffac89"][
                    level
                ],
            )
            i = heat.insert(
                "",
                "end",
                values=(n, "▰" * level or "—", len(f["functions"]), f["path"]),
                tags=(str(level),),
            )
            self.paths[i] = f["path"]

    def display(self, p, r):
        self.outcome.config(text="")
        self.approve.config(state="disabled")
        if r["status"] == "preview":
            try:
                prepare(self.root, self.report, p, r)
                self.approve.config(state="normal")
            except (
                ValueError,
                OSError,
                SyntaxError,
                KeyError,
                TypeError,
                RecursionError,
            ):
                r = dict(r, status="rejected")
        self.reviews.append((p, r))
        if r.get("system") == TEAM_SYSTEM:
            lines = ["Agent team / " + r["status"], r.get("team_reason", ""),
                     "No generated code executed. Approve only for a disposable-copy check."]
            for stage in r.get("agents", []):
                lines.extend(["", f"{stage['agent']} | {stage.get('status')} | {stage.get('seconds', 0)} s",
                              json.dumps(stage.get("answer", stage.get("error", "No usable answer")), indent=2, ensure_ascii=False)])
            show(self.agent_trace, "\n".join(lines))
        else:
            show(self.agent_trace, "Single-agent review. Select Scan + agent team for the role-based workflow.")
        self.compare()
        self.metrics()
        a = r.get("answer")
        reason = a.get("reason", "") if isinstance(a, dict) else r.get("team_reason", "")
        self.explain.config(
            text=f"{p['target']['path']}   /   {r['status']}   /   {r['seconds']} s\\n{str(reason)[:220]}"
        )
        old = p["target"]["source"]
        new = a["replacement"] if r["status"] == "preview" else ""
        show(self.left, old)
        show(self.right, new or "No valid edit. Inspect Evidence for details.")
        if new:
            for tag, i, j, k, end in difflib.SequenceMatcher(
                None, old.splitlines(), new.splitlines()
            ).get_opcodes():
                if tag != "equal":
                    for t, x, y, color in [
                        (self.left, i, j, "#ffdfdb"),
                        (self.right, k, end, "#c8f4e3"),
                    ]:
                        t.tag_configure("change", background=color)
                        t.tag_add("change", f"{x + 1}.0", f"{y + 1}.0")
        show(
            self.detail,
            json.dumps(dict(evidence=p, response=r), indent=2, ensure_ascii=False),
        )
        self.tabs.select(2)
        self.status.config(text="Team review finished / no tests run" if r.get("mode") == "multi-agent" else "Review finished   /   static findings retained")

    def check_copy(self):
        if self.busy or not self.reviews:
            return
        p, r = self.reviews[-1]
        if r["status"] != "preview" or "validation" in r:
            return
        self.approve.config(state="disabled")
        self.outcome.config(text="Checking disposable copy…")
        self.busy = True
        self.scanning = False
        self.stop = threading.Event()
        self.gate = threading.Event()
        docker = (
            Path.home()
            / "AppData/Local/Programs/DockerDesktop/resources/bin/docker.exe"
            if self.isolated.get()
            else None
        )

        def run():
            try:
                data = trial(self.root, self.report, p, r, approved=True, docker=docker)
                self.events.put(("validation", data))
            except Exception as exc:
                self.events.put(
                    ("error", "Copy check blocked. Rescan. " + str(exc)[:48])
                )
            finally:
                self.events.put(("done", None))

        threading.Thread(target=run, daemon=True).start()

    def checked(self, data):
        p, r = self.reviews[-1]
        r["validation"] = data
        tests = data["python_tests"]["status"]
        r["verified"] = tests == "passed"
        details = f"Ruff {len(data['rules_before'])} → {len(data['rules_after'])}"
        if "candidate_checks" in data:
            details += f"   |   Arithmetic {data['baseline']['passed']}/5 → {data['candidate_checks']['passed']}/5"
        self.outcome.config(
            text=details + f"   |   Python tests: {tests}   |   Copy restored"
        )
        self.status.config(text="Original unchanged   /   See Evidence for details")
        show(
            self.detail,
            json.dumps(dict(evidence=p, response=r), indent=2, ensure_ascii=False),
        )

    def save(self):
        if not self.report or self.busy:
            return
        name = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile="RepoWise-audit.pdf",
        )
        if not name:
            return
        try:
            path = Path(name).resolve()
            if (
                path.is_relative_to(self.root.resolve())
                or path.suffix.lower() != ".pdf"
            ):
                raise ValueError
            export(path, summary(self.report, self.reviews))
            self.status.config(text="Saved redacted PDF   /   " + path.name)
        except Exception:
            self.status.config(
                text="Use a new PDF outside the project and check ReportLab."
            )
