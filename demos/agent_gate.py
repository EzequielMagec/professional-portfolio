"""Offline agent workflow illustration. Fake providers; no API or project code."""
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Outcome:
    status: str
    artifact: str | None = None
    events: list[tuple[int, str]] = field(default_factory=list)


def run_objective(
    objective: str,
    builder: Callable[[str, int], str],
    validator: Callable[[str], bool],
    reviewer: Callable[[str], bool],
    max_attempts: int = 2,
) -> Outcome:
    if not objective.strip() or max_attempts < 1:
        raise ValueError("nonempty objective and positive attempt limit required")
    result = Outcome("rejected")
    for attempt in range(1, max_attempts + 1):
        result.events.append((attempt, "build"))
        try:
            candidate = builder(objective, attempt)
            if not isinstance(candidate, str) or not candidate.strip():
                result.events.append((attempt, "invalid_artifact"))
                continue
            if not validator(candidate):
                result.events.append((attempt, "validation_failed"))
                continue
            result.events.append((attempt, "validation_passed"))
            if not reviewer(candidate):
                result.events.append((attempt, "review_rejected"))
                continue
            result.events.append((attempt, "review_accepted"))
            result.status = "ready_for_human_review"
            result.artifact = candidate
            return result
        except Exception:
            # Do not log provider output or exceptions that might contain secrets.
            result.events.append((attempt, "execution_error"))
    return result


if __name__ == "__main__":
    outcome = run_objective(
        "Prepare a synthetic result",
        lambda objective, attempt: "draft" if attempt == 1 else "validated",
        lambda artifact: artifact == "validated",
        lambda artifact: artifact == "validated",
    )
    print(outcome)

