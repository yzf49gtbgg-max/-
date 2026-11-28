class MockLanguageModel:
    """Deterministic adapter for tests and offline development."""
    def generate(self, system_prompt: str, user_prompt: str) -> str:
        del system_prompt
        return f"Mock response: {user_prompt.strip()}"
