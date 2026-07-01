import types

from app.services import ai_provider


def test_call_gemini_json_uses_google_generative_ai(monkeypatch):
    monkeypatch.setattr(ai_provider.settings, "GEMINI_API_KEY", "dummy-key")
    monkeypatch.setattr(ai_provider.settings, "GEMINI_MODEL", "gemini-test")

    class FakeResponse:
        text = '{"answer": "ok"}'

    class FakeModel:
        def __init__(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs

        def generate_content(self, prompt):
            assert prompt == "hello"
            return FakeResponse()

    fake_genai = types.ModuleType("google.generativeai")
    fake_genai.configure = lambda api_key: None
    fake_genai.GenerativeModel = FakeModel

    monkeypatch.setitem(__import__("sys").modules, "google.generativeai", fake_genai)

    result = ai_provider._call_gemini_json("system", "hello")

    assert result == {"answer": "ok"}
