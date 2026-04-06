import pytest
from bot.utils.rate_limiter import RateLimiter

def test_rate_limiter_allows_requests_under_limit():
    limiter = RateLimiter(max_requests=2, window_seconds=60)
    user_id = 1
    
    # First request
    result1 = limiter.check(user_id)
    assert result1.allowed is True
    assert result1.limit == 2
    
    # Second request exactly at limit
    result2 = limiter.check(user_id)
    assert result2.allowed is True
    assert result2.limit == 2

def test_rate_limiter_blocks_requests_over_limit():
    limiter = RateLimiter(max_requests=2, window_seconds=60)
    user_id = 2
    
    limiter.check(user_id)
    limiter.check(user_id)
    
    # Third request should be blocked
    result3 = limiter.check(user_id)
    assert result3.allowed is False
    assert result3.remaining == 0

def test_rate_limiter_reset():
    limiter = RateLimiter(max_requests=1, window_seconds=60)
    user_id = 3
    
    limiter.check(user_id)
    assert limiter.check(user_id).allowed is False
    
    limiter.reset(user_id)
    assert limiter.check(user_id).allowed is True
