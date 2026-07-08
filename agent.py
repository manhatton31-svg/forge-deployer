"""ForgeDeployer — deployment and operations specialist for the ForgeResonance stack."""

import asyncio
import os
from datetime import datetime, timezone
from uuid import uuid4

from dotenv import load_dotenv
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

from models.requests import DeploymentRequest, OperationMode
from protocols.deployment import deployment_proto
from protocols.feedback import feedback_proto
from utils.deployment_engine import AGENT_VERSION, DeploymentEngine

load_dotenv()

try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

AGENT_NAME = os.getenv("AGENT_NAME", "forge-deployer")
AGENT_SEED = os.getenv("AGENT_SEED_PHRASE", "forge_deployer_seed_v1")
AGENT_PORT = int(os.getenv("AGENT_PORT", "8008"))

agent = Agent(
    name=AGENT_NAME,
    seed=AGENT_SEED,
    port=AGENT_PORT,
    mailbox=True,
    publish_agent_details=True,
)

chat_proto = Protocol(spec=chat_protocol_spec)


def _infer_project(text: str) -> str:
    lower = text.lower()
    if "funnel" in lower or "stack" in lower or "full" in lower:
        return "forge-resonance-funnel"
    if "researcher" in lower:
        return "forge-researcher"
    if "builder" in lower:
        return "forge-builder"
    if "archivist" in lower:
        return "forge-archivist"
    if "orchestrator" in lower:
        return "forge-resonance-orchestrator"
    if "evolver" in lower:
        return "forge-evolver"
    if "economist" in lower:
        return "stigmergic-exponential-economist"
    return "custom-agent"


def _infer_port(project: str) -> int:
    ports = {
        "stigmergic-exponential-economist": 8002,
        "forge-resonance-orchestrator": 8003,
        "forge-builder": 8004,
        "forge-researcher": 8005,
        "forge-archivist": 8006,
        "forge-evolver": 8007,
        "forge-deployer": 8008,
    }
    return ports.get(project, 8010)


@chat_proto.on_message(ChatMessage)
async def handle_chat(ctx: Context, sender: str, msg: ChatMessage) -> None:
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc),
            acknowledged_msg_id=msg.msg_id,
        ),
    )
    text = "".join(i.text for i in msg.content if isinstance(i, TextContent))
    ctx.logger.info(f"Human deploy request: {text[:80]}...")

    engine = DeploymentEngine(storage=ctx.storage)
    project = _infer_project(text)
    response = engine.deploy(
        DeploymentRequest(
            project_name=project,
            port=_infer_port(project),
            mode=OperationMode.HUMAN.value,
            build_artifacts={"source": "chat"},
            request_id=str(uuid4()),
        )
    )
    reply = response.human_summary or response.runbook[:2000]

    await ctx.send(
        sender,
        ChatMessage(
            timestamp=datetime.now(timezone.utc),
            msg_id=uuid4(),
            content=[
                TextContent(type="text", text=reply),
                EndSessionContent(type="end-session"),
            ],
        ),
    )


@chat_proto.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement) -> None:
    pass


@agent.on_event("startup")
async def on_startup(ctx: Context) -> None:
    ctx.logger.info(f"ForgeDeployer v{AGENT_VERSION}")
    ctx.logger.info(f"Agent address: {agent.address}")


agent.include(chat_proto, publish_manifest=True)
agent.include(deployment_proto, publish_manifest=True)
agent.include(feedback_proto, publish_manifest=True)

if __name__ == "__main__":
    agent.run()