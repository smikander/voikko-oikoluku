import pytest
import app as application


from fake_voikko import FakeVoikko

@pytest.fixture
def checker(monkeypatch):
    fake = FakeVoikko()
    monkeypatch.setattr(application, "get_voikko", lambda: fake)
    return fake


@pytest.fixture
def client():
    application.app.config.update(TESTING=True)
    return application.app.test_client()


@pytest.mark.parametrize("word", ["näppäinmistö", "kirjotusvirhe", "ilmotuksen", "kolleega", "perusteelisen"])
def test_spelling_detects_known_mistakes(word):
    issues = application.check_text(f"Alussa {word} lopussa", FakeVoikko())
    assert [issue["word"] for issue in issues] == [word]
    assert issues[0]["suggestions"] == ["korjaus", "vaihtoehto"]


def test_spelling_offsets_and_correct_words():
    text = "Kissa ja näppäinmistö."
    issues = application.check_text(text, FakeVoikko())
    assert len(issues) == 1
    issue = issues[0]
    assert text[issue["start"]:issue["end"]] == "näppäinmistö"
    assert issue["type"] == "spelling"


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"<!doctype html>" in response.data.lower()


@pytest.mark.parametrize("payload", [None, [], {"text": 123}, {"other": "x"}])
def test_invalid_payload(client, payload):
    response = client.post("/api/check", json=payload)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_invalid_json(client):
    response = client.post("/api/check", data="{", content_type="application/json")
    assert response.status_code == 400


def test_invalid_mode(client):
    response = client.post("/api/check", json={"text": "hei", "mode": "unknown"})
    assert response.status_code == 400


def test_too_long(client):
    response = client.post("/api/check", json={"text": "a" * (application.MAX_CHARS + 1)})
    assert response.status_code == 400


def test_blank_skips_voikko(client, monkeypatch):
    monkeypatch.setattr(application, "get_voikko", lambda: (_ for _ in ()).throw(AssertionError("Should not load")))
    assert client.post("/api/check", json={"text": "   "}).get_json() == {"issues": []}


def test_spelling_api_and_cleanup(client, checker):
    response = client.post("/api/check", json={"text": "Kissa näppäinmistö", "mode": "spelling"})
    assert response.status_code == 200
    assert [i["word"] for i in response.get_json()["issues"]] == ["näppäinmistö"]
    assert checker.terminated


def test_default_mode_is_spelling(client, checker):
    response = client.post("/api/check", json={"text": "kolleega"})
    assert response.status_code == 200
    assert response.get_json()["issues"][0]["type"] == "spelling"


def test_compound_api(client, checker):
    response = client.post("/api/check", json={"text": "sähkö posti viestit", "mode": "compound"})
    assert response.status_code == 200
    assert any(i["suggestions"] == ["sähköpostiviestit"] for i in response.get_json()["issues"])
    assert checker.terminated


@pytest.mark.parametrize("error", [ImportError("missing"), OSError("dll"), RuntimeError("dictionary")])
def test_voikko_unavailable(client, monkeypatch, error):
    def fail():
        raise error
    monkeypatch.setattr(application, "get_voikko", fail)
    response = client.post("/api/check", json={"text": "Kissa"})
    assert response.status_code == 503
    assert "error" in response.get_json()
