"""
Per-user rate limiter using a sliding window algorithm.

Prevents abuse by limiting the number of messages a user can send
within a configurable time window. Thread-safe via asyncio design.

Usage:
    limiter = RateLimiter(max_requests=20, window_seconds=60)
    allowed, info = limiter.check(user_id=12345)
"""

import time
from collections import defaultdict
from dataclasses import dataclass, field

from bot.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class _UserBucket:
    """Tracks timestamps of recent requests for a single user."""
    timestamps: list[float] = field(default_factory=list)


@dataclass
class RateLimitResult:
    """Result of a rate limit check."""
    allowed: bool
    remaining: int
    reset_in: float  # seconds until the window resets
    limit: int


class RateLimiter:
    """
    Sliding-window rate limiter.

    Args:
        max_requests: Maximum requests allowed per window.
        window_seconds: Length of the sliding window in seconds.
    """

    def __init__(self, max_requests: int = 20, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[int, _UserBucket] = defaultdict(_UserBucket)

    def check(self, user_id: int) -> RateLimitResult:
        """
        Check whether a user is allowed to make a request.

        Args:
            user_id: Telegram user ID.

        Returns:
            RateLimitResult with allow/deny decision and metadata.
        """
        now = time.monotonic()
        bucket = self._buckets[user_id]
        cutoff = now - self.window_seconds

        # Prune expired timestamps
        bucket.timestamps = [t for t in bucket.timestamps if t > cutoff]

        remaining = self.max_requests - len(bucket.timestamps)
        reset_in = (bucket.timestamps[0] - cutoff) if bucket.timestamps else 0.0

        if len(bucket.timestamps) >= self.max_requests:
            logger.warning(
                "Rate limit hit for user %d (%d/%d in %ds)",
                user_id,
                len(bucket.timestamps),
                self.max_requests,
                self.window_seconds,
            )
            return RateLimitResult(
                allowed=False,
                remaining=0,
                reset_in=round(reset_in, 1),
                limit=self.max_requests,
            )

        bucket.timestamps.append(now)
        return RateLimitResult(
            allowed=True,
            remaining=remaining - 1,
            reset_in=round(reset_in, 1),
            limit=self.max_requests,
        )

    def reset(self, user_id: int) -> None:
        """Clear rate limit history for a user."""
        self._buckets.pop(user_id, None)
