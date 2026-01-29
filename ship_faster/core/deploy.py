"""Deployment manager for ship-faster."""

import os
import subprocess
from pathlib import Path
from typing import Optional, List, Dict

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn


console = Console()


class DeployManager:
    """Manages deployment to various platforms."""
    
    TARGETS = {
        "railway": {
            "name": "Railway",
            "cli_check": "railway --version",
            "deploy_cmd": "railway up",
            "env_cmd": "railway variables set",
        },
        "vercel": {
            "name": "Vercel",
            "cli_check": "vercel --version",
            "deploy_cmd": "vercel --yes",
            "env_cmd": "vercel env add",
        },
        "fly": {
            "name": "Fly.io",
            "cli_check": "fly version",
            "deploy_cmd": "fly deploy",
            "env_cmd": "fly secrets set",
        },
        "streamlit": {
            "name": "Streamlit Cloud",
            "cli_check": None,
            "deploy_cmd": None,  # Git-based
            "env_cmd": None,
        },
        "render": {
            "name": "Render",
            "cli_check": None,
            "deploy_cmd": None,  # Git-based
            "env_cmd": None,
        },
    }
    
    def __init__(self, project_dir: Optional[Path] = None):
        self.project_dir = project_dir or Path.cwd()
    
    def list_targets(self) -> List[Dict]:
        """List available deployment targets."""
        targets = []
        for key, info in self.TARGETS.items():
            installed = self._check_cli(info["cli_check"]) if info["cli_check"] else None
            targets.append({
                "id": key,
                "name": info["name"],
                "cli_installed": installed,
            })
        return targets
    
    def _check_cli(self, cmd: str) -> bool:
        """Check if a CLI tool is installed."""
        try:
            subprocess.run(
                cmd.split(),
                capture_output=True,
                check=True,
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def deploy(
        self,
        target: str,
        prod: bool = False,
        region: Optional[str] = None,
    ) -> bool:
        """Deploy to a specific target."""
        if target not in self.TARGETS:
            console.print(f"[red]Unknown deployment target: {target}[/]")
            return False
        
        target_info = self.TARGETS[target]
        
        # Check for required files
        if not self._has_deploy_config(target):
            console.print(f"[yellow]No deployment config found for {target}[/]")
            console.print(f"Run: ship create <skill> <name> --deploy {target}")
            return False
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task(f"Deploying to {target_info['name']}...", total=None)
            
            if target in ["railway", "vercel", "fly"]:
                return self._deploy_cli(target, target_info, prod, region, progress, task)
            else:
                return self._deploy_git(target, target_info, progress, task)
        
        return True
    
    def _has_deploy_config(self, target: str) -> bool:
        """Check if the project has deployment config for target."""
        config_files = {
            "railway": ["railway.toml", "railway.json"],
            "vercel": ["vercel.json"],
            "fly": ["fly.toml"],
            "render": ["render.yaml"],
            "streamlit": [".streamlit/config.toml"],
        }
        
        files = config_files.get(target, [])
        for filename in files:
            if (self.project_dir / filename).exists():
                return True
            if (self.project_dir / "deploy" / filename).exists():
                return True
        
        return False
    
    def _deploy_cli(
        self,
        target: str,
        target_info: Dict,
        prod: bool,
        region: Optional[str],
        progress,
        task,
    ) -> bool:
        """Deploy using CLI tool."""
        cmd = target_info["deploy_cmd"]
        
        if prod:
            if target == "vercel":
                cmd += " --prod"
            elif target == "railway":
                cmd += " --environment=production"
        
        if region and target == "fly":
            cmd += f" --region {region}"
        
        try:
            progress.update(task, description=f"Running: {cmd}")
            result = subprocess.run(
                cmd.split(),
                cwd=self.project_dir,
                capture_output=True,
                text=True,
            )
            
            if result.returncode == 0:
                progress.update(task, description="Deployment successful!")
                console.print(f"[green]✅ Deployed to {target_info['name']}[/]")
                if result.stdout:
                    console.print(result.stdout)
                return True
            else:
                progress.update(task, description="Deployment failed")
                console.print(f"[red]❌ Deployment failed[/]")
                if result.stderr:
                    console.print(result.stderr)
                return False
                
        except Exception as e:
            progress.update(task, description="Deployment error")
            console.print(f"[red]Error: {e}[/]")
            return False
    
    def _deploy_git(
        self,
        target: str,
        target_info: Dict,
        progress,
        task,
    ) -> bool:
        """Deploy using git push (for platforms like Render, Streamlit Cloud)."""
        progress.update(task, description=f"Preparing git deployment to {target_info['name']}...")
        
        # Check git status
        try:
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.project_dir,
                capture_output=True,
                text=True,
            )
            
            if result.stdout.strip():
                progress.update(task, description="Committing changes...")
                subprocess.run(
                    ["git", "add", "."],
                    cwd=self.project_dir,
                    capture_output=True,
                )
                subprocess.run(
                    ["git", "commit", "-m", f"Deploy to {target}"],
                    cwd=self.project_dir,
                    capture_output=True,
                )
            
            progress.update(task, description="Pushing to origin...")
            subprocess.run(
                ["git", "push", "origin", "main"],
                cwd=self.project_dir,
                capture_output=True,
                check=True,
            )
            
            progress.update(task, description="Pushed! Check dashboard for status.")
            console.print(f"[green]✅ Pushed to git. {target_info['name']} will auto-deploy.[/]")
            return True
            
        except subprocess.CalledProcessError as e:
            progress.update(task, description="Git deployment failed")
            console.print(f"[red]❌ Git deployment failed: {e}[/]")
            return False
    
    def set_env_vars(self, target: str, env_vars: Dict[str, str]) -> bool:
        """Set environment variables on the deployment target."""
        if target not in self.TARGETS:
            console.print(f"[red]Unknown deployment target: {target}[/]")
            return False
        
        target_info = self.TARGETS[target]
        cmd_base = target_info.get("env_cmd")
        
        if not cmd_base:
            console.print(f"[yellow]Environment variables for {target} must be set via dashboard[/]")
            return False
        
        for key, value in env_vars.items():
            try:
                if target == "railway":
                    cmd = f"{cmd_base} {key}={value}"
                elif target == "vercel":
                    cmd = f"{cmd_base} {key}"
                elif target == "fly":
                    cmd = f"{cmd_base} {key}={value}"
                else:
                    continue
                
                subprocess.run(
                    cmd.split(),
                    cwd=self.project_dir,
                    capture_output=True,
                    check=True,
                )
                console.print(f"[green]Set {key}[/]")
            except subprocess.CalledProcessError as e:
                console.print(f"[red]Failed to set {key}: {e}[/]")
                return False
        
        return True
