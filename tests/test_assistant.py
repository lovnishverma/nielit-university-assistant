"""Automated test suite for the NIELIT Deemed University AI Assistant."""
import json
import pytest
from app import app, KB, retrieve, check_fast_response, FIREWALL_REFUSAL

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_knowledge_base_integrity():
    """Verify all entries in knowledge.json have mandatory fields and university info."""
    assert len(KB) >= 12, "Knowledge base should have at least 12 entries"
    titles = [e["title"] for e in KB]
    assert any("Identity" in t for t in titles)
    assert any("Leadership" in t for t in titles)
    assert any("B.Tech" in t for t in titles)

def test_firewall_and_fast_responses():
    """Verify off-topic queries trigger firewall and greetings return instant replies."""
    # Greetings
    assert "NIELIT Deemed to be University" in check_fast_response("hi")
    assert "NIELIT Deemed to be University" in check_fast_response("hello bot")
    assert "welcome" in check_fast_response("thank you")

    # Strict firewall refusals
    assert check_fast_response("how to make pasta") == FIREWALL_REFUSAL
    assert check_fast_response("who is the pm") == FIREWALL_REFUSAL
    assert check_fast_response("capital of france") == FIREWALL_REFUSAL
    assert check_fast_response("tell me a joke") == FIREWALL_REFUSAL

def test_retrieval_accuracy_leadership_and_btech():
    """Verify query for VC returns administration and B.Tech query returns B.Tech facts."""
    res_vc = retrieve("Who is the Vice Chancellor?")
    assert len(res_vc) > 0
    assert "Administration" in res_vc[0]["title"]
    assert "Madan Mohan Tripathi" in res_vc[0]["text"]

    res_btech = retrieve("What is the intake and fee for B.Tech CSE AI & ML?")
    assert len(res_btech) > 0
    assert "B.Tech" in res_btech[0]["title"]
    assert "60 Seats" in res_btech[0]["text"]
    assert "50,000" in res_btech[0]["text"]

def test_status_endpoint(client):
    """Verify /api/status returns operational telemetry."""
    res = client.get("/api/status")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "online"
    assert "NIELIT Deemed to be University" in data["university"]
    assert "device" in data
    assert data["knowledge_entries"] >= 12

def test_chat_sync_endpoint(client):
    """Verify synchronous POST /chat handles university leadership queries properly."""
    res = client.post("/chat", json={"message": "Who is the Vice Chancellor of NIELIT University?"})
    assert res.status_code == 200
    data = res.get_json()
    assert "reply" in data and "Tripathi" in data["reply"]
    assert "sources" in data

def test_chat_stream_endpoint(client):
    """Verify SSE streaming POST /chat/stream returns event stream."""
    res = client.post("/chat/stream", json={"message": "hello"})
    assert res.status_code == 200
    assert "text/event-stream" in res.content_type
    content = res.get_data(as_text=True)
    assert "data: " in content
    assert "[DONE]" in content
