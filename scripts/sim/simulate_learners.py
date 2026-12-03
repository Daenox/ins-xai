#!/usr/bin/env python
"""WP9: симуляція синтетичних учнів -- технічна перевірка вірності пояснень (F1-F4) у масштабі.

    python scripts/sim/simulate_learners.py --seed 42 --learners 200 --out materials/data/sim/ [--check]

Запускає справжні модулі Project/ (student_model, selector, explain; без Flask і БД). Усе СИНТЕТИЧНЕ: жодних
тверджень про реальних учнів чи приріст навчання. Вихід детермінований (зерно, відсортовані ключі, без часових міток);
`--check` перегенеровує в тимчасову теку й порівнює з наявними файлами (код виходу 1 за будь-якого розбіжності).
Після заміни змісту (WP2b) достатньо повторити команду.
"""
import argparse
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sim_generator  # noqa: E402
import sim_glue  # noqa: E402
import sim_metrics  # noqa: E402
import sim_output  # noqa: E402

ROOT = sim_glue.ROOT
DEFAULT_OUT = ROOT / "materials" / "data" / "sim"
DEFAULT_TEX = ROOT / "my_thesis" / "generated"
LABEL = "синтетичні учні; жодних тверджень про реальних учнів чи приріст навчання"


def run(seed: int, learners: int, content_path, contrastive_every: int = 1) -> dict:
    world = sim_glue.load_world(content_path)
    tally = sim_metrics.Tally()
    for i in range(learners):
        learner = sim_generator.simulate_learner(world, i, seed, policy="mixed")
        tally.merge(sim_metrics.analyze_learner(world, learner, contrastive_every))
    metrics = sim_metrics.build_metrics(tally, learners)
    policies = {name: sim_metrics.policy_summary(
        [sim_generator.simulate_learner(world, i, seed, policy=name) for i in range(learners)],
        first_concept_id=world.concept_ids[0])
        for name in ("adaptive", "fixed")}
    return {
        "schema": "sim/1", "label": LABEL, "seed": seed, "learners": learners,
        "content": {"file": world.content_name, "sha256": world.content_sha256,
                    "tasks_per_concept": {cid: len(world.tasks_of(cid)) for cid in world.concept_ids},
                    "min_tasks_recommended": 4},
        "config_hash": world.config_hash, "contrastive_every": contrastive_every,
        "generator": sim_generator.generator_config(),
        "metrics": metrics,
        "extras": {"label": "описово, синтетично", "sensitivity": sim_metrics.sensitivity_grid(),
                   "policy_comparison": policies},
    }


def _read(path: Path):
    return path.read_bytes() if path.exists() else None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--learners", type=int, default=200)
    ap.add_argument("--content", default=str(sim_glue.DEFAULT_CONTENT), help="файл curriculum/1")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="тека для results.json")
    ap.add_argument("--tex-out", default=str(DEFAULT_TEX), help="тека для sim_macros.tex і sim_tables*.tex")
    ap.add_argument("--contrastive-every", type=int, default=1, help="перевіряти збурення в кожному N-му рішенні")
    ap.add_argument("--check", action="store_true", help="перегенерувати в тимчасову теку й порівняти; 1 за розбіжності")
    args = ap.parse_args(argv)

    results = run(args.seed, args.learners, args.content, args.contrastive_every)
    if not args.check:
        sim_output.write_all(results, args.out, args.tex_out)
        m = results["metrics"]
        print(f"learners={args.learners} decisions={m['decisions']} "
              f"replay={m['replay_equality']['equal']}/{m['replay_equality']['total']} "
              f"e3={m['e3_counterfactual']['correct']}/{m['e3_counterfactual']['checked']} "
              f"contrastive={m['contrastive']['holds']}/{m['contrastive']['checked']} "
              f"text_violations={m['student_text']['violations']}")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp_out, tmp_tex = Path(tmp) / "data", Path(tmp) / "tex"
        sim_output.write_all(results, tmp_out, tmp_tex)
        pairs = [(tmp_out / "results.json", Path(args.out) / "results.json")]
        pairs += [(tmp_tex / n, Path(args.tex_out) / n) for n in sim_output.FILES]
        drift = [str(old) for new, old in pairs if _read(new) != _read(old)]
    if drift:
        print("ДРЕЙФ: файли відрізняються від перегенерованих (запустіть команду без --check):", file=sys.stderr)
        for path in drift:
            print(f"  {path}", file=sys.stderr)
        return 1
    print("OK: файли збігаються з перегенерованими")
    return 0


if __name__ == "__main__":
    sys.exit(main())
