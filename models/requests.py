"""Request models for ForgeDeployer."""

from enum import Enum
from typing import Any, Dict, List, Optional

from uagents import Model


class OperationMode(str, Enum):
    HUMAN = "human"
    AGENTIC = "agentic"


class DeploymentTarget(str, Enum):
    AGENTVERSE = "agentverse"
    LOCAL = "local"
    FUNNEL = "funnel"


class DeploymentRequest(Model):
    """Deploy a single agent from build artifacts."""

    project_name: str
    artifact_type: str = "agent"
    target: str = DeploymentTarget.AGENTVERSE.value
    mode: str = OperationMode.AGENTIC.value
    port: int = 8000
    build_artifacts: Dict[str, Any] = {}
    environment_vars: Dict[str, str] = {}
    security_constraints: List[str] = []
    builder_context: Dict[str, Any] = {}
    request_id: Optional[str] = None
    correlation_id: Optional[str] = None


class FunnelDeploymentRequest(Model):
    """Deploy a multi-agent funnel (ForgeResonance stack pattern)."""

    funnel_name: str = "forge-resonance"
    agents: List[Dict[str, Any]] = []
    mode: str = OperationMode.AGENTIC.value
    target: str = DeploymentTarget.FUNNEL.value
    include_monitoring: bool = True
    include_archivist_hooks: bool = True
    correlation_id: Optional[str] = None


class OperationalStatusRequest(Model):
    """Query deployment/operational status."""

    deployment_id: Optional[str] = None
    project_name: Optional[str] = None
    include_health_checks: bool = True
    correlation_id: Optional[str] = None


class FeedbackRequest(Model):
    """Learning loop input for deployment quality."""

    target_request_id: str
    rating: int
    feedback_type: str = "general"
    comments: str = ""
    suggested_improvements: List[str] = []
    source: str = "agent"
    correlation_id: Optional[str] = None