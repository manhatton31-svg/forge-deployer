"""ForgeDeploymentProtocol — deployment plans and operational status."""

from uagents import Context, Protocol

from models.requests import (
    DeploymentRequest,
    FunnelDeploymentRequest,
    OperationalStatusRequest,
)
from models.responses import DeploymentResponse, OperationalStatusResponse
from utils.deployment_engine import DeploymentEngine

deployment_proto = Protocol(name="ForgeDeploymentProtocol", version="1.0.0")


@deployment_proto.on_message(model=DeploymentRequest, replies=DeploymentResponse)
async def handle_deploy(ctx: Context, sender: str, msg: DeploymentRequest) -> None:
    ctx.logger.info(f"Deploy request from {sender}: {msg.project_name}")
    engine = DeploymentEngine(storage=ctx.storage)
    response = engine.deploy(msg)
    await ctx.send(sender, response)


@deployment_proto.on_message(model=FunnelDeploymentRequest, replies=DeploymentResponse)
async def handle_funnel_deploy(ctx: Context, sender: str, msg: FunnelDeploymentRequest) -> None:
    ctx.logger.info(f"Funnel deploy from {sender}: {msg.funnel_name}")
    engine = DeploymentEngine(storage=ctx.storage)
    response = engine.deploy_funnel(msg)
    await ctx.send(sender, response)


@deployment_proto.on_message(model=OperationalStatusRequest, replies=OperationalStatusResponse)
async def handle_status(ctx: Context, sender: str, msg: OperationalStatusRequest) -> None:
    ctx.logger.info(f"Status request from {sender}")
    engine = DeploymentEngine(storage=ctx.storage)
    response = engine.get_status(msg)
    await ctx.send(sender, response)