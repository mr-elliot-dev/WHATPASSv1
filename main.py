import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
import questionary

from interface.banner import show_banner
from core.generator import generate_synthetic_candidates
from core.analyzer import analyze_password, pattern_summary
from modules.audit import audit_password
from modules.wordlist import save_wordlist
from modules.history import record, recent
from reports.exporter import export_report, report_metadata

VERSION = "2.0.0"
console = Console()

def build_parser():
    parser = argparse.ArgumentParser(
        prog="whatpass",
        description="WHATPASS — Modern CUPP-style local password-security lab utility."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("-i", "--interactive", action="store_true",
                       help="interactive synthetic lab profile builder")
    group.add_argument("-w", "--wordlist", metavar="FILE",
                       help="inspect and deduplicate a local test wordlist")
    group.add_argument("-l", "--list-datasets", action="store_true",
                       help="show built-in synthetic lab dataset templates")
    group.add_argument("-a", "--audit-file", metavar="FILE",
                       help="audit a local newline-separated synthetic password test file")
    group.add_argument("-v", "--version", action="version",
                       version=f"%(prog)s {VERSION}")
    return parser

def ask_text(prompt, default=""):
    answer = questionary.text(prompt, default=default).ask()
    if answer is None:
        raise KeyboardInterrupt
    return answer.strip()

def render_table(title, rows):
    table = Table(title=title, border_style="cyan", show_lines=True)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="white")
    for key, value in rows:
        table.add_row(str(key), str(value))
    console.print(table)

def profile_wizard():
    console.print(Panel(
        "Use synthetic tokens created for your own lab. Do not enter real people's names, "
        "personal details, or passwords.",
        title="[bold yellow]Authorized lab data only[/bold yellow]",
        border_style="yellow"
    ))
    label = ask_text("Lab dataset label", "demo_lab")
    raw = ask_text("Synthetic tokens (comma-separated)", "alpha,beta,training")
    tokens = [item.strip() for item in raw.split(",") if item.strip()]
    limit_text = ask_text("Maximum candidates (1-5000)", "500")
    limit = int(limit_text)
    if not 1 <= limit <= 5000:
        raise ValueError("Interactive mode limit must be between 1 and 5000.")
    with Progress(SpinnerColumn(), TextColumn("{task.description}"), BarColumn(), console=console) as progress:
        task = progress.add_task("Building synthetic lab dataset", total=1)
        words = generate_synthetic_candidates(tokens, limit)
        progress.advance(task)
    safe_label = "".join(c for c in label if c.isalnum() or c in "-_")[:32] or "demo_lab"
    path = save_wordlist(words, f"reports/{safe_label}_synthetic.txt")
    record("synthetic_profile", f"{len(words)} entries -> {path}")
    console.print(f"[green]Created {len(words)} synthetic entries:[/green] {path}")

def inspect_wordlist(path):
    source = Path(path).expanduser()
    if not source.is_file():
        raise FileNotFoundError(f"File not found: {source}")
    lines = source.read_text(encoding="utf-8", errors="replace").splitlines()
    cleaned = list(dict.fromkeys(line.strip() for line in lines if line.strip()))
    duplicates = len(lines) - len(cleaned)
    render_table("Local test wordlist inspection", [
        ("Input file", source), ("Total lines", len(lines)),
        ("Unique non-empty entries", len(cleaned)), ("Duplicates/blank lines", duplicates)
    ])
    if questionary.confirm("Save cleaned copy beside the original?", default=False).ask():
        output = source.with_name(source.stem + "_cleaned" + source.suffix)
        output.write_text("\\n".join(cleaned) + ("\\n" if cleaned else ""), encoding="utf-8")
        console.print(f"[green]Saved:[/green] {output}")
    record("wordlist_inspection", f"{source}; {len(cleaned)} unique entries")

def list_datasets():
    render_table("Built-in synthetic templates", [
        ("demo-basic", "alpha,beta,training"),
        ("demo-numeric", "lab,qa,stage"),
        ("demo-team", "redteam,blueteam,training")
    ])
    console.print("[dim]Templates are examples only; no personal or leaked data is bundled.[/dim]")

def audit_file(path):
    source = Path(path).expanduser()
    if not source.is_file():
        raise FileNotFoundError(f"File not found: {source}")
    samples = [line.strip() for line in source.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
    if not samples:
        raise ValueError("The supplied test file is empty.")
    rows = []
    for index, sample in enumerate(samples, 1):
        result = audit_password(sample)
        rows.append({
            "sample_number": index,
            "length": len(sample),
            "entropy_bits_estimate": result["analysis"]["entropy_bits"],
            "strength": result["analysis"]["strength"],
            "policy_passed": result["passed"]
        })
    passed = sum(row["policy_passed"] for row in rows)
    report = report_metadata()
    report.update({"source_file": source.name, "sample_count": len(rows),
                   "policy_passed": passed, "policy_failed": len(rows)-passed,
                   "results": rows})
    out = export_report(report, "reports/password_audit.json")
    render_table("Local password policy audit", [
        ("Samples checked", len(rows)), ("Policy passed", passed),
        ("Policy failed", len(rows)-passed), ("JSON report", out)
    ])
    record("local_policy_audit", f"{len(rows)} samples; {out}")

def strength_prompt():
    sample = ask_text("Enter a test sample (avoid real account passwords)")
    result = analyze_password(sample)
    render_table("Password strength estimate", [
        ("Length", result["length"]), ("Entropy estimate", result["entropy_bits"]),
        ("Strength", result["strength"]), ("Score", f'{result["score"]}/5'),
        ("Recommendations", "; ".join(result["issues"]) or "No basic issues detected")
    ])

def menu():
    show_banner()
    choices = [
        ("01 — Create synthetic lab profile", "profile"),
        ("02 — Inspect local test wordlist", "wordlist"),
        ("03 — Password strength analyzer", "strength"),
        ("04 — Password pattern analyzer", "pattern"),
        ("05 — Password policy audit", "audit"),
        ("06 — Generation history", "history"),
        ("07 — Export history report", "export"),
        ("08 — Synthetic dataset templates", "datasets"),
        ("00 — Exit", "exit")
    ]
    while True:
        selected = questionary.select("WHATPASS Main Menu", choices=[
            questionary.Choice(label, value=value) for label, value in choices
        ]).ask()
        if selected in (None, "exit"):
            break
        try:
            if selected == "profile":
                profile_wizard()
            elif selected == "wordlist":
                inspect_wordlist(ask_text("Local test wordlist path"))
            elif selected == "strength":
                strength_prompt()
            elif selected == "pattern":
                sample = ask_text("Synthetic sample")
                render_table("Pattern analysis", [(k, v) for k, v in pattern_summary(sample).items()])
            elif selected == "audit":
                sample = ask_text("Synthetic policy test sample")
                result = audit_password(sample)
                render_table("Policy audit", list(result["checks"].items()))
            elif selected == "history":
                entries = recent()
                render_table("Recent local history", [
                    (entry.created_at.isoformat(), f"{entry.action}: {entry.details}")
                    for entry in entries
                ] or [("History", "No activity yet")])
            elif selected == "export":
                entries = recent(100)
                data = report_metadata()
                data["history"] = [{"action": e.action, "details": e.details,
                                    "created_at": e.created_at.isoformat()} for e in entries]
                path = export_report(data, "reports/whatpass_history.json")
                console.print(f"[green]Exported:[/green] {path}")
            elif selected == "datasets":
                list_datasets()
            questionary.press_any_key_to_continue().ask()
        except (ValueError, OSError) as exc:
            console.print(f"[red]Error: {exc}[/red]")
            questionary.press_any_key_to_continue().ask()

def main():
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.version:
            return
        if args.interactive:
            show_banner()
            profile_wizard()
        elif args.wordlist:
            inspect_wordlist(args.wordlist)
        elif args.list_datasets:
            show_banner()
            list_datasets()
        elif args.audit_file:
            audit_file(args.audit_file)
        else:
            menu()
    except KeyboardInterrupt:
        console.print("\\n[yellow]Cancelled.[/yellow]")
        return 130
    except (ValueError, OSError) as exc:
        console.print(f"[red]Error: {exc}[/red]")
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
