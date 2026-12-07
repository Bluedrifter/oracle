import pytest

from app import create_app
from app.config import Config


@pytest.fixture
def client(tmp_path, monkeypatch):
    class TestConfig(Config):
        TESTING = True
        DB_PATH = str(tmp_path / "test.db")

    # no real model or data needed to test the route
    monkeypatch.setattr("app.modules.dancability.routes.predict", lambda title: 0.8)
    return create_app(TestConfig).test_client()


def test_page_loads(client):
    assert client.get("/dancability/").status_code == 200


def test_prediction_shows_score_and_verdict(client):
    res = client.post("/dancability/", data={"title": "Thriller"})
    assert res.status_code == 200
    assert b"80.0%" in res.data
    assert b"certified banger" in res.data


def test_empty_title_does_not_crash(client):
    res = client.post("/dancability/", data={"title": ""})
    assert res.status_code == 200
    assert b"does not exist" in res.data