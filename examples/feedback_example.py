import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models.requests import FeedbackRequest


class MockStorage:
    def __init__(self):
        self._data = {}

    def set(self, key, value):
        self._data[key] = value

    def get(self, key):
        return self._data[key]

    def has(self, key):
        return key in self._data


def main():
    print("=" * 60, "\nDEPLOYER LEARNING LOOP\n", "=" * 60)
    from utils.learning import LearningLoop

    loop = LearningLoop(storage=MockStorage())
    resp = loop.record_feedback(
        FeedbackRequest(
            target_request_id="deploy-abc123",
            rating=2,
            feedback_type="runbook",
            comments="Missing port conflict detection in deployment steps",
            suggested_improvements=["Add pre-flight port check", "Document Windows vs Linux commands"],
        )
    )
    print(f"Feedback accepted: {resp.accepted}")
    print(f"Strategy proposed: {resp.deployment_strategy_proposed}")
    print(resp.deployment_strategy_summary or resp.message)


if __name__ == "__main__":
    main()