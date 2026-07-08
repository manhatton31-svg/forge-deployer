# Architecture

## Overview

ForgeDeployer is the operations layer of the ForgeResonance stack. It transforms build artifacts from ForgeBuilder into deployment plans, runbooks, and monitoring configurations.

## Components

```
agent.py              → uAgent entry (chat + protocols)
deployers/            → Target-specific artifact generators
  agentverse_deployer → .env, runbooks, registration steps
  local_deployer      → Local scripts and health checks
  monitoring_generator→ Logging, metrics, health checks
utils/
  deployment_engine   → Orchestrates deployers, builds responses
  learning.py         → Feedback-driven strategy refinement
protocols/
  deployment.py       → ForgeDeploymentProtocol
  feedback.py         → ForgeDeployerFeedbackProtocol
```

## Data Flow

```
Builder artifacts → DeploymentRequest → DeploymentEngine
                                              ↓
                         artifacts + steps + monitoring + runbook
                                              ↓
                    Orchestrator (actions) / Archivist (records)
```

## Dual-Mode I/O

| Mode | Output |
|------|--------|
| Human | Markdown deployment guides and runbooks |
| Agentic | Structured `DeploymentResponse` with orchestrator/archivist actions |