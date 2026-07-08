"""Monitoring, logging, and health check configuration generation."""

from typing import List

from models.responses import HealthCheckConfig, MonitoringConfig


def generate_monitoring_config(
    project_name: str,
    port: int,
    include_agentverse: bool = True,
) -> MonitoringConfig:
    checks: List[HealthCheckConfig] = [
        HealthCheckConfig(
            check_id="import-check",
            name="Agent import health",
            method="command",
            endpoint_or_command="python -c \"from agent import agent; print(agent.name)\"",
            interval_seconds=300,
            expected_status="ok",
        ),
        HealthCheckConfig(
            check_id="process-check",
            name="Agent process running",
            method="process",
            endpoint_or_command=f"port:{port}",
            interval_seconds=60,
            expected_status="listening",
        ),
    ]

    if include_agentverse:
        checks.append(
            HealthCheckConfig(
                check_id="mailbox-check",
                name="Mailbox connectivity",
                method="manual",
                endpoint_or_command="Verify mailbox connected in Agentverse Inspector",
                interval_seconds=3600,
                expected_status="connected",
            )
        )

    metrics = [
        "agent_startup_success",
        "protocol_message_count",
        "chat_session_count",
        "error_rate",
        "mailbox_connection_status",
    ]

    alerts = [
        "Agent fails to start within 30 seconds",
        "Repeated protocol handler exceptions in logs",
        "Mailbox disconnect detected",
        "Port conflict on AGENT_PORT",
    ]

    return MonitoringConfig(
        logging_level="INFO",
        structured_logging=True,
        health_checks=checks,
        metrics=metrics,
        alert_triggers=alerts,
        observability_notes=(
            f"Log agent address and deployment_id on startup for {project_name}. "
            "Use ctx.logger for structured protocol events. "
            "Store deployment outcomes in agent storage for learning loop refinement."
        ),
    )