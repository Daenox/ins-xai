# check-gemini-models (agent, sonnet-5-5/medium)
Мета: scripts/check_gemini_models.py (+ scripts/tests/test_check_gemini_models.py), TDD. Не комітити.
Done: розглянуто посилання в Project/ai_tutor.py, .env.example; API: client.models.list() -> Pager[types.Model], Model.supported_actions, Model.name.
Next: тести (RED) -> реалізація -> повний прогін -> лог ШІ.
DONE: скрипт і тести готові, git_guard-патерн усунено.
