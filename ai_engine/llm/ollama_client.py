
 
import json
import urllib.request
import urllib.error


class OllamaClient:
    def __init__(
        self,
        base_url="http://localhost:11434",
        model="llama3.2:3b",
        timeout=180
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def health_check(self):
        """Check whether the Ollama server is available."""
        url = f"{self.base_url}/api/tags"

        try:
            request = urllib.request.Request(url, method="GET")

            with urllib.request.urlopen(
                request, timeout=10
            ) as response:
                data = json.loads(response.read().decode("utf-8"))

            models = [
                item.get("name")
                for item in data.get("models", [])
            ]

            return {
                "available": True,
                "model": self.model,
                "model_installed": self.model in models,
                "installed_models": models
            }

        except Exception as error:
            return {
                "available": False,
                "model": self.model,
                "error": str(error)
            }

    def generate(self, prompt, system=None, temperature=0.2):
        """Generate an AI response using the local Ollama model."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }

        if system:
            payload["system"] = system

        body = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            url=f"{self.base_url}/api/generate",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                request, timeout=self.timeout
            ) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

            return {
                "success": True,
                "model": self.model,
                "response": result.get("response", "").strip()
            }

        except urllib.error.URLError as error:
            raise ConnectionError(
                f"Could not connect to Ollama: {error}"
            ) from error

        except TimeoutError as error:
            raise TimeoutError(
                "Ollama response timed out."
            ) from error

        except json.JSONDecodeError as error:
            raise RuntimeError(
                "Ollama returned an invalid response."
            ) from error
