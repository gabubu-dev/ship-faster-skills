"""Core skill framework for ship-faster."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field


@dataclass
class SkillOption:
    """Configuration option for a skill."""
    name: str
    type: str  # str, int, bool, choice
    description: str
    default: Any = None
    choices: Optional[List[str]] = None
    required: bool = False


@dataclass
class SkillConfig:
    """Configuration for skill instantiation."""
    name: str
    options: Dict[str, Any] = field(default_factory=dict)


class Skill(ABC):
    """Base class for all ship-faster skills."""
    
    name: str = ""
    description: str = ""
    version: str = "1.0.0"
    
    # Define options that this skill accepts
    options: List[SkillOption] = []
    
    def __init__(self, config: SkillConfig):
        self.config = config
        self.project_name = config.name
        self.options_values = config.options
    
    @abstractmethod
    def generate(self, output_dir: Path) -> None:
        """Generate the project files."""
        pass
    
    @abstractmethod
    def get_deploy_configs(self) -> Dict[str, str]:
        """Return deployment configuration files for each target."""
        pass
    
    def get_option(self, name: str, default: Any = None) -> Any:
        """Get an option value with default fallback."""
        return self.options_values.get(name, default)
    
    def validate(self) -> List[str]:
        """Validate configuration. Return list of errors."""
        errors = []
        for option in self.options:
            if option.required and option.name not in self.options_values:
                errors.append(f"Required option missing: {option.name}")
        return errors
