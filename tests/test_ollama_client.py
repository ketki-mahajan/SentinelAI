
import json
import urllib.error
from unittest.mock import MagicMock, patch

import pytest

from ai_engine.llm.ollama_client import OllamaClient


@pytest.fixture
def client():
    return OllamaClient(
        base_url="http://localhost:11434",
        model="llama3.2:3b",
        timeout=180
    )


def mock_response(data):
    response = MagicMock()
    response.read.return_value = json.dumps(data).encode("utf-8")
    response.__enter__.return_value = response
    response.__exit__.return_value = None
    return response


# ---------------- HEALTH CHECK TESTS ----------------

@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_health_check_success(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({
        "models": [
            {"name": "llama3.2:3b"},
            {"name": "mistral:latest"}
        ]
    })

    result = client.health_check()

    assert result["available"] is True
    assert result["model"] == "llama3.2:3b"
    assert result["model_installed"] is True
    assert "mistral:latest" in result["installed_models"]


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_health_check_model_not_installed(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({
        "models": [{"name": "mistral:latest"}]
    })

    result = client.health_check()

    assert result["available"] is True
    assert result["model_installed"] is False


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_health_check_empty_model_list(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({"models": []})

    result = client.health_check()

    assert result["available"] is True
    assert result["installed_models"] == []
    assert result["model_installed"] is False


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_health_check_connection_failure(mock_urlopen, client):
    mock_urlopen.side_effect = urllib.error.URLError("Server unavailable")

    result = client.health_check()

    assert result["available"] is False
    assert result["model"] == "llama3.2:3b"
    assert "error" in result


# ---------------- GENERATION TESTS ----------------

@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_success(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({
        "response": "  Incident detected successfully.  "
    })

    result = client.generate("Analyze this incident")

    assert result["success"] is True
    assert result["model"] == "llama3.2:3b"
    assert result["response"] == "Incident detected successfully."


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_with_system_prompt(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({
        "response": "Analysis complete."
    })

    client.generate(
        prompt="Analyze the logs",
        system="You are an incident analysis assistant."
    )

    request = mock_urlopen.call_args.args[0]
    payload = json.loads(request.data.decode("utf-8"))

    assert payload["system"] == (
        "You are an incident analysis assistant."
    )


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_payload_configuration(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({
        "response": "Done"
    })

    client.generate(
        prompt="Analyze logs",
        temperature=0.5
    )

    request = mock_urlopen.call_args.args[0]
    payload = json.loads(request.data.decode("utf-8"))

    assert payload["model"] == "llama3.2:3b"
    assert payload["prompt"] == "Analyze logs"
    assert payload["stream"] is False
    assert payload["options"]["temperature"] == 0.5
    assert request.get_header("Content-type") == "application/json"


@pytest.mark.parametrize("prompt", ["", " ", "\n", "\t"])
def test_generate_rejects_empty_prompt(client, prompt):
    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        client.generate(prompt)


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_connection_error(mock_urlopen, client):
    mock_urlopen.side_effect = urllib.error.URLError("Connection refused")

    with pytest.raises(ConnectionError, match="Could not connect to Ollama"):
        client.generate("Analyze this incident")


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_timeout(mock_urlopen, client):
    mock_urlopen.side_effect = TimeoutError()

    with pytest.raises(TimeoutError, match="Ollama response timed out"):
        client.generate("Analyze this incident")


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_invalid_json(mock_urlopen, client):
    response = MagicMock()
    response.read.return_value = b"invalid json"
    response.__enter__.return_value = response
    response.__exit__.return_value = None

    mock_urlopen.return_value = response

    with pytest.raises(RuntimeError, match="Ollama returned an invalid response"):
        client.generate("Analyze this incident")


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_missing_response_field(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({})

    result = client.generate("Analyze this incident")

    assert result["success"] is True
    assert result["response"] == ""


@patch("ai_engine.llm.ollama_client.urllib.request.urlopen")
def test_generate_uses_configured_timeout(mock_urlopen, client):
    mock_urlopen.return_value = mock_response({
        "response": "Done"
    })

    client.generate("Analyze logs")

    assert mock_urlopen.call_args.kwargs["timeout"] == 180


def test_client_strips_trailing_slash():
    client = OllamaClient(
        base_url="http://localhost:11434/"
    )

    assert client.base_url == "http://localhost:11434"
