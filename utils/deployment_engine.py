"""Core deployment engine — plans, artifacts, and runbooks."""

import uuid
from typing import Any, Dict, List, Optional

from deployers import (
    generate_agentverse_artifacts,
    generate_local_artifacts,
    generate_local_steps,
    generate_monitoring_config,
    generate_registration_steps,
)
from deployers.agentverse_deployer import agentverse_security_notes
from models.requests import (
    DeploymentRequest,
    DeploymentTarget,
    FunnelDeploymentRequest,
    OperationMode,
    OperationalStatusRequest,
)
from models.responses import (
    DeploymentResponse,
    DeploymentStep,
    OperationalStatusResponse,
)

AGENT_VERSION = "1.0.0"

DEFAULT_FUNNEL_AGENTS = [
    {"name": "forge-researcher", "port": 8005, "role": "intelligence"},
    {"name": "stigmergic-exponential-economist", "port": 8002, "role": "analysis"},
    {"name": "forge-resonance-orchestrator", "port": 8003, "role": "coordination"},
    {"name": "forge-builder", "port": 8004, "role": "implementation"},
    {"name": "forge-archivist", "port": 8006, "role": "memory"},
    {"name": "forge-evolver", "port": 8007, "role": "evolution"},
    {"name": "forge-deployer", "port": 8008, "role": "deployment"},
]


class DeploymentEngine:
    def __init__(self, storage: Optional[Any] = None):
        self.storage = storage

    def deploy(self, request: DeploymentRequest) -> DeploymentResponse:
        request_id = request.request_id or str(uuid.uuid4())
        deployment_id = str(uuid.uuid4())
        port = request.port or 8000

        artifacts = []
        steps: List[DeploymentStep] = []
        security = []
        target = request.target

        if target in (DeploymentTarget.AGENTVERSE.value, DeploymentTarget.FUNNEL.value):
            artifacts.extend(
                generate_agentverse_artifacts(
                    request.project_name,
                    port,
                    request.environment_vars,
                    request.build_artifacts,
                )
            )
            steps.extend(generate_registration_steps(request.project_name, port))
            security.extend(agentverse_security_notes())

        if target == DeploymentTarget.LOCAL.value:
            artifacts.extend(generate_local_artifacts(request.project_name, port))
            steps.extend(generate_local_steps(request.project_name, port))

        monitoring = generate_monitoring_config(
            request.project_name,
            port,
            include_agentverse=target != DeploymentTarget.LOCAL.value,
        )

        runbook = self._build_runbook(request.project_name, steps, monitoring, security)
        human_summary = None
        if request.mode == OperationMode.HUMAN.value:
            human_summary = self._human_deploy_summary(
                request.project_name, target, steps, monitoring, security
            )

        orch_actions = [
            {
                "action": "register_deployment",
                "deployment_id": deployment_id,
                "project": request.project_name,
                "port": port,
            }
        ]
        archivist_actions = [
            {
                "action": "store_deployment_record",
                "deployment_id": deployment_id,
                "project": request.project_name,
                "artifacts_count": len(artifacts),
            }
        ]

        if self.storage:
            self.storage.set(
                f"deployment_{deployment_id}",
                f"{request.project_name}|{target}|planned",
            )

        return DeploymentResponse(
            request_id=request_id,
            correlation_id=request.correlation_id,
            deployment_id=deployment_id,
            mode=request.mode,
            target=target,
            project_name=request.project_name,
            status="planned",
            artifacts=artifacts,
            deployment_steps=steps,
            monitoring=monitoring,
            runbook=runbook,
            human_summary=human_summary,
            security_notes=security,
            orchestrator_actions=orch_actions,
            archivist_actions=archivist_actions,
            confidence=0.85,
            version=AGENT_VERSION,
        )

    def deploy_funnel(self, request: FunnelDeploymentRequest) -> DeploymentResponse:
        agents = request.agents or DEFAULT_FUNNEL_AGENTS
        deployment_id = str(uuid.uuid4())
        all_artifacts = []
        all_steps: List[DeploymentStep] = []
        step_offset = 0

        for agent_def in agents:
            name = agent_def.get("name", "unknown-agent")
            port = agent_def.get("port", 8000)
            sub = DeploymentRequest(
                project_name=name,
                target=DeploymentTarget.AGENTVERSE.value,
                port=port,
                mode=request.mode,
                environment_vars={"AGENT_NAME": name},
            )
            sub_resp = self.deploy(sub)
            all_artifacts.extend(sub_resp.artifacts)
            for step in sub_resp.deployment_steps:
                all_steps.append(
                    DeploymentStep(
                        step_number=step_offset + step.step_number,
                        title=f"[{name}] {step.title}",
                        description=step.description,
                        command=step.command,
                        manual=step.manual,
                    )
                )
            step_offset += len(sub_resp.deployment_steps)

        monitoring = generate_monitoring_config(
            request.funnel_name,
            8003,
            include_agentverse=True,
        )
        if request.include_monitoring:
            monitoring.metrics.extend(
                ["funnel_stage_latency", "cross_agent_message_success", "archivist_store_rate"]
            )

        security = agentverse_security_notes()
        security.append("Deploy agents in dependency order: Researcher → Economist → Builder → support agents")
        security.append("Ensure unique AGENT_SEED_PHRASE per agent — never reuse seeds")

        runbook = self._build_funnel_runbook(request.funnel_name, agents, all_steps, monitoring)
        human_summary = None
        if request.mode == OperationMode.HUMAN.value:
            human_summary = self._human_funnel_summary(request.funnel_name, agents, all_steps, monitoring)

        orch_actions = [
            {
                "action": "configure_funnel",
                "funnel": request.funnel_name,
                "agents": [a["name"] for a in agents],
                "deployment_id": deployment_id,
            }
        ]
        archivist_actions = []
        if request.include_archivist_hooks:
            archivist_actions.append(
                {
                    "action": "enable_funnel_storage",
                    "store_after_each_stage": True,
                    "protocol": "ForgeArchivistProtocol",
                }
            )

        if self.storage:
            self.storage.set(f"deployment_{deployment_id}", f"{request.funnel_name}|funnel|planned")

        return DeploymentResponse(
            deployment_id=deployment_id,
            mode=request.mode,
            target=DeploymentTarget.FUNNEL.value,
            project_name=request.funnel_name,
            status="planned",
            artifacts=all_artifacts,
            deployment_steps=all_steps,
            monitoring=monitoring,
            runbook=runbook,
            human_summary=human_summary,
            security_notes=security,
            orchestrator_actions=orch_actions,
            archivist_actions=archivist_actions,
            confidence=0.8,
            version=AGENT_VERSION,
        )

    def get_status(self, request: OperationalStatusRequest) -> OperationalStatusResponse:
        status = "unknown"
        if self.storage and request.deployment_id:
            key = f"deployment_{request.deployment_id}"
            if self.storage.has(key):
                raw = self.storage.get(key)
                parts = raw.split("|")
                status = parts[2] if len(parts) > 2 else "planned"

        recs = []
        if status == "planned":
            recs.append("Execute deployment steps and update status to 'running'")
        if request.include_health_checks:
            recs.append("Run health_check.py or import-check after each agent starts")

        human = None
        if request.project_name:
            human = f"# Operational Status: {request.project_name}\n\nStatus: **{status}**\n"
            if recs:
                human += "\n## Recommendations\n" + "\n".join(f"- {r}" for r in recs)

        return OperationalStatusResponse(
            deployment_id=request.deployment_id,
            project_name=request.project_name,
            status=status,
            health_summary=f"Deployment {request.deployment_id or 'n/a'} is {status}",
            recommendations=recs,
            human_summary=human,
        )

    def _build_runbook(self, project, steps, monitoring, security) -> str:
        lines = [f"# Runbook: {project}\n", "## Deployment Steps\n"]
        for s in steps:
            manual = " (MANUAL)" if s.manual else ""
            cmd = f"\n   `{s.command}`" if s.command else ""
            lines.append(f"{s.step_number}. **{s.title}**{manual}{cmd}")
            lines.append(f"   {s.description}")
        lines.append("\n## Monitoring\n")
        lines.append(f"- Logging: {monitoring.logging_level}, structured={monitoring.structured_logging}")
        for c in monitoring.health_checks:
            lines.append(f"- Health: {c.name} ({c.method})")
        lines.append("\n## Security\n")
        for note in security:
            lines.append(f"- {note}")
        return "\n".join(lines)

    def _build_funnel_runbook(self, funnel, agents, steps, monitoring) -> str:
        lines = [f"# Funnel Runbook: {funnel}\n", "## Agent Stack\n"]
        for a in agents:
            lines.append(f"- {a['name']} (port {a['port']}) — {a.get('role', 'agent')}")
        lines.append("\n## Deployment Order\n")
        lines.append("1. Researcher → 2. Economist → 3. Builder → 4. Archivist → 5. Orchestrator → 6. Evolver → 7. Deployer")
        lines.append("\n## Steps\n")
        for s in steps[:15]:
            lines.append(f"{s.step_number}. {s.title}")
        if len(steps) > 15:
            lines.append(f"... and {len(steps) - 15} more steps")
        lines.append(f"\n## Monitoring: {len(monitoring.health_checks)} health checks, {len(monitoring.metrics)} metrics")
        return "\n".join(lines)

    def _human_deploy_summary(self, project, target, steps, monitoring, security) -> str:
        lines = [f"# Deployment Plan: {project}\n", f"Target: **{target}**\n", "## Steps\n"]
        for s in steps:
            lines.append(f"{s.step_number}. {s.title}{' [manual]' if s.manual else ''}")
        lines.append(f"\n## Monitoring ({len(monitoring.health_checks)} checks)\n")
        for c in monitoring.health_checks:
            lines.append(f"- {c.name}")
        lines.append("\n## Security\n")
        for n in security[:3]:
            lines.append(f"- {n}")
        return "\n".join(lines)

    def _human_funnel_summary(self, funnel, agents, steps, monitoring) -> str:
        lines = [f"# Funnel Deployment: {funnel}\n", f"Agents: {len(agents)}\n"]
        for a in agents:
            lines.append(f"- **{a['name']}** :{a['port']}")
        lines.append(f"\nTotal steps: {len(steps)}")
        lines.append(f"Health checks: {len(monitoring.health_checks)}")
        lines.append(f"Metrics: {', '.join(monitoring.metrics[:4])}...")
        return "\n".join(lines)