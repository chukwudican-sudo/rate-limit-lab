from rate_limit_lab.algorithms import TokenBucket


def test_allows_requests_up_to_capacity():
    bucket = TokenBucket(capacity=5, refill_rate=1)

    # All at the same instant, no refill happens between them.
    results = [bucket.allow(0.0) for _ in range(5)]
    assert results == [True] * 5


def test_rejects_once_capacity_is_exhausted():
    bucket = TokenBucket(capacity=5, refill_rate=1)

    for _ in range(5):
        assert bucket.allow(0.0) is True

    # 6th request at the same instant: no tokens left.
    assert bucket.allow(0.0) is False


def test_allows_again_after_refill_time_passes():
    bucket = TokenBucket(capacity=5, refill_rate=1)

    for _ in range(5):
        assert bucket.allow(0.0) is True
    assert bucket.allow(0.0) is False

    # 3 seconds later at refill_rate=1/s, 3 tokens should have regenerated.
    assert bucket.allow(3.0) is True
    assert bucket.allow(3.0) is True
    assert bucket.allow(3.0) is True
    assert bucket.allow(3.0) is False


def test_refill_never_exceeds_capacity():
    bucket = TokenBucket(capacity=5, refill_rate=1)
    bucket.allow(0.0)  # tokens now at capacity - 1

    # A very long gap should cap tokens at capacity, not overflow it.
    bucket.allow(1000.0)
    assert bucket.tokens <= bucket.capacity


def test_lazy_init_does_not_use_wall_clock():
    """First call establishes the baseline from its own timestamp, not
    from real time at construction - otherwise a simulation starting near
    timestamp=0 would compute a huge elapsed time on the first call."""
    bucket = TokenBucket(capacity=1, refill_rate=1)
    assert bucket._last_checked is None

    assert bucket.allow(0.0) is True
    assert bucket._last_checked == 0.0
