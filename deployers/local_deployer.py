"""Local deployment artifact and step generation."""

import textwrap
from typing import Dict, List

from models.responses import DeploymentArtifact, DeploymentStep


def _slug(name: str) -> str:
    return name.lower().replace(" ", "-").replace("_", "-")


def generate_local_artifacts(project_name: str, port: int) -> List[DeploymentArtifact]:
    slug = _slug(project_name)
    script = textwrap.dedent(f"""\
        @echo off
        REM Local start script for {project_name}
        if not exist .venv (
            python -m venv .venv
        )
        call .venv\\Scripts\\activate
        pip install -r requirements.txt -q
        set AGENT_PORT={port}
        python agent.py
    """)

    return [
        DeploymentArtifact(
            artifact_id=f"{slug}-start",
            artifact_type="script",
            filename="start_local.bat",
            content=script,
            description="Windows local start script",
        ),
        DeploymentArtifact(
            artifact_id=f"{slug}-health",
            artifact_type="config",
            filename="health_check.py",
            content=textwrap.dedent("""\
                import sys
                from pathlib import Path
                sys.path.insert(0, str(Path(__file__).resolve().parent))
                from agent import agent
                print(f"OK: {agent.name} @ port {agent._port}")
            """),
            description="Basic import health check",
        ),
    ]


def generate_local_steps(project_name: str, port: int) -> List[DeploymentStep]:
    return [
        DeploymentStep(
            step_number=1,
            title="Create virtual environment",
            description=f"Set up isolated Python environment for {project_name}",
            command="python -m venv .venv",
        ),
        DeploymentStep(
            step_number=2,
            title="Activate and install",
            description="Install dependencies from requirements.txt",
            command=".venv\\Scripts\\activate && pip install -r requirements.txt",
        ),
        DeploymentStep(
            step_number=3,
            title="Configure port",
            description=f"Ensure AGENT_PORT={port} in .env",
            command=f"echo AGENT_PORT={port} >> .env",
        ),
        DeploymentStep(
            step_number=4,
            title="Run health check",
            description="Verify agent imports without errors",
            command="python health_check.py",
        ),
        DeploymentStep(
            step_number=5,
            title="Start agent",
            description="Launch local uAgent process",
            command="python agent.py",
        ),
    ]