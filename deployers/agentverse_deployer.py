"""Agentverse deployment artifact and registration generation."""

import textwrap
from typing import Any, Dict, List, Tuple

from models.responses import DeploymentArtifact, DeploymentStep


def _slug(name: str) -> str:
    return name.lower().replace(" ", "-").replace("_", "-")


def generate_env_example(project_name: str, port: int, extra_vars: Dict[str, str]) -> str:
    slug = _slug(project_name)
    lines = [
        f"AGENT_NAME={slug}",
        "AGENT_SEED_PHRASE=your_unique_seed_phrase_here",
        f"AGENT_PORT={port}",
    ]
    for key, value in extra_vars.items():
        lines.append(f"{key}={value}")
    return "\n".join(lines) + "\n"


def generate_agentverse_artifacts(
    project_name: str,
    port: int,
    environment_vars: Dict[str, str],
    build_artifacts: Dict[str, Any],
) -> List[DeploymentArtifact]:
    slug = _slug(project_name)
    env_content = generate_env_example(project_name, port, environment_vars)

    runbook = textwrap.dedent(f"""\
        # {project_name} — Agentverse Runbook

        ## Prerequisites
        - Python 3.10+
        - `pip install -r requirements.txt`
        - Unique `AGENT_SEED_PHRASE` in `.env`

        ## Start Agent
        ```bash
        python agent.py
        ```

        ## Mailbox Registration
        1. Note agent address from startup logs
        2. Open Inspector URL printed in terminal
        3. Connect mailbox at https://agentverse.ai
        4. Test via chat UI
        5. Publish to marketplace when ready

        ## Security
        - Never commit `.env` or seed phrases
        - Rotate seed if compromised
        - Use mailbox mode for Agentverse connectivity
    """)

    artifacts = [
        DeploymentArtifact(
            artifact_id=f"{slug}-env",
            artifact_type="config",
            filename=".env.example",
            content=env_content,
            description="Environment template for Agentverse deployment",
        ),
        DeploymentArtifact(
            artifact_id=f"{slug}-runbook",
            artifact_type="runbook",
            filename="RUNBOOK.md",
            content=runbook,
            description="Operational runbook for Agentverse",
        ),
    ]

    if build_artifacts.get("agent_py"):
        artifacts.append(
            DeploymentArtifact(
                artifact_id=f"{slug}-agent",
                artifact_type="code",
                filename="agent.py",
                content=str(build_artifacts["agent_py"]),
                description="Main uAgent entry point",
            )
        )

    return artifacts


def generate_registration_steps(project_name: str, port: int) -> List[DeploymentStep]:
    return [
        DeploymentStep(
            step_number=1,
            title="Configure environment",
            description=f"Copy .env.example to .env and set a unique AGENT_SEED_PHRASE for {project_name}",
            command="copy .env.example .env",
            manual=True,
        ),
        DeploymentStep(
            step_number=2,
            title="Install dependencies",
            description="Create virtual environment and install requirements",
            command="python -m venv .venv && .venv\\Scripts\\activate && pip install -r requirements.txt",
        ),
        DeploymentStep(
            step_number=3,
            title="Start agent locally",
            description=f"Run agent on port {port} and note the agent address",
            command="python agent.py",
        ),
        DeploymentStep(
            step_number=4,
            title="Connect mailbox",
            description="Open Inspector URL from logs and connect mailbox at agentverse.ai",
            manual=True,
        ),
        DeploymentStep(
            step_number=5,
            title="Verify and publish",
            description="Test agent via chat UI, then publish to Agentverse marketplace",
            manual=True,
        ),
    ]


def agentverse_security_notes() -> List[str]:
    return [
        "Store AGENT_SEED_PHRASE in environment variables only — never in source control",
        "Use mailbox=True for Agentverse connectivity without exposing local endpoints",
        "Review protocol manifests before publishing to marketplace",
        "Limit sensitive data in agent storage; prefer Archivist for persistent knowledge",
    ]