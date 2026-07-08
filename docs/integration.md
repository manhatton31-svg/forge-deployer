# Integration

## ForgeBuilder

ForgeDeployer receives build artifacts via `DeploymentRequest.build_artifacts` and `builder_context`. Typical flow:

```
Builder generates code → Orchestrator routes deploy request → Deployer produces plan
```

## ForgeResonance Orchestrator

Protocol: `ForgeDeploymentProtocol`

Orchestrator actions in responses:
- `register_deployment` — track deployment_id and port
- `configure_funnel` — wire multi-agent funnel

Set `FORGE_DEPLOYER_ADDRESS` in Orchestrator `.env` after Agentverse registration.

## ForgeArchivist

Archivist actions in responses:
- `store_deployment_record` — persist deployment metadata
- `enable_funnel_storage` — store outputs at each funnel stage

## Protocols

| Protocol | Messages |
|----------|----------|
| ForgeDeploymentProtocol | DeploymentRequest, FunnelDeploymentRequest, OperationalStatusRequest |
| ForgeDeployerFeedbackProtocol | FeedbackRequest |