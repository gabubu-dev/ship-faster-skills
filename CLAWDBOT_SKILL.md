# Clawdbot Skill Integration

This package provides Ship-Faster skills for Clawdbot, enabling rapid application deployment.

## Installation

```bash
pip install -e /home/Gabe/gabubu-repos/ship-faster-skills
```

## Available Skills

### 1. WebApp Skill
```bash
ship create webapp my-site --deploy railway
```

### 2. Dashboard Skill
```bash
ship create dashboard analytics --data-source csv --deploy railway
```

### 3. API Skill
```bash
ship create api my-service --crud users,posts --auth jwt --deploy railway
```

### 4. Bot Skill
```bash
ship create bot my-bot --platform webhook --schedule "0 */6 * * *" --deploy fly
```

## Clawdbot Integration

Clawdbot can use these skills directly:

```python
from ship_faster import ProjectGenerator, DeployManager

# Generate a project
generator = ProjectGenerator()
project_dir = generator.generate(
    skill_name="webapp",
    project_name="my-app",
    output_dir=Path("./projects"),
    options={"port": 8080, "database": "postgres"},
    deploy_target="railway"
)

# Deploy
manager = DeployManager(project_dir=project_dir)
manager.deploy("railway")
```

## Skill Registry

The skills are automatically registered in the skill system:

| Skill | Class | Description |
|-------|-------|-------------|
| webapp | WebappSkill | FastAPI web application |
| dashboard | DashboardSkill | Streamlit dashboard |
| api | ApiSkill | REST API with CRUD |
| bot | BotSkill | Bot/automation framework |
