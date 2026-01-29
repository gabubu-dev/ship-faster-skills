"""Project generator for ship-faster skills."""

import os
import shutil
from pathlib import Path
from typing import Optional, Type

from jinja2 import Environment, PackageLoader, FileSystemLoader
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from ship_faster.core.skill import Skill, SkillConfig


console = Console()


class ProjectGenerator:
    """Generates projects from skill templates."""
    
    def __init__(self, skills_dir: Optional[Path] = None):
        self.skills_dir = skills_dir or Path(__file__).parent.parent / "skills"
        self.jinja_env = Environment(
            loader=PackageLoader("ship_faster", "templates"),
            trim_blocks=True,
            lstrip_blocks=True,
        )
    
    def list_skills(self) -> list:
        """List available skills."""
        skills = []
        for skill_file in self.skills_dir.glob("*.py"):
            if skill_file.stem.startswith("_"):
                continue
            # Import and get skill info
            skill_class = self._load_skill_class(skill_file.stem)
            if skill_class:
                skills.append({
                    "name": skill_class.name,
                    "description": skill_class.description,
                    "version": skill_class.version,
                })
        return skills
    
    def get_skill(self, name: str) -> Optional[Type[Skill]]:
        """Get a skill class by name."""
        return self._load_skill_class(name)
    
    def _load_skill_class(self, name: str) -> Optional[Type[Skill]]:
        """Dynamically load a skill class."""
        try:
            import importlib
            module = importlib.import_module(f"ship_faster.skills.{name}")
            # Find the Skill subclass
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, Skill) and 
                    attr is not Skill and
                    attr.name == name):
                    return attr
        except ImportError:
            pass
        return None
    
    def generate(
        self,
        skill_name: str,
        project_name: str,
        output_dir: Path,
        options: Optional[dict] = None,
        deploy_target: Optional[str] = None,
    ) -> Path:
        """Generate a project from a skill."""
        options = options or {}
        
        # Load skill
        skill_class = self.get_skill(skill_name)
        if not skill_class:
            raise ValueError(f"Skill not found: {skill_name}")
        
        # Create skill instance
        config = SkillConfig(name=project_name, options=options)
        skill = skill_class(config)
        
        # Validate
        errors = skill.validate()
        if errors:
            raise ValueError(f"Validation errors: {', '.join(errors)}")
        
        # Create output directory
        project_dir = output_dir / project_name
        if project_dir.exists():
            raise FileExistsError(f"Directory already exists: {project_dir}")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            # Generate project structure
            task = progress.add_task(f"Generating {skill_name} project...", total=None)
            
            project_dir.mkdir(parents=True)
            skill.generate(project_dir)
            
            # Add deployment configs
            if deploy_target:
                progress.update(task, description=f"Adding {deploy_target} deployment config...")
                self._add_deploy_config(skill, project_dir, deploy_target)
            else:
                # Add all deployment configs
                progress.update(task, description="Adding deployment configs...")
                self._add_all_deploy_configs(skill, project_dir)
            
            # Add common files
            progress.update(task, description="Adding common files...")
            self._add_common_files(project_dir, project_name, skill_name)
            
            progress.update(task, description="Done!")
        
        console.print(f"✅ Created [bold green]{project_name}[/] at [cyan]{project_dir}[/]")
        if deploy_target:
            console.print(f"   Deploy with: [bold]cd {project_name} && ship deploy {deploy_target}[/]")
        
        return project_dir
    
    def _add_deploy_config(self, skill: Skill, project_dir: Path, target: str) -> None:
        """Add deployment configuration for a specific target."""
        deploy_configs = skill.get_deploy_configs()
        deploy_dir = project_dir / "deploy"
        deploy_dir.mkdir(exist_ok=True)
        
        if target in deploy_configs:
            config_content = deploy_configs[target]
            config_file = deploy_dir / self._get_deploy_filename(target)
            config_file.write_text(config_content)
    
    def _add_all_deploy_configs(self, skill: Skill, project_dir: Path) -> None:
        """Add all available deployment configurations."""
        deploy_configs = skill.get_deploy_configs()
        deploy_dir = project_dir / "deploy"
        deploy_dir.mkdir(exist_ok=True)
        
        for target, content in deploy_configs.items():
            config_file = deploy_dir / self._get_deploy_filename(target)
            config_file.write_text(content)
    
    def _get_deploy_filename(self, target: str) -> str:
        """Get the filename for a deployment target config."""
        filenames = {
            "railway": "railway.toml",
            "vercel": "vercel.json",
            "fly": "fly.toml",
            "render": "render.yaml",
            "streamlit": "streamlit.toml",
        }
        return filenames.get(target, f"{target}.yaml")
    
    def _add_common_files(self, project_dir: Path, project_name: str, skill_name: str) -> None:
        """Add common project files like README, .gitignore, etc."""
        # .gitignore
        gitignore = self.jinja_env.get_template("common/gitignore.j2")
        (project_dir / ".gitignore").write_text(gitignore.render())
        
        # README.md
        readme = self.jinja_env.get_template("common/readme.j2")
        (project_dir / "README.md").write_text(readme.render(
            project_name=project_name,
            skill_name=skill_name,
        ))
