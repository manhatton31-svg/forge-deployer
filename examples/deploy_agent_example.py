import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models.requests import DeploymentRequest, DeploymentTarget, OperationMode
from utils.deployment_engine import DeploymentEngine


def main():
    print("=" * 60, "\nDEPLOY AGENT EXAMPLE\n", "=" * 60)
    engine = DeploymentEngine()
    resp = engine.deploy(
        DeploymentRequest(
            project_name="forge-researcher",
            port=8005,
            target=DeploymentTarget.AGENTVERSE.value,
            mode=OperationMode.HUMAN.value,
            environment_vars={"ASI_ONE_API_KEY": "optional"},
            build_artifacts={"agent_py": "# uAgent entry point"},
        )
    )
    print(resp.human_summary)
    print(f"\nDeployment ID: {resp.deployment_id}")
    print(f"Artifacts: {len(resp.artifacts)} | Steps: {len(resp.deployment_steps)}")
    print(f"Health checks: {len(resp.monitoring.health_checks) if resp.monitoring else 0}")
    print("\n--- Security Notes ---")
    for note in resp.security_notes[:3]:
        print(f"- {note}")


if __name__ == "__main__":
    main()