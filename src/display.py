"""
Display module for Fingrid Open Data Visualizer.

Handles all terminal UI rendering using the Rich library.
"""

import logging
from typing import List, Dict, Any, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.text import Text
from rich import box

logger = logging.getLogger(__name__)


class Display:
    """Handles terminal UI rendering with Rich library."""

    def __init__(self):
        """Initialize display with Rich console."""
        self.console = Console()

    def show_welcome(self):
        """Display welcome banner."""
        welcome_text = """
[bold cyan]╔═══════════════════════════════════════════════════════╗[/bold cyan]
[bold cyan]║                                                       ║[/bold cyan]
[bold cyan]║       [bold white]Fingrid Open Data Visualizer[/bold white]              ║[/bold cyan]
[bold cyan]║                                                       ║[/bold cyan]
[bold cyan]║       [white]Electricity Data from Finland[/white]                ║[/bold cyan]
[bold cyan]║                                                       ║[/bold cyan]
[bold cyan]╚═══════════════════════════════════════════════════════╝[/bold cyan]
"""
        self.console.print(welcome_text)
        self.console.print()

    def show_dataset_menu(self, datasets: Dict[int, Dict[str, str]]) -> int:
        """
        Display dataset selection menu and get user choice.

        Args:
            datasets: Dictionary of available datasets

        Returns:
            Selected dataset ID
        """
        self.console.print("\n[bold cyan]Available Datasets:[/bold cyan]\n")

        # Create table for datasets
        table = Table(
            show_header=True,
            header_style="bold magenta",
            box=box.ROUNDED,
            show_lines=False
        )
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Name", style="green", width=30)
        table.add_column("Description", style="white", width=40)
        table.add_column("Update", style="yellow", width=12)

        # Sort datasets by ID
        for dataset_id in sorted(datasets.keys()):
            info = datasets[dataset_id]
            table.add_row(
                str(dataset_id),
                info['name'],
                info['description'],
                info['update_interval']
            )

        self.console.print(table)
        self.console.print()

        # Get user selection
        valid_ids = list(datasets.keys())
        while True:
            try:
                choice = IntPrompt.ask(
                    "[bold yellow]Select dataset ID[/bold yellow]",
                    console=self.console
                )
                if choice in valid_ids:
                    return choice
                else:
                    self.console.print(
                        f"[bold red]Invalid ID. Please choose from: "
                        f"{', '.join(map(str, sorted(valid_ids)))}[/bold red]"
                    )
            except KeyboardInterrupt:
                raise
            except Exception:
                self.console.print(
                    "[bold red]Invalid input. Please enter a numeric ID.[/bold red]"
                )

    def show_data_table(
        self,
        data: List[Dict[str, str]],
        title: str,
        max_rows: int = 50
    ):
        """
        Display data in a formatted table.

        Args:
            data: List of data records
            title: Table title
            max_rows: Maximum rows to display
        """
        if not data:
            self.console.print("[yellow]No data available for the selected time range.[/yellow]")
            return

        # Create table
        table = Table(
            title=f"[bold cyan]{title}[/bold cyan]",
            show_header=True,
            header_style="bold magenta",
            box=box.DOUBLE_EDGE,
            show_lines=True,
            title_style="bold cyan"
        )

        # Add columns based on first record
        first_record = data[0]
        for column_name in first_record.keys():
            if column_name == "Timestamp":
                table.add_column(column_name, style="cyan", width=22)
            elif column_name == "Value":
                table.add_column(column_name, style="green", justify="right", width=15)
            elif column_name == "Unit":
                table.add_column(column_name, style="yellow", width=10)
            else:
                table.add_column(column_name, style="white")

        # Add rows (limit to max_rows)
        display_data = data[:max_rows] if len(data) > max_rows else data

        for record in display_data:
            table.add_row(*[str(record[col]) for col in first_record.keys()])

        self.console.print()
        self.console.print(table)

        # Show truncation message if needed
        if len(data) > max_rows:
            self.console.print(
                f"\n[yellow]Showing first {max_rows} of {len(data)} records. "
                f"({len(data) - max_rows} more records available)[/yellow]"
            )

    def show_statistics(self, stats: Dict[str, Any], unit: str = ''):
        """
        Display statistical summary panel.

        Args:
            stats: Dictionary with statistical measures
            unit: Unit of measurement
        """
        if not stats or stats.get('count', 0) == 0:
            return

        # Format statistics
        count = stats.get('count', 0)
        min_val = stats.get('min')
        max_val = stats.get('max')
        avg_val = stats.get('average')
        first_val = stats.get('first')
        last_val = stats.get('last')

        # Create statistics text
        stats_text = f"""[bold]Data Summary:[/bold]

[cyan]Records:[/cyan]         {count}

[cyan]Minimum:[/cyan]         {self._format_stat_value(min_val, unit)}
[cyan]Maximum:[/cyan]         {self._format_stat_value(max_val, unit)}
[cyan]Average:[/cyan]         {self._format_stat_value(avg_val, unit)}

[cyan]First Value:[/cyan]     {self._format_stat_value(first_val, unit)}
[cyan]Last Value:[/cyan]      {self._format_stat_value(last_val, unit)}
"""

        # Add timestamps if available
        if 'first_timestamp' in stats:
            first_ts = stats['first_timestamp'].strftime('%Y-%m-%d %H:%M:%S UTC')
            stats_text += f"\n[cyan]First Time:[/cyan]      {first_ts}"

        if 'last_timestamp' in stats:
            last_ts = stats['last_timestamp'].strftime('%Y-%m-%d %H:%M:%S UTC')
            stats_text += f"\n[cyan]Last Time:[/cyan]       {last_ts}"

        # Display in panel
        panel = Panel(
            stats_text,
            title="[bold magenta]Statistics[/bold magenta]",
            border_style="magenta",
            box=box.ROUNDED
        )

        self.console.print()
        self.console.print(panel)

    def _format_stat_value(self, value: Optional[float], unit: str) -> str:
        """
        Format statistical value for display.

        Args:
            value: Numeric value
            unit: Unit of measurement

        Returns:
            Formatted string
        """
        if value is None:
            return 'N/A'

        try:
            if unit == 'Hz':
                return f"{value:.3f} {unit}"
            elif unit in ['MW', 'MWh', '€/MWh']:
                return f"{value:,.2f} {unit}"
            elif unit in ['g/kWh']:
                return f"{value:.1f} {unit}"
            else:
                return f"{value:.2f} {unit}"
        except (ValueError, TypeError):
            return f"{value} {unit}"

    def show_error(self, message: str):
        """
        Display error message.

        Args:
            message: Error message to display
        """
        panel = Panel(
            f"[bold red]{message}[/bold red]",
            title="[bold red]Error[/bold red]",
            border_style="red",
            box=box.ROUNDED
        )
        self.console.print()
        self.console.print(panel)

    def show_warning(self, message: str):
        """
        Display warning message.

        Args:
            message: Warning message to display
        """
        self.console.print(f"\n[bold yellow]Warning:[/bold yellow] {message}")

    def show_info(self, message: str):
        """
        Display info message.

        Args:
            message: Info message to display
        """
        self.console.print(f"[cyan]{message}[/cyan]")

    def show_success(self, message: str):
        """
        Display success message.

        Args:
            message: Success message to display
        """
        self.console.print(f"[bold green]✓[/bold green] {message}")

    def show_loading(self, message: str = "Loading..."):
        """
        Show loading spinner (context manager).

        Args:
            message: Loading message

        Returns:
            Progress context manager
        """
        return Progress(
            SpinnerColumn(),
            TextColumn("[cyan]{task.description}[/cyan]"),
            console=self.console,
            transient=True
        )

    def prompt_text(self, prompt: str, default: str = None) -> str:
        """
        Prompt user for text input.

        Args:
            prompt: Prompt message
            default: Default value

        Returns:
            User input string
        """
        return Prompt.ask(
            f"[bold yellow]{prompt}[/bold yellow]",
            default=default,
            console=self.console
        )

    def prompt_yes_no(self, prompt: str, default: bool = True) -> bool:
        """
        Prompt user for yes/no confirmation.

        Args:
            prompt: Prompt message
            default: Default value

        Returns:
            True for yes, False for no
        """
        default_str = "Y/n" if default else "y/N"
        response = Prompt.ask(
            f"[bold yellow]{prompt}[/bold yellow] [{default_str}]",
            console=self.console,
            default="y" if default else "n"
        )
        return response.lower() in ['y', 'yes']

    def clear(self):
        """Clear the console."""
        self.console.clear()

    def print_separator(self):
        """Print a visual separator."""
        self.console.print("\n" + "─" * 80 + "\n")
