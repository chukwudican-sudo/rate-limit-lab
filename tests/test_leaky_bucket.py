from rate_limit_lab.algorithms import LeakyBucket


def test_allows_requests_up_to_capacity():
    bucket = LeakyBucket(capacity=5, leak_rate=1)

    results = [bucket.allow(0.0) for _ in range(5)]
    assert results == [True] * 5


def test_rejects_once_queue_is_full():
    bucket = LeakyBucket(capacity=5, leak_rate=1)

    for _ in range(5):
        assert bucket.allow(0.0) is True

    assert bucket.allow(0.0) is False


def test_allows_again_after_leak_time_passes():
    bucket = LeakyBucket(capacity=5, leak_rate=1)

    for _ in range(5):
        assert bucket.allow(0.0) is True
    assert bucket.allow(0.0) is False

    # 3 seconds later at leak_rate=1/s, 3 slots should have drained.
    assert bucket.allow(3.0) is True
    assert bucket.allow(3.0) is True
    assert bucket.allow(3.0) is True
    assert bucket.allow(3.0) is False


def test_queue_never_drains_below_zero():
    bucket = LeakyBucket(capacity=5, leak_rate=1)
    bucket.allow(0.0)

    # A very long idle gap should floor queue_size at 0, not go negative.
    bucket.allow(1000.0)
    assert bucket.queue_size >= 0.0


def test_lazy_init_does_not_use_wall_clock():
    bucket = LeakyBucket(capacity=1, leak_rate=1)
    assert bucket._last_checked is None

    assert bucket.allow(0.0) is True
    assert bucket._last_checked == 0.0
