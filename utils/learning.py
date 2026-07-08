"""Learning loop for ForgeDeployer."""

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict

from models.requests import FeedbackRequest
from models.responses import FeedbackResponse

LOG_KEY = "fd_feedback_log"
STATS_KEY = "fd_deployment_stats"
STRATEGY_KEY = "fd_deployment_strategy"


class LearningLoop:
    def __init__(self, storage: Any):
        self.storage = storage

    def record_feedback(self, feedback: FeedbackRequest) -> FeedbackResponse:
        fid = str(uuid.uuid4())
        entry = {
            "id": fid,
            "target_request_id": feedback.target_request_id,
            "rating": feedback.rating,
            "feedback_type": feedback.feedback_type,
            "comments": feedback.comments,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        log = json.loads(self.storage.get(LOG_KEY)) if self.storage.has(LOG_KEY) else []
        log.append(entry)
        self.storage.set(LOG_KEY, json.dumps(log[-500:]))

        self._update_stats(feedback.rating, feedback.feedback_type)

        strategy = None
        if feedback.rating <= 2:
            strategy = "Deployment plan quality below threshold; add pre-flight checks and port conflict detection"
            proposals = (
                json.loads(self.storage.get(STRATEGY_KEY))
                if self.storage.has(STRATEGY_KEY)
                else []
            )
            proposals.append(
                {
                    "proposed_at": entry["timestamp"],
                    "trigger": feedback.comments,
                    "status": "pending_review",
                }
            )
            self.storage.set(STRATEGY_KEY, json.dumps(proposals[-20:]))

        return FeedbackResponse(
            feedback_id=fid,
            accepted=True,
            message="Deployment feedback recorded.",
            improvement_opportunities=feedback.suggested_improvements,
            deployment_strategy_proposed=strategy is not None,
            deployment_strategy_summary=strategy,
        )

    def _update_stats(self, rating: int, feedback_type: str) -> None:
        stats: Dict = (
            json.loads(self.storage.get(STATS_KEY)) if self.storage.has(STATS_KEY) else {}
        )
        stats["total_feedback"] = stats.get("total_feedback", 0) + 1
        stats["avg_rating"] = round(
            (stats.get("avg_rating", 0) * (stats["total_feedback"] - 1) + rating)
            / stats["total_feedback"],
            2,
        )
        by_type = stats.get("by_type", {})
        by_type[feedback_type] = by_type.get(feedback_type, 0) + 1
        stats["by_type"] = by_type
        self.storage.set(STATS_KEY, json.dumps(stats))

    def get_stats(self) -> Dict:
        return json.loads(self.storage.get(STATS_KEY)) if self.storage.has(STATS_KEY) else {}