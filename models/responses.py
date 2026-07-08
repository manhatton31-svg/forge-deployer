"""Response models for ForgeDeployer."""

from typing import Any, Dict, List, Optional

from uagents import Model


class DeploymentArtifact(Model):
    artifact_id: str
    artifact_type: str
    filename: str
    content: str
    description: str = ""


class HealthCheckConfig(Model):
    check_id: str
    name: str
    method: str
    endpoint_or_command: str
    interval_seconds: int = 60
    expected_status: str = "ok"


class MonitoringConfig(Model):
    logging_level: str = "INFO"
    structured_logging: bool = True
    health_checks: List[HealthCheckConfig] = []
    metrics: List[str] = []
    alert_triggers: List[str] = []
    observability_notes: str = ""


class DeploymentStep(Model):
    step_number: int
    title: str
    description: str
    command: Optional[str] = None
    manual: bool = False


class DeploymentResponse(Model):
    request_id: Optional[str] = None
    correlation_id: Optional[str] = None
    deployment_id: str
    mode: str = "agentic"
    target: str
    project_name: str
    status: str = "planned"
    artifacts: List[DeploymentArtifact] = []
    deployment_steps: List[DeploymentStep] = []
    monitoring: Optional[MonitoringConfig] = None
    runbook: str = ""
    human_summary: Optional[str] = None
    security_notes: List[str] = []
    orchestrator_actions: List[Dict[str, Any]] = []
    archivist_actions: List[Dict[str, Any]] = []
    confidence: float = 0.0
    version: str = "1.0.0"


class OperationalStatusResponse(Model):
    deployment_id: Optional[str] = None
    project_name: Optional[str] = None
    status: str = "unknown"
    health_summary: str = ""
    last_check: Optional[str] = None
    recommendations: List[str] = []
    human_summary: Optional[str] = None


class FeedbackResponse(Model):
    feedback_id: str
    accepted: bool
    message: str
    improvement_opportunities: List[str] = []
    deployment_strategy_proposed: bool = False
    deployment_strategy_summary: Optional[str] = None