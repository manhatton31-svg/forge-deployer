import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models.requests import FunnelDeploymentRequest, OperationMode
from utils.deployment_engine import DeploymentEngine


def main():
    print("=" * 60, "\nDEPLOY FUNNEL EXAMPLE\n", "=" * 60)
    engine = DeploymentEngine()
    resp = engine.deploy_funnel(
        FunnelDeploymentRequest(
            funnel_name="forge-resonance",
            mode=OperationMode.HUMAN.value,
            include_monitoring=True,
            include_archivist_hooks=True,
        )
    )
    print(resp.human_summary)
    print(f"\nDeployment ID: {resp.deployment_id}")
    print(f"Total artifacts: {len(resp.artifacts)} | Total steps: {len(resp.deployment_steps)}")
    print("\n--- Orchestrator Actions ---")
    for action in resp.orchestrator_actions:
        print(action)
    print("\n--- Archivist Actions ---")
    for action in resp.archivist_actions:
        print(action)
    print("\n--- Runbook Preview ---")
    print(resp.runbook[:800], "...")


if __name__ == "__main__":
    main()