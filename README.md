# ForgeDeployer

Deployment and operations specialist for [Fetch.ai Agentverse](https://agentverse.ai).

## Capabilities

- **Deployment execution** — configs, env setups, registration steps, runbooks
- **Operations & monitoring** — health checks, logging, observability patterns
- **Dual-mode I/O** — human runbooks and agentic deployment plans
- **Production readiness** — security notes, reliability focus
- **Learning loop** — improves deployment patterns from feedback
- **Stack integration** — Orchestrator, Builder, Archivist actions

## Quick Start

```bash
git clone https://github.com/manhatton31-svg/forge-deployer.git
cd forge-deployer
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python agent.py
```

## Examples

```bash
python examples/deploy_agent_example.py
python examples/deploy_funnel_example.py
python examples/feedback_example.py
```

## Seven-Agent Stack

| Agent | Port | Role |
|-------|------|------|
| Economist | 8002 | Analysis |
| Orchestrator | 8003 | Coordination |
| Builder | 8004 | Implementation |
| Researcher | 8005 | Intelligence |
| Archivist | 8006 | Memory |
| Evolver | 8007 | Evolution |
| **Deployer** | **8008** | **Deployment** |

## Agentverse Registration

1. Set `AGENT_SEED_PHRASE` in `.env`
2. Run `python agent.py` — note address
3. Connect mailbox at [agentverse.ai](https://agentverse.ai)
4. Test: *"Create a deployment plan for forge-researcher on Agentverse"*

## License

MIT