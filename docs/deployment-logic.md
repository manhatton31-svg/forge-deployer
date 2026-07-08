# Deployment Logic

## Deployment Targets

| Target | Use Case |
|--------|----------|
| `agentverse` | Production Agentverse deployment with mailbox |
| `local` | Development and pre-flight validation |
| `funnel` | Multi-agent ForgeResonance stack deployment |

## Single-Agent Deployment

1. Generate `.env.example` with unique seed and port
2. Produce `RUNBOOK.md` with operational instructions
3. Create registration steps (env → install → start → mailbox → publish)
4. Attach monitoring config with import and process health checks
5. Emit security notes and orchestrator/archivist actions

## Funnel Deployment

Default stack (7 agents):

| Agent | Port | Role |
|-------|------|------|
| Economist | 8002 | Analysis |
| Orchestrator | 8003 | Coordination |
| Builder | 8004 | Implementation |
| Researcher | 8005 | Intelligence |
| Archivist | 8006 | Memory |
| Evolver | 8007 | Evolution |
| Deployer | 8008 | Deployment |

Deployment order: Researcher → Economist → Builder → Archivist → Orchestrator → Evolver → Deployer

## Monitoring Strategy

- **Logging**: INFO level, structured via `ctx.logger`
- **Health checks**: import check, process/port check, mailbox connectivity
- **Metrics**: startup success, protocol messages, error rate
- **Alerts**: startup failure, handler exceptions, mailbox disconnect, port conflicts

## Production Readiness

- Unique `AGENT_SEED_PHRASE` per agent
- Never commit secrets to source control
- Pre-flight health checks before marketplace publish
- Archivist hooks for deployment record storage
- Human review for marketplace publication (manual step)