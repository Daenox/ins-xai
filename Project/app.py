"""Інтелектуальна навчальна система (ІНС) з пояснюваним ШІ для навчання інформатики."""
import csv
import hashlib
import hmac
import io
import json
import os
import secrets
from collections import Counter
from functools import wraps

from dotenv import load_dotenv
from flask import (Flask, Response, abort, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash

import ai_tutor
import content
import db
import explain
import guards
import misconceptions
import selector
import student_model
from ai_tutor import ask_tutor

load_dotenv()

# Швидка відмова: некоректний файл змісту (або каталог, що розходиться з детекторами) не має запускатися,
# так само як і параметри BKT, що порушують обмеження C-1..C-4 (xai-design §4.3)
CONTENT = content.load_content(detector_ids=misconceptions.DETECTORS)
CATALOGUE = content.catalogue(CONTENT)          # каталог хибних уявлень (класи, пріоритети, підказки, джерела)
student_model.DEFAULT_PARAMS.validate()

app = Flask(__name__)
app.jinja_env.filters["num2"] = explain.fmt_num      # числа для вчителя: десяткова кома, 2 знаки

ROLES = ("student", "teacher", "admin")
MAX_CONTEXT = ai_tutor.MAX_CONTEXT   # скільки символів коду / виводу передаємо тьютору (одне джерело)
MAX_MESSAGE = 1000         # максимальна довжина повідомлення учня
MAX_CODE = 4000            # максимальна довжина коду в /api/check
MAX_OUTPUT = 4000          # максимальна довжина виводу чи помилки одного тесту в /api/check
MIN_PASSWORD = 8           # мінімальна довжина пароля для нових акаунтів
MAX_NOTE = 200             # максимальна довжина коментаря вчителя до призначеного завдання (xai-design §5.8)
CHAT_RATE = (6, 60)        # S-20: не більше 6 повідомлень чату за 60 с на користувача (рахується з chat_history)
UNSAFE_METHODS = ("POST", "PUT", "PATCH", "DELETE")


def _secret_key():
    """SECRET_KEY з env; якщо його немає — випадковий ключ на час роботи процесу."""
    key = os.getenv("SECRET_KEY")
    if key:
        return key
    app.logger.warning(
        "SECRET_KEY не задано: використовується випадковий ключ, "
        "тож після перезапуску всі сесії скинуться. Задайте SECRET_KEY у файлі .env."
    )
    return secrets.token_hex(32)


app.secret_key = _secret_key()
# Шлях оновлення: ключ є, а GEMINI_MODELS порожній -> попередження в лозі (працює тьютор на правилах)
for _warning in ai_tutor.config_warnings():
    app.logger.warning(_warning)
app.config.update(
    MAX_CONTENT_LENGTH=64 * 1024,                  # більші запити -> 413
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("INS_COOKIE_SECURE") == "1",  # лише для HTTPS
)


def debug_enabled():
    """Налагоджувач Flask вмикається лише явно: INS_DEBUG=1 (ніколи у продакшні)."""
    return os.getenv("INS_DEBUG") == "1"


# ---------- CSRF ----------

def csrf_token():
    """Токен сесії для форм і fetch; створюється за потреби (глобальна функція Jinja)."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    """Небезпечні методи потребують токен: поле форми csrf_token або заголовок X-CSRF-Token."""
    if request.method not in UNSAFE_METHODS:
        return
    expected = session.get("csrf_token", "")
    sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
    # порівнюємо байти: compare_digest не приймає str із не-ASCII символами
    if not expected or not hmac.compare_digest(sent.encode(), expected.encode()):
        abort(400, description="Недійсний або відсутній CSRF-токен. Оновіть сторінку й спробуйте ще раз.")


# ---------- Допоміжне ----------

@app.before_request
def load_user():
    """Щоразу беремо користувача з БД: так зміна ролі чи видалення діє одразу."""
    user_id = session.get("user_id")
    g.user = db.get_user(user_id) if user_id else None
    if user_id and g.user is None:
        session.clear()


# Сторінки, доступні без підтвердження сповіщення про ШІ (xai-design §8.4)
# login: на спільному комп’ютері можна увійти під іншим обліковим записом, не підтверджуючи сповіщення за попереднього
AI_NOTICE_OPEN = ("ai_notice", "ai_notice_ack", "about_ai", "login", "logout", "static", None)


@app.before_request
def require_ai_notice():
    """Поки користувач не підтвердив сповіщення про ШІ, усі сторінки (крім відкритих) ведуть на /ai-notice."""
    if g.user is None or g.user["ai_notice_ack_at"] or request.endpoint in AI_NOTICE_OPEN:
        return None
    if request.path.startswith("/api/"):
        return jsonify({"error": "Спершу ознайомтеся зі сповіщенням про ШІ (сторінка /ai-notice)."}), 403
    return redirect(url_for("ai_notice"))


@app.after_request
def security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    return response


API_ERRORS = {
    400: "Некоректний запит.",
    404: "Не знайдено.",
    405: "Метод не дозволено.",
    413: "Запит завеликий.",
}


def api_error(e):
    """Для /api/ помилки повертаються як JSON, для сторінок — звичайна HTML-сторінка."""
    if not request.path.startswith("/api/"):
        return e
    custom = e.description != type(e).description  # опис, заданий через abort(..., description=)
    return jsonify({"error": e.description if custom else API_ERRORS[e.code]}), e.code


for _code in API_ERRORS:
    app.register_error_handler(_code, api_error)


def role_required(*roles):
    """Пускає на сторінку лише користувачів із вказаними ролями."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("login"))
            if g.user["role"] not in roles:
                flash("Недостатньо прав для цієї сторінки.")
                return redirect(url_for("index"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


def scoped_class_ids(user):
    """Класи, учнів яких бачить користувач: None — усі (адмін), інакше набір id."""
    if user["role"] == "admin":
        return None
    if user["role"] == "teacher":
        return db.teacher_class_ids(user["id"])
    return set()


def can_view_student(user, student_id):
    """Адмін бачить усіх учнів, учитель — лише учнів своїх класів."""
    student = db.get_user(student_id)
    if student is None or student["role"] != "student":
        return False
    scope = scoped_class_ids(user)
    return scope is None or student["class_id"] in scope


def form_class_id():
    """Клас із форми: id існуючого класу або None («без класу»)."""
    class_id = request.form.get("class_id", type=int)
    return class_id if class_id and db.get_class(class_id) else None


def json_body():
    """Тіло JSON-запиту як dict (усе інше — порожній dict)."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def json_int(data, key):
    """Ціле число з JSON або None (bool, рядки, списки тощо не приймаються)."""
    value = data.get(key)
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def bad_request(message):
    return jsonify({"error": message}), 400


def password_too_short(password):
    if len(password) < MIN_PASSWORD:
        flash(f"Пароль має містити щонайменше {MIN_PASSWORD} символів.")
        return True
    return False


# ---------- Склеювальний код XAI: стан учня відтворюється зі спроб (WP6) ----------
# Тут немає формул: рядки БД перетворюються на входи чистих модулів, а їхні записи передаються explain.py.
# Той самий код обслуговує /api/check, сторінки й відтворення «на момент спроби», тож пояснення і рішення
# завжди походять з одного обчислення (F2) і відтворювані (F3). Нічого з обчисленого не зберігається.

def _invariants(params):
    """C-2 (G + S < 1) і C-4 (P(L0) > L*): від них залежить речення E0 про підвищення й зниження оцінки."""
    c2 = params.p_g + params.p_s < 1
    try:
        c4 = c2 and params.p_l0 > student_model.wrong_answer_fixed_point(params)
    except (ValueError, ZeroDivisionError):
        c4 = False
    return {"c2": bool(c2), "c4": bool(c4)}


# Ключі live_config(), що утворюють конфігурацію РІШЕНЬ (D27; xai-design §8.3 (c)): лише вони хешуються.
# Решта ключів — налаштування розгортання (ліміти, чат, драбина підказок, поля пакета, стан ШІ, моделі):
# їх показано на /about-ai, але рішення від них не залежать, тож хеш вони не змінюють.
DECISION_KEYS = ("bkt", "invariants", "theta", "k_tries", "almost_k", "k_cap", "stuck_n", "tie_break", "rules",
                 "catalogue")


def live_config():
    """Поточна конфігурація (E0 і хеш рішень): усі значення читаються з модулів ПІД ЧАС ВИКЛИКУ, не копіями.

    Обчислення теж читають ці константи під час виклику: student_model і selector не прив’язують їх як значення
    аргументів за замовчуванням під час імпорту, тож підміна константи змінює і сторінку, і хеш, і саме рішення
    (тести *_read_at_call_time і test_compute_state_follows_*).
    """
    p = student_model.DEFAULT_PARAMS
    return {
        "bkt": {"p_l0": p.p_l0, "p_t": p.p_t, "p_g": p.p_g, "p_s": p.p_s},
        "invariants": _invariants(p),
        "theta": student_model.MASTERY_THRESHOLD,
        "k_tries": student_model.K_TRIES,
        "almost_k": student_model.ALMOST_K,
        "k_cap": student_model.K_CAP,
        "stuck_n": selector.STUCK_N,
        "tie_break": selector.TIE_BREAK,
        "rules": [list(rule) for rule in selector.RULES],
        "pupil_rules": dict(selector.PUPIL_RULES),          # учнівські тексти правил (показ; не в DECISION_KEYS)
        "catalogue": {rid: {"title": e.get("title"), "error_class": e.get("error_class"),
                            "priority": e.get("priority"), "concepts": list(e.get("concepts") or []),
                            "sources": list(e.get("sources") or []),
                            **({"design_assumption": e["design_assumption"]} if e.get("design_assumption") else {})}
                      for rid, e in sorted(CATALOGUE.items())},
        "max_code": MAX_CODE,
        "max_output": MAX_OUTPUT,
        "max_message": MAX_MESSAGE,
        "max_context": ai_tutor.MAX_CONTEXT,
        "history_limit": ai_tutor.HISTORY_LIMIT,
        "chat_rate": list(CHAT_RATE),
        "hint_levels": dict(ai_tutor.HINT_LEVELS),
        "packet_fields": list(ai_tutor.PACKET_FIELDS),
        "never_sent": list(ai_tutor.NEVER_SENT),
        "llm_enabled": ai_tutor.llm_enabled(),
        "models": list(ai_tutor.configured_models()),
    }


def config_hash(config):
    """Перші 8 hex-символів sha256 канонічного JSON конфігурації рішень (ключі DECISION_KEYS; xai-design §8.3 (c))."""
    decision = {key: config[key] for key in DECISION_KEYS if key in config}
    canonical = json.dumps(decision, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:8]


def _attempt_key(a):
    return (a["created_at"], a["id"])


def compute_state(attempts, concepts, tasks, *, override=None, anchor_attempt_id=None, config_hash_value=None):
    """Стан учня з його спроб (чиста частина build_state; її викликають і тести, і WP9).

    attempts — рядки attempts ⋈ tasks.concept_id (id, task_id, concept_id, passed, code_sha256, origin, created_at);
    concepts — {id, title, position, prereqs}; tasks — {id, concept_id, position, title};
    override — {id, task_id, note} або None. Спроби беруться до anchor_attempt_id включно (префікс).
    """
    ordered = sorted(attempts, key=_attempt_key)
    if anchor_attempt_id is not None:
        ids = [a["id"] for a in ordered]
        if anchor_attempt_id not in ids:
            raise LookupError(f"спроби #{anchor_attempt_id} немає серед спроб учня")
        ordered = ordered[:ids.index(anchor_attempt_id) + 1]
    anchor = ordered[-1]["id"] if ordered else None
    params = student_model.DEFAULT_PARAMS
    theta = student_model.MASTERY_THRESHOLD
    k_tries = student_model.K_TRIES
    if config_hash_value is None:
        config_hash_value = config_hash(live_config())

    ins = [student_model.AttemptIn(id=a["id"], task_id=a["task_id"], concept_id=a["concept_id"],
                                   passed=bool(a["passed"]), code_sha256=a["code_sha256"], origin=a["origin"])
           for a in ordered]
    concept_ids = [c["id"] for c in sorted(concepts, key=lambda c: (c["position"], c["id"]))]
    traces = student_model.traces(concept_ids, ins, params, theta)
    status = student_model.task_status(ins)
    _, all_roles = student_model.observations(ins)          # ролі всіх спроб, зокрема no_concept і legacy
    roles = {r.attempt_id: r.role for r in all_roles}

    def unresolved(t):
        return status.get(t["id"], "new") in ("new", "in_progress")

    tasks_sorted = sorted(tasks, key=lambda t: (t["position"], t["id"]))
    mastery = {}
    for cid in concept_ids:
        own = [t for t in tasks_sorted if t["concept_id"] == cid]
        first = next((t for t in own if unresolved(t)), own[0] if own else None)
        rec = traces[cid].to_record(sum(1 for t in own if unresolved(t)))
        rec.update(
            k_tries=k_tries, almost_k=student_model.ALMOST_K, anchor_attempt_id=anchor,
            first_task_id=first["id"] if first else None,
            attempt_meta=[{"attempt_id": a["id"], "created_at": a["created_at"], "passed": bool(a["passed"])}
                          for a in ordered if a["concept_id"] == cid],
        )
        mastery[cid] = rec

    current = next((a["concept_id"] for a in reversed(ordered) if a["concept_id"] is not None), None)
    inp = selector.SelectorInput(
        concepts=tuple(selector.ConceptInfo(c["id"], c["title"], c["position"], tuple(c["prereqs"]))
                       for c in concepts),
        tasks=tuple(selector.TaskInfo(t["id"], t["concept_id"], t["position"], t["title"]) for t in tasks),
        estimates={cid: traces[cid].estimate for cid in concept_ids},
        task_status=status,
        current_concept_id=current,
        trailing_failures=student_model.trailing_failures(traces[current]) if current else 0,
        override=selector.Override(override["id"], override["task_id"], override.get("note") or "")
        if override else None,
        anchor_attempt_id=anchor,
        config_hash=config_hash_value,
    )
    decision = selector.select_next(inp, threshold=theta, stuck_n=selector.STUCK_N)
    return {
        "attempts": ordered,
        "traces": traces,
        "status": status,
        "roles": roles,
        "decision": decision,
        "titles": {"concepts": {c["id"]: c["title"] for c in concepts},
                   "tasks": {t["id"]: t["title"] for t in tasks}},
        "concepts": sorted(concepts, key=lambda c: (c["position"], c["id"])),
        "tasks": tasks_sorted,
        "records": {"mastery": mastery, "decision": decision.to_dict()},
    }


def content_structure():
    """Поняття (з передумовами) і всі завдання з БД у формі входів compute_state."""
    prereqs = db.concept_prereqs()
    concepts = [{"id": c["id"], "title": c["title"], "position": c["position"], "topic_id": c["topic_id"],
                 "prereqs": prereqs.get(c["id"], [])} for c in db.list_concepts()]
    tasks = [dict(t) for t in db.list_all_tasks()]
    return concepts, tasks


def build_state(user_id, anchor_attempt_id=None):
    """Повний стан учня на момент спроби anchor_attempt_id (None — зараз); LookupError, якщо спроби немає."""
    concepts, tasks = content_structure()
    attempts = [dict(a) for a in db.list_attempts(user_id)]
    return compute_state(attempts, concepts, tasks, override=override_for(user_id, attempts, anchor_attempt_id),
                         anchor_attempt_id=anchor_attempt_id)


def override_for(user_id, attempts, anchor_attempt_id):
    """Призначення вчителя (R-T), що діяло на момент стану: зараз — чинне; на спробі — те, що діяло тоді (F3)."""
    if anchor_attempt_id is None:
        row = db.active_override(user_id)
    else:
        anchor = next((a for a in attempts if a["id"] == anchor_attempt_id), None)
        row = db.override_as_of(user_id, anchor["id"], anchor["created_at"]) if anchor else None
    return {"id": row["id"], "task_id": row["task_id"], "note": row["note"]} if row else None


def default_foils(state, viewing_task_id=None):
    """Типові «чому не» (xai-design §5.6): завдання, яке учень переглядає, і перше завдання наступного поняття."""
    rec = state["records"]["decision"]
    excluded = {x["task_id"] for x in rec["excluded"]}
    foils = []
    if viewing_task_id is not None and viewing_task_id != rec["task_id"] and viewing_task_id in excluded:
        foils.append(viewing_task_id)
    if rec["concept_id"] is not None:
        order = [c["id"] for c in state["concepts"]]
        pos = order.index(rec["concept_id"])
        if pos + 1 < len(order):
            nxt = next((t["id"] for t in state["tasks"] if t["concept_id"] == order[pos + 1]), None)
            if nxt is not None and nxt in excluded and nxt not in foils:
                foils.append(nxt)
    return tuple(foils[:2])


def make_submission(task, tests, code, results):
    """Подання для вердикту й діагностики (очікувані виводи — лише на сервері)."""
    return misconceptions.Submission(
        task_id=task["id"], concept_id=task["concept_id"], code=code,
        results=tuple(misconceptions.TestResult(ok=r["ok"], output=r["output"], error=r["error"],
                                                timeout=r["timeout"]) for r in results),
        expected=tuple(t["expected"] for t in tests),
        visible=tuple(bool(t["visible"]) for t in tests),
        stdins=tuple(str(t.get("stdin") or "") for t in tests),
    )


def diagnoses_for(submission):
    """Діагнози E4 (за пріоритетом) з текстом для учня. Завдання без поняття — поза моделлю (D20): без E4."""
    if submission.concept_id is None:
        return []
    return [dict(d.to_dict(), student_text=misconceptions.student_text(d))
            for d in misconceptions.diagnose(submission, CATALOGUE)]


def attempt_diagnoses(attempt, task):
    """Діагнози збереженої спроби — той самий шлях і ті самі обрізані виводи (db.stored_results), що й у /api/check."""
    if attempt["passed"] or attempt["origin"] != "check":
        return []
    results = json.loads(attempt["results_json"] or "[]")
    tests = db.task_tests(task)
    if len(results) != len(tests):          # тести завдання змінилися після спроби: розбір неможливий
        return []
    return diagnoses_for(make_submission(task, tests, attempt["code"], results))


# ---------- Вхід ----------

@app.route("/")
def index():
    if g.user is None:
        return redirect(url_for("login"))
    return redirect(url_for(g.user["role"]))  # student / teacher / admin


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = db.get_user_by_username(request.form.get("username", "").strip())
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session.clear()  # нова сесія: новий CSRF-токен (захист від фіксації сесії)
            session["user_id"] = user["id"]
            return redirect(url_for("index"))
        flash("Неправильний логін або пароль.")
        return redirect(url_for("login"))

    if g.user:
        return redirect(url_for("index"))
    return render_template("login.html", demo=os.getenv("INS_DEMO") == "1")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- Прозорість: «Як працює ШІ» (E0) і сповіщення про ШІ ----------

@app.route("/about-ai")
def about_ai():
    """Публічна сторінка: розділи з живої конфігурації (учнівський рівень + «докладніше» для вчителів і батьків)."""
    config = live_config()
    digest = config_hash(config)
    return render_template("about_ai.html", pupil=explain.about_ai(config, "student"),
                           teacher={s["id"]: s for s in explain.about_ai(config, "teacher", digest)},
                           config_hash=digest)


@app.route("/ai-notice")
def ai_notice():
    if g.user is None:
        return redirect(url_for("login"))
    return render_template("ai_notice.html", sentences=explain.ai_notice(live_config()))


@app.route("/ai-notice/ack", methods=["POST"])
def ai_notice_ack():
    if g.user is None:
        return redirect(url_for("login"))
    db.ack_ai_notice(g.user["id"])
    return redirect(url_for("index"))


# ---------- Учень ----------

@app.route("/student")
@role_required("student")
def student():
    """Відкрита модель учня: рівень кожної теми з «Чому?» (E1) і «Що далі?» (E3) та рекомендація (E2)."""
    state = build_state(g.user["id"])
    titles, decision = state["titles"], state["records"]["decision"]
    concepts_by_topic = {}
    for c in state["concepts"]:
        rec = state["records"]["mastery"][c["id"]]
        concepts_by_topic.setdefault(c["topic_id"], []).append({
            "title": c["title"],
            "e1": explain.explain_mastery(rec, titles, "student"),
            "e3": explain.explain_next_step(rec, titles, "student"),
        })
    recommended = explain.explain_decision(decision, titles, "student", default_foils(state))
    next_task = db.get_task(decision["task_id"]) if decision["task_id"] is not None else None
    return render_template("student.html", progress=db.get_progress(g.user["id"]),
                           concepts_by_topic=concepts_by_topic, recommended=recommended, next_task=next_task)


RESOLVED = ("solved", "failed_out")      # завдання завершене: має спостереження (student_model.task_status)
TASK_STATUS_ICONS = {"solved": "✓", "failed_out": "✗", "in_progress": "…", "new": ""}


def hidden_tests_note(n):
    """«Ще 2 приховані перевірки…» — лише кількість, без вхідних даних і відповідей."""
    if not n:
        return ""
    forms = ("прихована перевірка", "приховані перевірки", "прихованих перевірок")
    return f"Ще {n} {explain.plural_uk(n, forms)}: очікувані відповіді не показуються."


@app.route("/course/<int:topic_id>")
@role_required("student")
def course(topic_id):
    topic = db.get_topic(topic_id) or abort(404)
    tasks = db.list_tasks(topic_id)
    done = db.done_task_ids(g.user["id"])
    state = build_state(g.user["id"])
    decision = state["records"]["decision"]

    # ?task=... — обране завдання; інакше рекомендоване (якщо воно з цього курсу), інакше перше невиконане
    task_id = request.args.get("task", type=int)
    task = next((t for t in tasks if t["id"] == task_id), None)
    if task is None:
        task = next((t for t in tasks if t["id"] == decision["task_id"]), None)
    if task is None and tasks:
        task = next((t for t in tasks if t["id"] not in done), tasks[0])

    tests = db.task_tests(task) if task else []
    return render_template(
        "course.html",
        topic=topic,
        tasks=tasks,
        task=task,
        done=done,
        status={t["id"]: state["status"].get(t["id"], "new") for t in tasks},
        icons=TASK_STATUS_ICONS,
        reasons=explain.task_reasons(decision, state["titles"], "student"),
        hidden_note=hidden_tests_note(sum(1 for t in tests if not t["visible"])),
        # браузеру потрібні вхідні дані ВСІХ тестів, а очікуваний вивід — лише видимих
        test_inputs=[t["stdin"] for t in tests],
        examples=[{"stdin": t["stdin"], "expected": t["expected"]} for t in tests if t["visible"]],
        history=tutor_history(db.get_chat_history(g.user["id"], topic_id=topic_id), "student"),
        max_context=MAX_CONTEXT,
        max_code=MAX_CODE,
        max_output=MAX_OUTPUT,
    )


@app.route("/api/chat", methods=["POST"])
@role_required("student")
def chat():
    limit, window = CHAT_RATE
    too_many = jsonify({"error": f"Забагато запитів: не більше {limit} повідомлень за {window} секунд. "
                                 "Зачекайте трохи."}), 429
    if db.chat_count_since(g.user["id"], window) >= limit:          # швидка відмова до розбору запиту
        return too_many
    data = json_body()
    message = data.get("message")
    if message is not None and not isinstance(message, str):
        return bad_request("Повідомлення має бути текстом.")
    message = (message or "").strip()
    if not message:
        return bad_request("Порожнє повідомлення")
    if len(message) > MAX_MESSAGE:
        return bad_request(f"Повідомлення задовге (максимум {MAX_MESSAGE} символів).")
    code, output = data.get("code", ""), data.get("output", "")
    if not isinstance(code, str) or not isinstance(output, str):
        return bad_request("Код і вивід мають бути текстом.")

    # Робоча область: курс і завдання цього курсу (код і вивід потрапляють у пакет лише разом із завданням)
    topic_id, task_id = json_int(data, "topic_id"), json_int(data, "task_id")
    topic = db.get_topic(topic_id) if topic_id is not None else None
    task = db.get_task(task_id) if task_id is not None else None
    if topic is None or task is None or task["topic_id"] != topic["id"]:
        task = None
    topic_id = topic["id"] if topic else None

    packet, guard_ctx = tutor_inputs(g.user, task, code, output)
    # історія лише цього курсу (чати інших курсів моделі не надсилаються)
    history = [h for h in db.get_chat_history(g.user["id"], limit=ai_tutor.HISTORY_LIMIT, topic_id=topic_id)
               if h["topic_id"] == topic_id]
    # S-20: підрахунок і резервування — одна транзакція (заглушка), інакше паралельні запити обходять ліміт
    chat_id = db.reserve_chat(g.user["id"], limit, window, message, topic_id, task["id"] if task else None)
    if chat_id is None:
        return too_many
    try:
        record = ask_tutor(message, packet, history, guard_ctx)
    except BaseException:
        db.drop_chat(chat_id)
        raise
    db.complete_chat(chat_id, record)
    # учню — без самооцінки ШІ, заблокованого тексту, моделі й пакета (§7.8)
    return jsonify({"tutor": ai_tutor.student_view(record),
                    "explanation": explain.explain_tutor_reply(record, "student").to_dict()})


def tutor_inputs(user, task, code, output):
    """Пакет доказів і контекст запобіжників для тьютора — з того самого стану, що й перевірка (§7.1).

    Ідентифікатори учня в пакет не потрапляють; ім’я користувача йде лише в known_names для редагування.
    h — попередні звернення до тьютора щодо цього завдання, f — невдалі подання (ролі try і obs_incorrect).
    """
    known = [user["username"]]
    if task is None:
        packet = ai_tutor.build_packet(task=None, concept=None, mastery=None, check=None, diagnoses=[], hints=[],
                                       examples=[], code="", output="", allowed_level=1)
        return packet, {"reference_solution": None, "hidden_expected": [], "known_names": known}

    state = build_state(user["id"])
    concept_id = task["concept_id"]
    concept = mastery = None
    if concept_id is not None and concept_id in state["records"]["mastery"]:
        concept = {"title": state["titles"]["concepts"].get(concept_id)}
        rec = state["records"]["mastery"][concept_id]
        mastery = {"label": explain.LEVEL_LABELS[rec["level"]], "k": rec.get("k"), "k_tries": rec.get("k_tries"),
                   "pool_short": bool(rec.get("pool_short"))}
    own = [a for a in state["attempts"] if a["task_id"] == task["id"]]
    last = own[-1] if own else None
    diags = attempt_diagnoses(last, task) if last else []
    check = None
    if last is not None:
        results = json.loads(last["results_json"] or "[]")
        if last["passed"]:
            status = "passed"
        elif any(not r["ok"] or r["timeout"] for r in results):
            status = "runtime_error"
        else:
            status = "wrong_output"
        check = {"status": status, "error_class": diags[0]["error_class"] if diags else None}
    failed = sum(1 for a in own if state["roles"].get(a["id"]) in ("try", "obs_incorrect"))
    prior = sum(1 for h in db.get_chat_history(user["id"], topic_id=task["topic_id"]) if h["task_id"] == task["id"])
    tests = db.task_tests(task)
    packet = ai_tutor.build_packet(
        task={"title": task["title"], "statement": task["body"]}, concept=concept, mastery=mastery, check=check,
        diagnoses=diags, hints=db.task_hints(task),
        examples=[{"stdin": t["stdin"], "expected": t["expected"]} for t in tests if t["visible"]],
        code=code, output=output, allowed_level=guards.allowed_hint_level(prior, failed),
    )
    guard_ctx = {"reference_solution": task["reference_solution"],
                 "hidden_expected": [t["expected"] for t in tests if not t["visible"]],
                 "known_names": known}
    return packet, guard_ctx


def tutor_history(items, audience):
    """Історія чату для сторінки: E5 для потрібної аудиторії (учень не отримує сирого запису)."""
    out = []
    for item in items:
        e5 = explain.explain_tutor_reply(item["xai"], audience)
        if audience == "student":
            out.append({"user_message": item["user_message"], "explanation": e5.to_dict()})
        else:
            out.append(dict(item, e5=e5))
    return out


def clean_results(results, expected_count):
    """Перевіряє результати запуску тестів із браузера: список із expected_count об'єктів потрібної форми.

    Повертає (список, None) або (None, повідомлення про помилку).
    """
    if not isinstance(results, list) or len(results) != expected_count:
        return None, "Неповні результати перевірки."
    clean = []
    for r in results:
        if (not isinstance(r, dict)
                or not isinstance(r.get("ok"), bool) or not isinstance(r.get("timeout"), bool)
                or not isinstance(r.get("output"), str) or not isinstance(r.get("error"), str)
                or len(r["output"]) > MAX_OUTPUT or len(r["error"]) > MAX_OUTPUT):
            return None, "Некоректні результати перевірки."
        clean.append({key: r[key] for key in ("ok", "output", "error", "timeout")})
    return clean, None


@app.route("/api/check", methods=["POST"])
@role_required("student")
def check_task():
    """Перевіряє результати запуску всіх тестів завдання (код виконується в браузері через Pyodide)."""
    data = json_body()
    task_id = json_int(data, "task_id")
    task = db.get_task(task_id) if task_id is not None else None
    if task is None:
        return jsonify({"error": "Завдання не знайдено"}), 404

    code = data.get("code")
    if not isinstance(code, str) or len(code) > MAX_CODE:
        return bad_request("Код задовгий або має неправильний формат.")
    tests = db.task_tests(task)
    results, problem = clean_results(data.get("results"), len(tests))
    if problem:
        return bad_request(problem)

    # Вердикт — одна нормалізація з діагностикою E4 (misconceptions.normalize_output); порожній expected = «без помилок».
    # Вердикт — за повним виводом; діагноз E4 нижче — за збереженим (обрізаним), як і під час відтворення.
    submission = make_submission(task, tests, code, results)
    passed = misconceptions.is_passed(submission)
    attempt_id = db.add_attempt(g.user["id"], task["id"], code, results, passed)

    if passed:
        message = "✅ Правильно! Завдання зараховано."
    elif any(not r["ok"] or r["timeout"] for r in results):
        message = "❌ Програма завершилася з помилкою. Спитай тьютора, що не так."
    else:
        message = "❌ Вивід не збігається з очікуваним. Перевір умову або спитай тьютора."

    course_progress = next(
        p for p in db.get_progress(g.user["id"]) if p["id"] == task["topic_id"]
    )

    # Пояснення — з того самого стану, що й рішення: відтворення на момент щойно записаної спроби (F2/F3)
    state = build_state(g.user["id"], attempt_id)
    titles, decision = state["titles"], state["records"]["decision"]
    concept_id = task["concept_id"]
    explanations = {"e4": None, "e1": None, "e3": None}
    if concept_id is not None:                # завдання вчителя — поза моделлю учня (D20)
        if not passed:
            # E4 -- з тих самих обрізаних результатів, що збережено у спробі: відтворення дає той самий діагноз (R1-025)
            stored = make_submission(task, tests, code, db.stored_results(results))
            explanations["e4"] = explain.explain_diagnoses(diagnoses_for(stored), CATALOGUE, "student").to_dict()
        mastery = state["records"]["mastery"][concept_id]
        explanations["e1"] = explain.explain_mastery(mastery, titles, "student").to_dict()
        explanations["e3"] = explain.explain_next_step(mastery, titles, "student").to_dict()
    explanations["e2"] = explain.explain_decision(decision, titles, "student",
                                                  default_foils(state, task["id"])).to_dict()
    nxt = None
    if decision["task_id"] is not None:
        next_task = db.get_task(decision["task_id"])
        nxt = {"task_id": next_task["id"], "title": next_task["title"],
               "url": url_for("course", topic_id=next_task["topic_id"], task=next_task["id"])}
    return jsonify({"passed": passed, "message": message, "progress": course_progress,
                    "attempt_id": attempt_id, "explanations": explanations, "next": nxt})


# ---------- Вчитель ----------

@app.route("/teacher")
@role_required("teacher", "admin")
def teacher():
    scope = scoped_class_ids(g.user)                          # None — усі класи (адмін)
    class_id = request.args.get("class_id", type=int)        # фільтр за класом
    student_id = request.args.get("student_id", type=int)    # історія чату учня
    if student_id and not can_view_student(g.user, student_id):
        abort(404)
    selected = db.get_user(student_id) if student_id else None
    students = db.list_students(class_id, class_ids=scope)   # лише учні, яких бачить користувач
    concepts, all_tasks = content_structure()
    matrix, typical = class_overview(students, concepts, all_tasks)
    return render_template(
        "teacher.html",
        classes=db.list_classes(scope),
        class_id=class_id,
        students=students,
        topics=db.list_topics(),
        tasks={t["id"]: db.list_tasks(t["id"]) for t in db.list_topics()},
        progress=db.progress_table([s["id"] for s in students]),
        concepts=concepts,
        matrix=matrix,
        typical=typical,
        catalogue=CATALOGUE,
        class_labels=explain.CLASS_LABELS,
        level_labels=explain.LEVEL_LABELS,
        selected=selected,
        history=tutor_history(db.get_chat_history(student_id), "teacher") if selected else [],
    )


def class_overview(students, concepts, tasks):
    """Матриця «учень × поняття» (рівень, P(L), прапорці) і «Типові помилки» — головні діагнози невдалих спроб.

    Усе відтворюється зі спроб тими самими функціями, що й для учня (build_state / attempt_diagnoses).
    """
    task_by_id = {t["id"]: t for t in tasks}
    attempts = db.list_attempts_for([s["id"] for s in students])
    matrix, typical = {}, Counter()
    for s in students:
        rows = [dict(a) for a in attempts[s["id"]]]
        # те саме рішення, що отримує учень: з чинним призначенням учителя (R-T), якщо воно є (рев’ю WP8, m2)
        state = compute_state(rows, concepts, tasks, override=override_for(s["id"], rows, None))
        mastery, decision = state["records"]["mastery"], state["records"]["decision"]
        flags = list(decision["flags"])
        flags += [f"pool_short:{cid}" for cid, m in mastery.items()
                  if m["pool_short"] and m["level"] not in ("mastered", "not_started")]
        matrix[s["id"]] = {"mastery": mastery, "flags": flags}
        for a in rows:
            task = task_by_id.get(a["task_id"])
            diags = attempt_diagnoses(a, task) if task else []
            if diags:
                typical[diags[0]["rule_id"]] += 1
    return matrix, typical.most_common()


@app.route("/teacher/student/<int:user_id>")
@role_required("teacher", "admin")
def teacher_student(user_id):
    """Трасування учня (xai-design §10.4): E1 з повною трасою, рішення E2, усі спроби з ролями та діагнозами E4."""
    if not can_view_student(g.user, user_id):
        abort(404)
    pupil = db.get_user(user_id)
    state = build_state(user_id)
    at = request.args.get("at", type=int)
    try:
        at_state = build_state(user_id, at) if at is not None else state
    except LookupError:
        abort(404)
    titles = state["titles"]
    task_by_id = {t["id"]: t for t in state["tasks"]}
    after = {}                                   # P(L) після кожної врахованої спроби (з трас)
    for rec in state["records"]["mastery"].values():
        for step in rec["steps"]:
            after[step["attempt_id"]] = step["after"]
    attempts = []
    for a in state["attempts"]:
        task = task_by_id.get(a["task_id"])
        diags = attempt_diagnoses(a, task) if task else []
        attempts.append({
            "row": a, "task": task, "role": state["roles"][a["id"]], "after": after.get(a["id"]),
            "e4": explain.explain_diagnoses(diags, CATALOGUE, "teacher") if not a["passed"] and a["origin"] == "check"
            and task and task["concept_id"] else None,
            "results": json.loads(a["results_json"] or "[]"),
            "tests": db.task_tests(task) if task else [],
        })
    concepts = [{"concept": c,
                 "e1": explain.explain_mastery(state["records"]["mastery"][c["id"]], titles, "teacher"),
                 "e3": explain.explain_next_step(state["records"]["mastery"][c["id"]], titles, "teacher")}
                for c in state["concepts"]]
    decision = explain.explain_decision(at_state["records"]["decision"], at_state["titles"], "teacher",
                                        default_foils(at_state))
    return render_template("teacher_student.html", pupil=pupil, concepts=concepts, attempts=attempts,
                           decision=decision, at=at, roles_help=explain.ROLE_LABELS,
                           overrides=[dict(o, done=state["status"].get(o["task_id"]) in RESOLVED)
                                      for o in db.list_overrides(user_id)],
                           assignable=db.list_all_tasks(), max_note=MAX_NOTE,
                           history=tutor_history(db.get_chat_history(user_id), "teacher"))


@app.route("/teacher/student/<int:user_id>/assign", methods=["POST"])
@role_required("teacher", "admin")
def assign_task(user_id):
    """Призначення завдання учневі свого класу (R-T): змінює рішення, але не оцінки; записується в журнал."""
    if not can_view_student(g.user, user_id):
        abort(404)
    task = db.get_task(request.form.get("task_id", type=int) or 0)
    note = request.form.get("note", "").strip()
    if task is None:
        flash("Оберіть завдання зі списку.")
    elif len(note) > MAX_NOTE:
        flash(f"Коментар задовгий (максимум {MAX_NOTE} символів).")
    elif build_state(user_id)["status"].get(task["id"]) in RESOLVED:
        # R-T для завершеного завдання ніколи не спрацює, а чинне призначення було б скасоване (рев’ю WP8, m1)
        flash(f"Завдання «{task['title']}» учень уже завершив (розв’язав або вичерпав спроби), тож воно не змінило б "
              "рекомендацію. Призначення не збережено.")
    else:
        db.add_override(user_id, task["id"], g.user["id"], note)
        flash(f"Завдання «{task['title']}» призначено.")
    return redirect(url_for("teacher_student", user_id=user_id))


@app.route("/teacher/overrides/<int:override_id>/cancel", methods=["POST"])
@role_required("teacher", "admin")
def cancel_task_override(override_id):
    override = db.get_override(override_id) or abort(404)
    if not can_view_student(g.user, override["student_id"]):
        abort(404)
    if db.cancel_override(override_id, g.user["id"]):
        flash("Призначення скасовано.")
    else:
        flash("Це призначення вже скасовано.")
    return redirect(url_for("teacher_student", user_id=override["student_id"]))


def _csv_cell(value):
    """Клітинка CSV без виконання формул у Excel: початок із = + - @ екранується апострофом."""
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@app.route("/teacher/export.csv")
@role_required("teacher", "admin")
def export_csv():
    """Експорт для вчителя (D20 п. 4): лише мітка рівня й оцінка за кожним поняттям; без коду й текстів чату."""
    students = db.list_students(class_ids=scoped_class_ids(g.user))
    concepts, tasks = content_structure()
    digest = config_hash(live_config())
    attempts = db.list_attempts_for([s["id"] for s in students])
    out = io.StringIO()
    out.write(chr(0xFEFF))                                        # BOM: Excel відкриває UTF-8 правильно
    writer = csv.writer(out, delimiter=";", lineterminator="\r\n")
    writer.writerow(["клас", "учень", "поняття", "рівень", "оцінка", "хеш конфігурації"])
    for s in students:
        state = compute_state([dict(a) for a in attempts[s["id"]]], concepts, tasks, config_hash_value=digest)
        for c in state["concepts"]:
            rec = state["records"]["mastery"][c["id"]]
            writer.writerow([_csv_cell(s["class_name"]), _csv_cell(s["username"]), _csv_cell(c["title"]),
                             explain.LEVEL_LABELS[rec["level"]], explain.fmt_num(rec["estimate"]), digest])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="rivni-uchniv.csv"'})


@app.route("/teacher/students/<int:user_id>/class", methods=["POST"])
@role_required("teacher", "admin")
def assign_class(user_id):
    if not can_view_student(g.user, user_id):
        abort(404)
    user = db.get_user(user_id)
    new_class_id = form_class_id()
    scope = scoped_class_ids(g.user)
    # учитель переводить лише між своїми класами (або «без класу»)
    if scope is not None and new_class_id is not None and new_class_id not in scope:
        flash("Можна переводити учнів лише до своїх класів.")
    else:
        db.set_user_class(user_id, new_class_id)
        flash(f"Учня «{user['username']}» переведено.")
    return redirect(request.referrer or url_for("teacher"))


@app.route("/teacher/topics", methods=["POST"])
@role_required("teacher", "admin")
def add_topic():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title:
        flash("Назва курсу не може бути порожньою.")
    elif db.add_topic(title, description):
        flash(f"Курс «{title}» додано.")
    else:
        flash("Курс із такою назвою вже існує.")
    return redirect(url_for("teacher"))


@app.route("/teacher/tasks", methods=["POST"])
@role_required("teacher", "admin")
def add_task():
    topic = db.get_topic(request.form.get("topic_id", type=int) or 0)
    title = request.form.get("title", "").strip()
    if topic is None or not title:
        flash("Оберіть курс і вкажіть назву завдання.")
    else:
        db.add_task(
            topic["id"],
            title,
            request.form.get("body", "").strip(),
            request.form.get("starter_code", ""),
            request.form.get("expected_output", ""),
        )
        flash(f"Завдання «{title}» додано до курсу «{topic['title']}».")
    return redirect(url_for("teacher"))


# ---------- Адмін ----------

@app.route("/admin")
@role_required("admin")
def admin():
    edit_id = request.args.get("edit", type=int)  # ?edit=... — відкрити форму редагування
    users = db.list_users()
    return render_template(
        "admin.html",
        users=users,
        teachers=[u for u in users if u["role"] == "teacher"],
        classes=db.list_classes(),
        stats=db.stats(),
        roles=ROLES,
        edit_user=db.get_user(edit_id) if edit_id else None,
    )


@app.route("/admin/users", methods=["POST"])
@role_required("admin")
def admin_create_user():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    role = request.form.get("role", "student")
    if not username or not password or role not in ROLES:
        flash("Заповніть усі поля коректно.")
    elif password_too_short(password):
        pass
    elif db.create_user(username, password, role, form_class_id()):
        flash(f"Користувача «{username}» створено.")
    else:
        flash("Такий логін уже зайнятий.")
    return redirect(url_for("admin"))


@app.route("/admin/users/<int:user_id>/edit", methods=["POST"])
@role_required("admin")
def admin_edit_user(user_id):
    user = db.get_user(user_id) or abort(404)
    username = request.form.get("username", "").strip()
    role = request.form.get("role", user["role"])
    password = request.form.get("password")
    if user_id == g.user["id"]:
        role = user["role"]  # власну роль змінювати не можна, щоб не втратити доступ

    if not username or role not in ROLES:
        flash("Заповніть усі поля коректно.")
        return redirect(url_for("admin", edit=user_id))
    if password and password_too_short(password):
        return redirect(url_for("admin", edit=user_id))
    if not db.update_user(user_id, username, role, form_class_id(), password):
        flash("Такий логін уже зайнятий.")
        return redirect(url_for("admin", edit=user_id))

    flash(f"Дані користувача «{username}» збережено.")
    return redirect(url_for("admin"))


@app.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@role_required("admin")
def admin_delete_user(user_id):
    if user_id == g.user["id"]:
        flash("Не можна видалити власний акаунт.")
    else:
        db.delete_user(user_id)
        flash("Користувача видалено.")
    return redirect(url_for("admin"))


@app.route("/admin/classes", methods=["POST"])
@role_required("admin")
def admin_add_class():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Вкажіть назву класу.")
    elif db.add_class(name):
        flash(f"Клас «{name}» створено.")
    else:
        flash("Такий клас уже існує.")
    return redirect(url_for("admin"))


@app.route("/admin/classes/<int:class_id>/teacher", methods=["POST"])
@role_required("admin")
def admin_set_class_teacher(class_id):
    cls = db.get_class(class_id) or abort(404)
    teacher_id = request.form.get("teacher_id", type=int)
    if teacher_id is None:
        db.set_class_teacher(class_id, None)
        flash(f"У класу «{cls['name']}» тепер немає вчителя.")
    else:
        teacher = db.get_user(teacher_id)
        if teacher is None or teacher["role"] != "teacher":
            flash("Учителем класу може бути лише користувач із роллю teacher.")
        else:
            db.set_class_teacher(class_id, teacher_id)
            flash(f"Учитель класу «{cls['name']}»: {teacher['username']}.")
    return redirect(url_for("admin"))


@app.route("/admin/classes/<int:class_id>/delete", methods=["POST"])
@role_required("admin")
def admin_delete_class(class_id):
    db.delete_class(class_id)
    flash("Клас видалено. Його учні залишилися без класу.")
    return redirect(url_for("admin"))


# ---------- Запуск ----------

@app.cli.command("init-db")
def init_db_command():
    """Створює таблиці та тестові дані (flask --app app init-db)."""
    db.init_db()
    print("БД ініціалізовано:", db.DB_PATH)


if __name__ == "__main__":
    db.init_db()
    app.run(debug=debug_enabled())
