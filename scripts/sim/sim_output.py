"""Виходи WP9: results.json, sim_macros.tex, sim_tables.tex (+ sim_tables_extra.tex для описових «should»-таблиць).

Конвенція чисел у макросах (документується й у заголовку файлу): макрос -- ГОЛЕ число; десяткова кома пишеться як
`{,}` (однаково працює в тексті й у формулах з icomma); знак відсотка додає проза без пробілу: `\\SimReplayEq\\%`.
Відсотки усікаються (не округлюються вгору): `100{,}0` означає, що збіг справді повний.
Таблиці (D51, D56, D57): довгі таблиці в тексті (longtable): підпис і мітка в першій шапці, шапка повторюється після
`\\tablecontinued`, клітинки шапки `\\thd{...}`, примітки після таблиці, поля клітинок~– з класу (2 pt).
Усе синтетичне: жодних тверджень про реальних учнів.
"""
import dataclasses
import json
import math

import sim_metrics
from sim_metrics import pct, student_model

HEADER = [
    "% ЗГЕНЕРОВАНО — НЕ РЕДАГУВАТИ ВРУЧНУ.",
    "% Команда: python scripts/sim/simulate_learners.py --seed {seed} --learners {learners} --out materials/data/sim/",
    "%   (зміст: {content}, sha256 {sha}…; результати — materials/data/sim/results.json).",
    "% СИНТЕТИЧНІ учні: числа описують технічну перевірку вірності пояснень, а не реальних учнів.",
]


def dumps(results: dict) -> str:
    return json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def num(n: int) -> str:
    """Ціле число; групи по три цифри через тонкий пропуск, якщо цифр більше чотирьох."""
    return f"{n:,}".replace(",", "\\,") if n >= 10000 else str(n)


def dec(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}".replace(".", "{,}")


def _header(results: dict) -> list[str]:
    return [h.format(seed=results["seed"], learners=results["learners"], content=results["content"]["file"],
                     sha=results["content"]["sha256"][:12]) for h in HEADER]


def pct_up(part: int, total: int) -> str:
    """Частка прогалини (непокритого): одна цифра після коми, округлення ВГОРУ, щоб прогалину не применшити."""
    if total == 0 or part == 0:
        return "0{,}0"
    value = math.ceil(part / total * 1000) / 10
    return f"{value:.1f}".replace(".", "{,}")


def unperturbed(con: dict) -> tuple[list[str], int, int]:
    """(причини без визначеного збурення, їхні виключення, усі виключення, що траплялися) -- R1-009."""
    untested = sorted(r for r, i in con["by_reason"].items() if not i["checked"])
    seen = sum(i["seen"] for i in con["by_reason"].values())
    return untested, sum(con["by_reason"][r]["seen"] for r in untested), seen


def macro_values(results: dict) -> dict:
    m = results["metrics"]
    rep, e3, con, txt, lab = (m["replay_equality"], m["e3_counterfactual"], m["contrastive"],
                              m["student_text"], m["label_stability"])
    untested, gap, seen = unperturbed(con)
    pol = results["extras"]["policy_comparison"]
    a, f = pol["adaptive"], pol["fixed"]
    if a["learners"] != f["learners"]:
        raise ValueError("порівняння порядків: різна кількість учнів у політиках")
    return {
        "SimLearners": num(results["learners"]),
        "SimDecisions": num(m["decisions"]),
        "SimReplayEq": pct(rep["equal"], rep["total"]),
        "SimCfAccuracy": pct(e3["correct"], e3["checked"]),
        "SimContrastiveOk": pct(con["holds"], con["checked"]),
        "SimLabelFlips": dec(lab["downgrades_per_observed_learner_concept"]),
        "SimTextViolations": num(txt["violations"]),
        # R1-009: причини виключення без визначеного збурення (F4 для них не перевірялася)
        "SimReasonsSeen": num(len(con["by_reason"])),
        "SimUnperturbedReasons": num(len(untested)),
        "SimUnperturbedExclusions": num(gap),
        "SimExclusionsSeen": num(seen),
        "SimUnperturbedPct": pct_up(gap, seen),
        # R1-031: покриття пар «учень -- поняття» і величини порівняння порядків (extras.policy_comparison)
        "SimPairsObserved": num(lab["learner_concepts_observed"]),
        "SimPairsTotal": num(lab["learner_concepts"]),
        "SimPairsObservedPct": pct(lab["learner_concepts_observed"], lab["learner_concepts"]),
        "SimPolicyLearners": num(a["learners"]),
        "SimAdaptiveEndRThree": num(a["end_reasons"].get("R-3", 0)),
        "SimAdaptiveEndRThreeFirst": num(a["end_r3_first_concept"]),
        "SimAdaptiveOneConcept": num(a["learners_one_concept_only"]),
        "SimAdaptiveMasteredShare": dec(a["mean_share_mastered_by_estimate"]),
        "SimFixedMasteredShare": dec(f["mean_share_mastered_by_estimate"]),
    }


def macros_tex(results: dict) -> str:
    lines = _header(results) + [
        "% Конвенція: макрос — голе число; десяткова кома записана як {,}; знак відсотка додає проза",
        "% без пробілу (\\SimReplayEq\\%). Відсотки усічені, а не округлені: 100{,}0 означає повний збіг.",
        "% \\SimLabelFlips — середня кількість зниження мітки рівня на пару «учень — поняття», що мала спостереження.",
        "% \\SimUnperturbedPct — частка прогалини, округлена ВГОРУ (не усічена), щоб її не применшити.",
        "% \\SimReasonsSeen — причин виключення, що траплялися; \\SimUnperturbedReasons — з них без визначеного збурення;",
        "%   \\SimUnperturbedExclusions з \\SimExclusionsSeen — виключень із такими причинами з усіх виключень рішень.",
        "% \\SimPairsObserved з \\SimPairsTotal (\\SimPairsObservedPct) — пар «учень — поняття» з хоча б одним врахованим",
        "%   спостереженням (основний прогін, змішана політика).",
        "% Порівняння порядків (\\SimPolicyLearners учнів у кожній політиці): \\SimAdaptiveEndRThree адаптивних сеансів",
        "%   закінчило правило R-3, з них \\SimAdaptiveEndRThreeFirst — у першій темі програми (повторювати нічого, учня",
        "%   передано вчителеві); \\SimAdaptiveOneConcept учнів спробували лише одне поняття; середня частка тем,",
        "%   опанованих за оцінкою: \\SimAdaptiveMasteredShare (адаптивний) і \\SimFixedMasteredShare (фіксований).",
        "",
    ]
    lines += [f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macro_values(results).items()]
    return "\n".join(lines) + "\n"


def _row(*cells) -> str:
    return " & ".join(cells) + " \\\\ \\hline"


def _longtable(spec: str, caption: str, label: str, head: tuple, rows: list[str]) -> list[str]:
    """Довга таблиця в тексті: підпис і мітка в першій шапці, рядок шапки (\\thd) повторюється після
    «Продовж. табл.» (\\tablecontinued)."""
    head_line = "  " + _row(*("\\thd{" + h + "}" for h in head))
    return (["\\begin{longtable}{" + spec + "}", "  \\caption{" + caption + "}\\label{" + label + "}\\\\",
             "  \\hline", head_line, "  \\endfirsthead", "  \\tablecontinued{" + str(len(head)) + "}", "  \\hline",
             head_line, "  \\endhead"] + rows + ["\\end{longtable}"])


def _notes(text: str) -> str:
    """Примітки під таблицею (шрифт таблиці, як у scripts/delphi/report_tables.py)."""
    return "{\\kdputablefont\\raggedright\\noindent " + text + "\\par}"


def _tt(code: str) -> str:
    return "\\texttt{" + code.replace("_", "\\_") + "}"


PERTURBATION_UK = {
    "concept_locked": "підняти оцінки всіх бракуючих передумов до θ",
    "concept_mastered": "опустити оцінку поняття нижче θ",
    "resolved_correct": "позначити завдання нерозв’язаним",
    "resolved_incorrect": "позначити завдання нерозв’язаним",
    "not_current_concept": "зробити поточним поняття завдання",
    "stuck_review": "зменшити кількість невдач поспіль до STUCK\\_N\\,−\\,1",
}


def tables_tex(results: dict) -> str:
    m = results["metrics"]
    rep, e3, e1l, con, txt, lab = (m["replay_equality"], m["e3_counterfactual"], m["e1_largest_change"],
                                   m["contrastive"], m["student_text"], m["label_stability"])

    def frac(a, b):
        return f"{pct(a, b)}\\% ({num(a)} з {num(b)})"

    rows = [
        "  " + _row("Збіг записів при повторному обчисленні з журналу (F3)", frac(rep["equal"], rep["total"]), "100\\%"),
        "  " + _row("Точність контрфакту E3: k правильних досягають порогу, $k-1$~– ні",
                   frac(e3["correct"], e3["checked"]), "100\\%"),
        "  " + _row("Контрастні збурення F4 для виключень рішень (причини з визначеним збуренням)", frac(con["holds"], con["checked"]), "100\\%"),
        "  " + _row("Найбільша зміна в E1~– це $\\arg\\max|\\Delta|$ зі справжнім знаком",
                   frac(e1l["correct"], e1l["checked"]), "100\\%"),
        "  " + _row("Порушення обмежень P-1…P-5 у текстах для учня (перевірено текстів: "
                   f"{num(txt['texts_checked'])})", num(txt["violations"]), "0"),
        "  " + _row("Зниження мітки рівня на пару «учень\\,–\\,поняття» (описово)",
                   dec(lab["downgrades_per_observed_learner_concept"]), "лише звіт"),
    ]
    lines = _header(results) + [""] + _longtable(
        "|>{\\raggedright\\arraybackslash}p{6.4cm}|p{5.0cm}|p{3.0cm}|",
        "Технічна перевірка вірності пояснень на синтетичних учнях", "tab:sim-faithfulness",
        ("Метрика", "Значення", "Ціль"), rows) + [""]
    rows = []
    for reason, info in con["by_reason"].items():
        if info["checked"]:
            rows.append("  " + _row(_tt(reason), PERTURBATION_UK.get(reason, ""), num(info["checked"]),
                                    num(info["holds"])))
    lines += _longtable(
        "|>{\\raggedright\\arraybackslash}p{4.6cm}|>{\\raggedright\\arraybackslash}p{5.2cm}|p{2.4cm}|p{2.2cm}|",
        "Контрастні збурення F4 за причинами виключення (синтетичні учні)", "tab:sim-contrastive",
        ("Причина", "Збурення", "Перевірено", "Виконано"), rows) + [""]
    untested, gap, seen = unperturbed(con)
    meaning = ("«Виконано» означає, що зміна лише названої умови усунула саме цю причину виключення "
               "(рішення щодо завдання може визначити інша причина).")
    if untested:                          # R1-009: прогалину видно в PDF, а не лише в коментарі
        names = [_tt(r) for r in untested]
        listed = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " і " + names[-1]
        lines.append(_notes(
            f"Примітка. {meaning} Для причин {listed} ({len(untested)} з {len(con['by_reason'])} причин, що "
            f"траплялися; {num(gap)} з {num(seen)} виключень, {pct_up(gap, seen)}\\%) збурення не визначено, тому "
            "вони не перевірялися."))
    else:
        lines.append(_notes(f"Примітка. {meaning}"))
    return "\n".join(lines) + "\n"


def extras_tex(results: dict) -> str:
    ex = results["extras"]
    sens, pol = ex["sensitivity"], ex["policy_comparison"]
    lines = _header(results) + ["% Описові таблиці (should): чутливість до параметрів і порядок завдань; синтетичні дані.",
        "% Порівняння порядків залежить від кількості завдань у змісті (results.json: content.tasks_per_concept): "
        "якщо їх менше за k(P(L0)) + 1, пул вичерпується раніше, ніж тему опановано.", ""]
    names = {"p_l0": "$P(L_0)$", "p_t": "$P(T)$", "p_g": "$P(G)$", "p_s": "$P(S)$"}
    rows, rules = [], []
    for row in sens["one_at_a_time"]:
        cells = [c for c in row["cells"] if c["valid"]]
        vals = []
        for c in row["cells"]:            # R1-033: недопустимі значення сітки не ховаються, а позначаються
            if c["valid"]:
                vals.append(dec(c["value"]))
            else:
                rule = invalid_rule(row["parameter"], c["value"])
                rules.append(rule)
                vals.append(f"{dec(c['value'])} (недопустиме: {RULE_UK[rule]})")
        ks = sorted({c["k_prior"] for c in cells if c["k_prior"] is not None})
        frm = [c["almost_from"] for c in cells]
        rows.append("  " + _row(names[row["parameter"]], ", ".join(vals),
                                f"{ks[0]}–{ks[-1]}" if ks[0] != ks[-1] else str(ks[0]),
                                _span(dec(min(frm)), dec(max(frm)))))
    lines += _longtable(
        "|p{2.6cm}|>{\\raggedright\\arraybackslash}p{4.4cm}|p{2.6cm}|p{4.4cm}|",
        "Чутливість $k(P(L_0))$ і початку смуги «Майже вдається» до апріорних параметрів "
        "(розрахунок за моделлю без учнів; змінюється один параметр, решта~– апріорні значення системи)",
        "tab:sim-sensitivity", ("Параметр", "Значення", "$k(P(L_0))$", "Початок смуги (оцінка)"), rows)
    if rules:
        lines.append(_notes("Примітка. Недопустиме значення порушує обмеження моделі, які застосунок перевіряє під час "
                            "запуску (" + "; ".join(RULE_NOTE_UK[r] for r in dict.fromkeys(rules)) + "), тому для "
                            "нього $k(P(L_0))$ і початок смуги не обчислено."))
    fg = sens["full_grid"]
    lines += ["",
              f"% Повна сітка: {fg['valid']} допустимих із {fg['cells']} комбінацій; "
              f"k від {fg['k_prior_min']} до {fg['k_prior_max']}; ширина смуги від {dec(fg['almost_width_min'])} "
              f"до {dec(fg['almost_width_max'])}.", ""]
    rows = []
    a, f = pol["adaptive"], pol["fixed"]
    for label, key, d in (("Підходів до завдань, з поверненнями до незавершених (середнє на учня)", "mean_visits", 2),
                          ("Підходів до завдань з теми, уже опанованої за оцінкою (середнє на учня)",
                           "mean_visits_to_already_mastered_concept", 2),
                          ("Частка тем, опанованих за оцінкою (середнє на учня)", "mean_share_mastered_by_estimate", 2),
                          ("Частка тем, справді відомих учневі (прихований стан; середнє на учня)",
                           "mean_share_truly_known", 2)):
        rows.append("  " + _row(label, dec(a[key], d), dec(f[key], d)))

    def count(summary, value):
        return f"{num(value)} з {num(summary['learners'])}"

    unknown = {r for p in (a, f) for r in p["end_reasons"]} - {r for r, _, _ in END_REASONS_UK}
    if unknown:
        raise ValueError(f"причини завершення без підпису в таблиці: {sorted(unknown)}")
    for reason, label, owner in END_REASONS_UK:
        if not any(p["end_reasons"].get(reason) for p in (a, f)):
            continue                                     # причина в цьому запуску не траплялася
        rows.append("  " + _row(label, *(count(p, p["end_reasons"].get(reason, 0)) if name in owner else "–"
                                         for name, p in (("adaptive", a), ("fixed", f)))))
    rows.append("  " + _row("Учнів, які спробували лише одне поняття", count(a, a["learners_one_concept_only"]),
                            count(f, f["learners_one_concept_only"])))
    lines += _longtable(
        "|>{\\raggedright\\arraybackslash}p{9.8cm}|p{2.6cm}|p{2.6cm}|",
        "Адаптивний і фіксований порядок завдань на однакових синтетичних учнях (описово; адаптивний сеанс "
        "завершується, щойно селектор не пропонує завдання)", "tab:sim-policies",
        ("Показник", "Адаптивний", "Фіксований"), rows)
    return "\n".join(lines) + "\n"


def _span(lo: str, hi: str) -> str:
    return lo if lo == hi else f"{lo}–{hi}"


# Обмеження C-1..C-4 моделі (Project/student_model.py, BKTParams.validate): позначка в клітинці й пояснення в примітці
RULE_UK = {"C-1": "поза межами $(0; 1)$", "C-2": "$P(G) + P(S) \\ge 1$",
           "C-3": "$P(G) \\ge 0{,}3$ або $P(S) \\ge 0{,}2$", "C-4": "$P(L_0) \\le L^{*}$"}
RULE_NOTE_UK = {"C-1": "кожна ймовірність лежить строго між 0 і 1",
                "C-2": "за $P(G) + P(S) \\ge 1$ правильна відповідь не свідчила б на користь опанування",
                "C-3": "$P(G) < 0{,}3$ і $P(S) < 0{,}2$",
                "C-4": "за $P(L_0) \\le L^{*}$ неправильна відповідь могла б підвищити оцінку"}


def invalid_rule(parameter: str, value: float) -> str:
    """Яке обмеження C-1..C-4 порушує значення сітки (решта параметрів~– апріорні, як у sim_metrics.sensitivity_grid)."""
    params = dataclasses.replace(student_model.DEFAULT_PARAMS, **{parameter: value})
    try:
        params.validate()
    except ValueError as e:
        rule = str(e).split(":", 1)[0].strip()
        if rule in RULE_UK:
            return rule
        raise
    raise ValueError(f"{parameter} = {value}: results.json позначає значення недопустимим, а модель його приймає")


# Причини завершення сеансу (results.json: extras.policy_comparison.*.end_reasons) і політики, до яких вони належать
END_REASONS_UK = (
    ("R-3", "Сеансів, завершених правилом R-3 (порада повторити передумову або звернутися до вчителя)", ("adaptive",)),
    ("R-END", "Сеансів, завершених правилом R-END (завдань-кандидатів немає)", ("adaptive",)),
    ("all_tasks", "Сеансів, завершених після останнього завдання (кожне розв’язано або вичерпано спроби)", ("fixed",)),
    ("all_mastered", "Сеансів, завершених, бо всі теми опановано за оцінкою", ("fixed",)),
    ("max_visits", "Сеансів, зупинених граничною кількістю підходів до завдань", ("adaptive", "fixed")),
)


FILES = ("sim_macros.tex", "sim_tables.tex", "sim_tables_extra.tex")


def write_all(results: dict, out_dir, tex_dir) -> None:
    from pathlib import Path
    out_dir, tex_dir = Path(out_dir), Path(tex_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tex_dir.mkdir(parents=True, exist_ok=True)
    for path, text in ((out_dir / "results.json", dumps(results)), (tex_dir / "sim_macros.tex", macros_tex(results)),
                       (tex_dir / "sim_tables.tex", tables_tex(results)),
                       (tex_dir / "sim_tables_extra.tex", extras_tex(results))):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
