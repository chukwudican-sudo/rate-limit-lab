from fastapi.testclient import TestClient

from rate_limit_lab.api import BURST_CAPACITY, app

client = TestClient(app)


def test_ping_allowed_then_rate_limited():
    # Fresh algorithm name unused by other tests in this module, to avoid
    # cross-test interference with the shared module-level limiter state.
    for _ in range(BURST_CAPACITY):
        response = client.get("/ping", params={"algorithm": "sliding_window"})
        assert response.status_code == 200

    response = client.get("/ping", params={"algorithm": "sliding_window"})
    assert response.status_code == 429


def test_unknown_algorithm_is_rejected_with_422():
    response = client.get("/ping", params={"algorithm": "not_a_real_algorithm"})
    assert response.status_code == 422
