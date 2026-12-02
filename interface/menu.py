import json
import re
import questionary
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich import box
from interface.banner import show_banner
from core.analyzer import analyze_password, pattern_summary
from modules.audit import audit_password
from modules.wordlist import create_wordlist, save_wordlist
from modules.history import record, recent
from reports.exporter import export_report, report_metadata

console = Console()
MENU = [
    ("01", "Create Password Profile"),
    ("02", "Generate Custom Wordlist"),
    ("03", "Password Strength Analyzer"),
    ("04", "Password Pattern Analyzer"),
    ("05", "Wordlist Manager"),
    ("06", "Password Security Audit"),
    ("07", "Generation History"),
    ("08", "Export Reports"),
    ("09", "Settings"),
    ("00", "Exit"),
]

def ask(prompt, default=""):
    value = questionary.text(prompt, default=default).ask()
    if value is None: raise KeyboardInterrupt
    return value.strip()

def show_menu():
    table = Table(box=box.ROUNDED, show_header=False, border_style="cyan", expand=False)
    for code, label in MENU:
        table.add_row(f"[bold cyan][{code}][/bold cyan]", f"[white]{label}[/white]")
    console.print(Panel(table, title="[bold green]MAIN MENU[/bold green]", border_style="cyan"))

def show_analysis(result):
    table = Table(box=box.SIMPLE, border_style="green")
    table.add_column("Metric", style="cyan")
    table.add_column("Result", style="white")
    for key in ("length", "entropy_bits", "strength", "score"):
        if key in result: table.add_row(key.replace("_", " ").title(), str(result[key]))
    console.print(table)
    for issue in result.get("issues", []): console.print(f"[yellow]• {issue}[/yellow]")
    if not result.get("issues"): console.print("[green]No basic issues detected.[/green]")

def do_profile():
    console.print("[dim]Use synthetic lab tokens only. Do not enter another person's personal information.[/dim]")
    label = ask("Profile label (synthetic dataset)")
    tokens = [x.strip() for x in ask("Synthetic tokens (comma-separated)").split(",") if x.strip()]
    words = create_wordlist(tokens, 500)
    safe_label = re.sub(r"[^A-Za-z0-9_-]", "_", label)[:40] or "synthetic"
    path = save_wordlist(words, f"reports/{safe_label}_testset.txt")
    record("synthetic_profile", f"{len(words)} candidates; {path}")
    console.print(f"[green]Created {len(words)} synthetic test candidates:[/green] {path}")

def do_generate():
    console.print("[dim]Synthetic test data only; generation is capped at 5,000 entries.[/dim]")
    tokens = [x.strip() for x in ask("Synthetic tokens, comma-separated").split(",") if x.strip()]
    limit = int(ask("Maximum candidates (1-5000)", "500"))
    words = create_wordlist(tokens, min(limit, 5000))
    path = save_wordlist(words, "reports/synthetic_wordlist.txt")
    record("wordlist_generation", f"{len(words)} candidates; {path}")
    console.print(f"[green]Saved {len(words)} entries to {path}[/green]")

def do_strength():
    password = ask("Password to analyze (input is local; avoid reusing a real password)")
    result = analyze_password(password)
    show_analysis(result)
    record("strength_analysis", json.dumps({k:v for k,v in result.items() if k != "password"}))

def do_pattern():
    password = ask("Synthetic sample password")
    result = pattern_summary(password)
    console.print_json(data=result)
    record("pattern_analysis", json.dumps(result))

def do_manager():
    path = ask("Wordlist path", "reports/synthetic_wordlist.txt")
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
        unique = list(dict.fromkeys(x.strip() for x in lines if x.strip()))
        save_wordlist(unique, path)
        console.print(f"[green]Cleaned {len(lines)-len(unique)} duplicates; {len(unique)} entries remain.[/green]")
        record("wordlist_cleanup", f"{path}: {len(unique)} entries")
    except OSError as exc: console.print(f"[red]File error: {exc}[/red]")

def do_audit():
    password = ask("Password policy test sample")
    result = audit_password(password)
    table = Table(title="Policy audit", box=box.ROUNDED)
    table.add_column("Requirement")
    table.add_column("Status")
    for key, passed in result["checks"].items():
        table.add_row(key.replace("_", " ").title(), "[green]PASS[/green]" if passed else "[red]FAIL[/red]")
    console.print(table)
    show_analysis(result["analysis"])
    record("policy_audit", json.dumps(result["checks"]))

def do_history():
    entries = recent()
    table = Table(title="Recent local activity", box=box.ROUNDED)
    table.add_column("Date (UTC)")
    table.add_column("Action")
    table.add_column("Details")
    for item in entries:
        table.add_row(item.created_at.isoformat(), item.action, item.details)
    console.print(table)

def do_export():
    kind = questionary.select("Export recent history as:", choices=["JSON", "CSV", "TXT"]).ask()
    if not kind: return
    entries = recent(100)
    data = report_metadata()
    data["history"] = [{"action": x.action, "details": x.details, "created_at": x.created_at.isoformat()} for x in entries]
    path = export_report(data, f"reports/whatpass_report.{kind.lower()}")
    console.print(f"[green]Report exported:[/green] {path}")

def do_settings():
    console.print(Panel("Local-only mode: enabled\\nSynthetic wordlist cap: 5,000\\nDatabase: data/whatpass.sqlite3\\nNo network features.", title="Settings", border_style="cyan"))

ACTIONS = {"01": do_profile, "02": do_generate, "03": do_strength, "04": do_pattern,
           "05": do_manager, "06": do_audit, "07": do_history, "08": do_export, "09": do_settings}

def run():
    show_banner()
    while True:
        try:
            show_menu()
            choice = questionary.select("Choose an option:", choices=[questionary.Choice(f"[{c}] {n}", value=c) for c,n in MENU]).ask()
            if choice in (None, "00"):
                console.print("[bold cyan]WHATPASS session closed. Stay secure.[/bold cyan]")
                break
            action = ACTIONS.get(choice)
            if action:
                with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), BarColumn(), TimeElapsedColumn(), console=console) as progress:
                    task = progress.add_task("Running module...", total=100)
                    progress.update(task, completed=100)
                action()
            questionary.press_any_key_to_continue().ask()
        except KeyboardInterrupt:
            console.print("\\n[yellow]Cancelled.[/yellow]")
        except (ValueError, TypeError) as exc:
            console.print(f"[red]Input error: {exc}[/red]")
        except Exception as exc:
            console.print(f"[red]Unexpected error: {exc}[/red]")
