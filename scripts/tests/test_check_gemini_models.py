"""Тести scripts/check_gemini_models.py: клієнт підмінено, мережі й справжнього Project/.env немає."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_gemini_models as cgm  # noqa: E402

KEY = "SECRET-KEY-VALUE-123"
NAME = "GEMINI_API_KEY"


def fake_factory(models, seen=None):
    """Фабрика клієнта, що повертає фальшивий models.list() з (name, supported_actions)."""
    def factory(api_key):
        if seen is not None:
            seen.append(api_key)
        items = [SimpleNamespace(name=n, supported_actions=a) for n, a in models]
        return SimpleNamespace(models=SimpleNamespace(list=lambda: iter(items)))
    return factory


MODELS = [
    ("models/alpha-1", ["generateContent", "countTokens"]),
    ("models/beta-2", ["generateContent"]),
    ("models/embed-3", ["embedContent"]),
]


@pytest.fixture
def env(monkeypatch, tmp_path):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    return tmp_path / "no.env"  # неіснуючий .env


def run(argv, factory, env_path, capsys):
    code = cgm.main(argv, client_factory=factory, env_path=env_path)
    out = capsys.readouterr()
    return code, out.out + out.err


def test_lists_only_generate_content_models(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    code, text = run([], fake_factory(MODELS), env, capsys)
    assert code == 0
    assert "alpha-1" in text and "beta-2" in text
    assert "embed-3" not in text
    assert "models/" not in text


def test_check_all_present(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODELS", "alpha-1, models/beta-2")
    code, text = run(["--check"], fake_factory(MODELS), env, capsys)
    assert code == 0
    assert "відсутн" not in text.lower()


def test_check_one_missing(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODELS", "alpha-1,gone-9")
    code, text = run(["--check"], fake_factory(MODELS), env, capsys)
    assert code == 1
    assert "gone-9" in text and "відсутн" in text.lower()


def test_check_embedding_only_model_counts_as_missing(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODELS", "embed-3")
    code, _ = run(["--check"], fake_factory(MODELS), env, capsys)
    assert code == 1


def test_check_without_configured_models(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    code, text = run(["--check"], fake_factory(MODELS), env, capsys)
    assert code == 2
    assert "GEMINI_MODELS" in text


def test_no_key_exit_2_no_client_call(env, capsys):
    seen = []
    code, text = run([], fake_factory(MODELS, seen), env, capsys)
    assert code == 2 and seen == []
    assert "GEMINI_API_KEY" in text


def test_key_never_printed(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODELS", "alpha-1,gone-9")
    _, text = run(["--check"], fake_factory(MODELS), env, capsys)
    assert KEY not in text


def test_api_error_does_not_leak_key(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)

    def boom(api_key):
        raise RuntimeError(f"bad key {api_key}")
    code, text = run([], boom, env, capsys)
    assert code == 2
    assert KEY not in text


def test_reads_key_from_env_file_without_printing_it(env, monkeypatch, tmp_path, capsys):
    pytest.importorskip("dotenv")
    f = tmp_path / ".env"
    f.write_text(f"{NAME}={KEY}\nGEMINI_MODELS=alpha-1\nOTHER=zzz-secret-line\n", encoding="utf-8")
    seen = []
    code, text = run(["--check"], fake_factory(MODELS, seen), f, capsys)
    assert code == 0 and seen == [KEY]
    assert KEY not in text and "zzz-secret-line" not in text


def test_env_file_does_not_override_environment(env, monkeypatch, tmp_path, capsys):
    pytest.importorskip("dotenv")
    f = tmp_path / ".env"
    f.write_text(f"{NAME}=from-file\n", encoding="utf-8")
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    seen = []
    run([], fake_factory(MODELS, seen), f, capsys)
    assert seen == [KEY]


def test_import_makes_no_network_call():
    assert callable(cgm.main) and callable(cgm.build_client)


# --- --probe: a listed model may still refuse generation (live run 2026-12-02: 404 «no longer available to new
# users» for models that models.list() still returned), so listing alone does not prove a model is usable ----

class FakeAPIError(Exception):
    def __init__(self, code, status):
        super().__init__(f"{code} {status}. message with key {KEY}")
        self.code, self.status = code, status


def probe_factory(models, outcomes, calls=None):
    def factory(api_key):
        items = [SimpleNamespace(name=n, supported_actions=a) for n, a in models]

        def generate_content(model, contents, config=None):
            if calls is not None:
                calls.append(model)
            if isinstance(outcomes.get(model), Exception):
                raise outcomes[model]
            return SimpleNamespace(text="так")
        return SimpleNamespace(models=SimpleNamespace(list=lambda: iter(items), generate_content=generate_content))
    return factory


def test_probe_reports_listed_but_unusable_models(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODELS", "alpha-1,beta-2")
    calls = []
    code, text = run(["--probe"], probe_factory(MODELS, {"alpha-1": FakeAPIError(404, "NOT_FOUND")}, calls), env,
                     capsys)
    assert code == 1
    assert calls == ["alpha-1", "beta-2"]                         # one call per configured model, no retries
    assert "НЕ ГЕНЕРУЄ (404 NOT_FOUND): alpha-1" in text
    assert "генерує: beta-2" in text
    assert KEY not in text and "message with key" not in text      # only code and status, never the message


def test_probe_all_usable(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODELS", "alpha-1,beta-2")
    code, text = run(["--probe"], probe_factory(MODELS, {}), env, capsys)
    assert code == 0 and "НЕ ГЕНЕРУЄ" not in text


def test_probe_skips_models_missing_from_the_list(env, monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)
    monkeypatch.setenv("GEMINI_MODELS", "alpha-1,gamma-9")
    calls = []
    code, text = run(["--probe"], probe_factory(MODELS, {}, calls), env, capsys)
    assert code == 1 and calls == ["alpha-1"] and "ВІДСУТНЯ: gamma-9" in text
