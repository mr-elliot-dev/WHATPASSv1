from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

def show_banner():
    art = r"""
\ \      / / | | |  _ |_   |/ _ | _
 \ \ /\ / /| || | |) | | | | () |  __/
  \ V  V / |  _  |  /  | |  _/||
  _/_/   |     |_| 
"""
    body = Text(art, style="bold cyan")
    body.append("\\nWHATPASS v1.0\\n", style="bold bright_white")
    body.append("Modern CUPP Tools\\n\\n", style="bold green")
    body.append("Programmed by Elliot", style="white")
    console.print(Panel(body, border_style="cyan", expand=False))
