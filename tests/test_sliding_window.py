from rate_limit_lab.algorithms import SlidingWindow


def test_allows_requests_up_to_limit():
    window = SlidingWindow(limit=5, window_size=10)

    results = [window.allow(0.0) for _ in range(5)]
    assert results == [True] * 5


def test_rejects_once_limit_is_hit_within_window():
    window = SlidingWindow(limit=5, window_size=10)

    for _ in range(5):
        assert window.allow(0.0) is True

    # Still well within the 10s window.
    assert window.allow(1.0) is False


def test_allows_again_after_oldest_timestamps_expire():
    window = SlidingWindow(limit=5, window_size=10)

    for i in range(5):
        assert window.allow(float(i)) is True  # timestamps: 0,1,2,3,4
    assert window.allow(5.0) is False

    # At t=10.1, the timestamp at t=0 is older than the 10s window and
    # should have dropped off, freeing one slot.
    assert window.allow(10.1) is True
    # But the window is full again immediately after.
    assert window.allow(10.1) is False


def test_old_timestamps_are_purged_not_just_ignored():
    window = SlidingWindow(limit=2, window_size=5)

    window.allow(0.0)
    window.allow(0.0)
    assert len(window._timestamps) == 2

    # Well past the window - both old entries should be purged internally.
    window.allow(100.0)
    assert len(window._timestamps) == 1
