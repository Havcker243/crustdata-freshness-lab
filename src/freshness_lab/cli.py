"""Command-line entrypoint: `freshness-lab run` compares strategies."""

from __future__ import annotations

import json

import typer
from rich.console import Console
from rich.table import Table

from .experiments import ComparisonConfig, run_comparison

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


@app.command("run")
def run(
    duration_days: float = typer.Option(7.0, help="Simulated duration in days."),
    rps: float = typer.Option(2.0, help="Average requests per second."),
    companies: int = typer.Option(200, help="Number of synthetic companies."),
    people: int = typer.Option(200, help="Number of synthetic people."),
    ttl_hours: float = typer.Option(24.0, help="TTL for fixed_ttl strategy in hours."),
    distribution: str = typer.Option("zipf", help="Request distribution: uniform or zipf."),
    seed: int = typer.Option(42, help="Random seed for reproducibility."),
    json_out: bool = typer.Option(False, "--json", help="Print JSON instead of a table."),
) -> None:
    """Run the Phase-1+2 baseline comparison and print results."""
    cfg = ComparisonConfig(
        seed=seed,
        duration_s=duration_days * 24 * 3600,
        n_companies=companies,
        n_people=people,
        requests_per_second=rps,
        distribution=distribution,
        fixed_ttl_s=ttl_hours * 3600,
    )
    results = run_comparison(cfg)
    rows = [r.summary.as_row() for r in results]

    if json_out:
        typer.echo(json.dumps(rows, indent=2))
        return

    table = Table(title="Freshness Lab — strategy comparison")
    columns = list(rows[0].keys()) if rows else []
    for col in columns:
        table.add_column(col)
    for row in rows:
        table.add_row(*[str(row[c]) for c in columns])
    console.print(table)


@app.command("strategies")
def list_strategies() -> None:
    """List registered strategies."""
    from .strategies import STRATEGY_REGISTRY

    for name in STRATEGY_REGISTRY:
        typer.echo(name)


if __name__ == "__main__":
    app()
