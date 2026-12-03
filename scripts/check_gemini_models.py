"""Показує моделі Gemini, доступні для ключа GEMINI_API_KEY (генерація тексту), і звіряє їх із GEMINI_MODELS.

Використання:
    python scripts/check_gemini_models.py           # перелік доступних моделей
    python scripts/check_gemini_models.py --check   # звірити GEMINI_MODELS із переліком (код 1, якщо чогось немає)
    python scripts/check_gemini_models.py --probe   # --check + один короткий запит генерації до кожної моделі

Перелік models.list() не доводить, що модель генерує: 2026-12-02 API повертав 404 «no longer available to new
users» для моделей, які ще були в переліку. --probe робить по одному запиту без повторів (витрачає квоту).

Ключ і вміст .env ніколи не виводяться. Коди виходу: 0 успіх, 1 є відсутні моделі, 2 помилка налаштування чи запиту.
"""
import argparse
import os
import sys
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parents[1] / "Project" / ".env"
ACTION = "generateContent"  # дія, яку API вказує у supported_actions для генерації тексту


def build_client(api_key):
    """Створює справжній клієнт google-genai (мережі не торкається до виклику методів)."""
    from google import genai
    return genai.Client(api_key=api_key)


def short_id(name):
    """Прибирає префікс «models/», яким API позначає ресурс."""
    return name.strip().removeprefix("models/")


def load_env(path):
    """Підвантажує .env (якщо є python-dotenv), не перезаписуючи змінні середовища."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    if path and Path(path).is_file():
        load_dotenv(path, override=False)


def available_models(client):
    """Ідентифікатори моделей, що підтримують генерацію тексту."""
    ids = []
    for m in client.models.list():
        if ACTION in (m.supported_actions or []):
            ids.append(short_id(m.name))
    return sorted(set(ids))


def main(argv=None, client_factory=build_client, env_path=ENV_PATH):
    ap = argparse.ArgumentParser(description="Доступні моделі Gemini для вашого ключа")
    ap.add_argument("--check", action="store_true", help="звірити GEMINI_MODELS із переліком")
    ap.add_argument("--probe", action="store_true", help="--check і один короткий запит генерації до кожної моделі")
    args = ap.parse_args(argv)
    args.check = args.check or args.probe

    load_env(env_path)
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        print("Не задано GEMINI_API_KEY: впишіть ключ у Project/.env або в середовище.", file=sys.stderr)
        return 2
    configured = [short_id(x) for x in os.getenv("GEMINI_MODELS", "").split(",") if x.strip()]
    if args.check and not configured:
        print("Не задано GEMINI_MODELS: нічого звіряти.", file=sys.stderr)
        return 2

    try:
        client = client_factory(key)
        ids = available_models(client)
    except Exception as e:  # текст помилки може містити ключ, тому виводимо лише тип
        print(f"Не вдалося отримати перелік моделей ({type(e).__name__}). Перевірте ключ і мережу.", file=sys.stderr)
        return 2

    print("Доступні моделі для генерації тексту:")
    for i in ids:
        print(f"  {i}")
    if not args.check:
        return 0

    missing = [m for m in configured if m not in ids]
    for m in configured:
        print(f"{'ВІДСУТНЯ' if m in missing else 'доступна'}: {m}")
    failed = probe(client, [m for m in configured if m not in missing]) if args.probe else []
    if missing:
        print("Відсутні моделі: " + ", ".join(missing), file=sys.stderr)
    if failed:
        print("Моделі є в переліку, але не генерують: " + ", ".join(failed), file=sys.stderr)
    return 1 if missing or failed else 0


def probe(client, models):
    """Один короткий запит генерації до кожної моделі (без повторів); повертає ті, що не відповіли."""
    failed = []
    for m in models:
        try:
            client.models.generate_content(model=m, contents="Відповідай одним словом: так")
            print(f"генерує: {m}")
        except Exception as e:  # лише код і статус: текст помилки може містити ключ
            parts = (getattr(e, "code", None), getattr(e, "status", None))
            detail = " ".join(str(x) for x in parts if x) or type(e).__name__
            print(f"НЕ ГЕНЕРУЄ ({detail}): {m}")
            failed.append(m)
    return failed


if __name__ == "__main__":
    sys.exit(main())
