"""Regression tests for the local Oikoluku Flask API security hardening."""

from unittest.mock import Mock

import pytest

import app as application


@pytest.fixture
def client():
    application.app.config.update(TESTING=True)
    return application.app.test_client()


def test_request_body_over_limit_returns_413(client, monkeypatch):
    monkeypatch.setattr(application, "get_voikko", lambda: pytest.fail("Voikko must not start"))
    limit = application.app.config["MAX_CONTENT_LENGTH"]
    response = client.post(
        "/api/check",
        data=b"x" * (limit + 1),
        content_type="application/json",
    )
    assert response.status_code == 413
    assert response.is_json
    assert "error" in response.get_json()


def test_request_under_http_limit_but_over_text_limit_returns_400(client, monkeypatch):
    monkeypatch.setattr(application, "get_voikko", lambda: pytest.fail("Voikko must not start"))
    response = client.post("/api/check", json={"text": "a" * (application.MAX_CHARS + 1)})
    assert response.status_code == 400
    assert "error" in response.get_json()


@pytest.mark.parametrize("mode", ["spelling", "compound"])
def test_processing_error_returns_503_and_releases_voikko(client, monkeypatch, mode):
    checker = Mock()
    monkeypatch.setattr(application, "get_voikko", lambda: checker)

    def fail(*args):
        raise RuntimeError("private internal error details")

    monkeypatch.setattr(application, "check_text" if mode == "spelling" else "find_compounds", fail)
    response = client.post("/api/check", json={"text": "testi", "mode": mode})
    assert response.status_code == 503
    assert response.is_json
    assert "private internal error details" not in response.get_data(as_text=True)
    checker.terminate.assert_called_once_with()


def test_cleanup_error_does_not_break_successful_response(client, monkeypatch):
    checker = Mock()
    checker.terminate.side_effect = RuntimeError("private cleanup details")
    monkeypatch.setattr(application, "get_voikko", lambda: checker)
    monkeypatch.setattr(application, "check_text", lambda text, obj: [])
    response = client.post("/api/check", json={"text": "testi", "mode": "spelling"})
    assert response.status_code == 200
    assert response.get_json() == {"issues": []}
    checker.terminate.assert_called_once_with()


def test_cleanup_error_does_not_mask_processing_error(client, monkeypatch):
    checker = Mock()
    checker.terminate.side_effect = RuntimeError("cleanup details")
    monkeypatch.setattr(application, "get_voikko", lambda: checker)
    monkeypatch.setattr(application, "check_text", lambda text, obj: (_ for _ in ()).throw(ValueError("internal details")))
    response = client.post("/api/check", json={"text": "testi"})
    assert response.status_code == 503
    assert "internal details" not in response.get_data(as_text=True)
    checker.terminate.assert_called_once_with()
