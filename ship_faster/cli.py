"""CLI for ship-faster."""

from pathlib import Path
from typing import Optional, List

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from ship_faster.core.generator import ProjectGenerator
from ship_faster.core.deploy import DeployManager


app = typer.Typer(
    name="ship",
    help="Ship-Faster: Idea → Code → Deploy",
    no_args_is_help=True,
)
console = Console()


@app.command()
def create(
    skill: str = typer.Argument(..., help="Skill template to use (webapp, dashboard, api, bot)"),
    name: str = typer.Argument(..., help="Name for the new project"),
    output: Optional[Path] = typer.Option(Path("."), "--output", "-o", help="Output directory"),
    deploy: Optional[str] = typer.Option(None, "--deploy", "-d", help="Deployment target (railway, vercel, fly, render)"),
    port: int = typer.Option(8000, "--port", "-p", help="Port for the application"),
    database: Optional[str] = typer.Option(None, "--database", help="Database type (sqlite, postgres)"),
    auth: Optional[str] = typer.Option(None, "--auth", help="Authentication type (jwt, session, github)"),
    crud: Optional[str] = typer.Option(None, "--crud", help="Comma-separated list of CRUD resources (for api skill)"),
    schedule: Optional[str] = typer.Option(None, "--schedule", help="Cron schedule (for bot skill)"),
    platform: Optional[str] = typer.Option(None, "--platform", help="Bot platform (discord, slack, telegram, webhook)"),
    data_source: Optional[str] = typer.Option(None, "--data-source", help="Data source for dashboard (csv, postgres, bigquery, api)"),
    with_export: bool = typer.Option(True, "--with-export/--no-export", help="Enable data export for dashboard"),
    with_auth: bool = typer.Option(False, "--with-auth/--no-auth", help="Enable authentication"),
    redis: bool = typer.Option(False, "--redis/--no-redis", help="Enable Redis for bot job queues"),
):
    """Create a new project from a skill template."""
    generator = ProjectGenerator()
    
    # Build options dict from flags
    options = {
        "port": port,
    }
    if database:
        options["database"] = database
    if auth:
        options["auth"] = auth
    if crud:
        options["crud"] = crud.split(",")
    if schedule:
        options["schedule"] = schedule
    if platform:
        options["platform"] = platform
    if data_source:
        options["data_source"] = data_source
    options["with_export"] = with_export
    options["with_auth"] = with_auth
    options["redis"] = redis
    
    try:
        project_dir = generator.generate(
            skill_name=skill,
            project_name=name,
            output_dir=output,
            options=options,
            deploy_target=deploy,
        )
        
        console.print()
        console.print(Panel(
            f"[bold green]Project created successfully![/]\n\n"
            f"[cyan]Location:[/] {project_dir}\n"
            f"[cyan]Skill:[/] {skill}\n"
            f"[cyan]Next steps:[/]\n"
            f"  cd {name}\n"
            f"  {'ship deploy ' + deploy if deploy else 'ship deploy <target>'}",
            title="🚀 Ship Faster",
            border_style="green",
        ))
        
    except ValueError as e:
        console.print(f"[red]Error: {e}[/]")
        raise typer.Exit(1)
    except FileExistsError as e:
        console.print(f"[red]Error: {e}[/]")
        raise typer.Exit(1)


@app.command()
def deploy(
    target: Optional[str] = typer.Argument(None, help="Deployment target (railway, vercel, fly, render)"),
    prod: bool = typer.Option(False, "--prod", help="Deploy to production"),
    region: Optional[str] = typer.Option(None, "--region", "-r", help="Deployment region"),
    path: Path = typer.Option(Path("."), "--path", help="Path to project"),
):
    """Deploy the project to a cloud platform."""
    manager = DeployManager(project_dir=path)
    
    if not target:
        # Auto-detect or list available
        targets = manager.list_targets()
        console.print("[bold]Available deployment targets:[/]")
        for t in targets:
            status = "✅" if t["cli_installed"] else "⚠️ CLI not installed"
            console.print(f"  [cyan]{t['id']}[/] - {t['name']} {status}")
        
        target = typer.prompt("Which target would you like to deploy to?")
    
    success = manager.deploy(target, prod=prod, region=region)
    if not success:
        raise typer.Exit(1)


@app.command()
def list_skills(
    details: bool = typer.Option(False, "--details", "-d", help="Show detailed information"),
):
    """List available skill templates."""
    generator = ProjectGenerator()
    skills = generator.list_skills()
    
    if not skills:
        console.print("[yellow]No skills found[/]")
        return
    
    if details:
        for skill in skills:
            console.print(Panel(
                f"[bold cyan]{skill['name']}[/] v{skill['version']}\n"
                f"{skill['description']}",
                border_style="cyan",
            ))
    else:
        table = Table(title="Available Skills", box=box.ROUNDED)
        table.add_column("Name", style="cyan", no_wrap=True)
        table.add_column("Version", style="dim")
        table.add_column("Description")
        
        for skill in skills:
            table.add_row(skill['name'], skill['version'], skill['description'])
        
        console.print(table)


@app.command()
def env(
    target: str = typer.Argument(..., help="Deployment target"),
    set_vars: Optional[List[str]] = typer.Option(None, "--set", help="Set env vars as KEY=VALUE"),
    path: Path = typer.Option(Path("."), "--path", help="Path to project"),
):
    """Manage environment variables for deployment."""
    manager = DeployManager(project_dir=path)
    
    if set_vars:
        env_vars = {}
        for var in set_vars:
            if "=" not in var:
                console.print(f"[red]Invalid format: {var}. Use KEY=VALUE[/]")
                continue
            key, value = var.split("=", 1)
            env_vars[key] = value
        
        manager.set_env_vars(target, env_vars)


@app.callback()
def main(
    version: bool = typer.Option(False, "--version", help="Show version"),
):
    """Ship-Faster: Rapid application deployment for Clawdbot."""
    if version:
        console.print("ship-faster v0.1.0")
        raise typer.Exit()


if __name__ == "__main__":
    app()
