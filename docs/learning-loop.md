# Learning Loop

## Storage Keys

| Key | Purpose |
|-----|---------|
| `fd_feedback_log` | Rolling log of deployment feedback (last 500) |
| `fd_deployment_stats` | Aggregate ratings by feedback type |
| `fd_deployment_strategy` | Proposed operational improvements |

## Feedback Flow

1. Human or agent sends `FeedbackRequest` with rating (1–5)
2. Entry appended to feedback log
3. Stats updated (avg rating, counts by type)
4. Rating ≤ 2 triggers deployment strategy proposal

## Strategy Evolution (Phase 3)

Low-rated feedback proposes refinements such as:
- Pre-flight port conflict detection
- Improved runbook clarity
- Platform-specific command variants (Windows/Linux)

Strategies stored with `pending_review` status for human oversight.