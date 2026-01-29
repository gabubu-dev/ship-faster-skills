"""Ship-Faster: Rapid application deployment skills for Clawdbot."""

__version__ = "0.1.0"
__all__ = ["Skill", "ProjectGenerator", "DeployManager"]

from ship_faster.core.skill import Skill
from ship_faster.core.generator import ProjectGenerator
from ship_faster.core.deploy import DeployManager
