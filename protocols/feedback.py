from uagents import Context, Protocol

from models.requests import FeedbackRequest
from models.responses import FeedbackResponse
from utils.learning import LearningLoop

feedback_proto = Protocol(name="ForgeDeployerFeedbackProtocol", version="1.0.0")


@feedback_proto.on_message(model=FeedbackRequest, replies=FeedbackResponse)
async def handle_feedback(ctx: Context, sender: str, msg: FeedbackRequest) -> None:
    loop = LearningLoop(storage=ctx.storage)
    await ctx.send(sender, loop.record_feedback(msg))