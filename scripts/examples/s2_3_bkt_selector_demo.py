"""Real outputs for thesis section 2.3 (writer-s2-3). Run from Project/:
   PYTHONUTF8=1 INS_DB_PATH=<tmp>.db python ../scripts/examples/s2_3_bkt_selector_demo.py > ../materials/data/examples/s2-3-bkt-selector.txt
Builds a temp DB from content/curriculum.json, feeds a synthetic attempt log (the xai-design 4.7 pattern) on the
first concept, and prints the BKT trace, E1/E3/E2 pupil texts and the decision record at anchors 8 and 11."""
import json, sys
sys.path.insert(0, ".")
import db, app, explain, student_model

db.init_db()
concepts, tasks = app.content_structure()
own = [t for t in sorted(tasks, key=lambda t: (t["position"], t["id"])) if t["concept_id"] == "output-and-vars"]
T = [t["id"] for t in own]
print("tasks of output-and-vars:", [(t["id"], t["title"]) for t in own])
pattern = [(0, False, "h1"), (0, False, "h1"), (0, True, "h2"), (0, True, "h2"), (1, True, "h3"),
           (2, False, "h4"), (2, False, "h5"), (2, False, "h6"), (2, True, "h7"), (3, True, "h8"), (4, True, "h9")]
attempts = [{"id": i + 1, "task_id": T[ti], "concept_id": "output-and-vars", "passed": ok, "code_sha256": h,
             "origin": "check", "created_at": f"2026-11-30 10:{i:02d}:00"} for i, (ti, ok, h) in enumerate(pattern)]
for anchor in (8, 11):
    st = app.compute_state(attempts, concepts, tasks, anchor_attempt_id=anchor)
    rec = st["records"]["mastery"]["output-and-vars"]
    print(f"\n===== anchor {anchor}")
    print("roles:", st["roles"])
    for s in rec["steps"]:
        print(f"att {s['attempt_id']} task {s['task_id']} ok={s['correct']} prior={s['prior']:.4f} post={s['posterior']:.4f} "
              f"after={s['after']:.4f} dev={s['d_evidence']:+.4f} dtr={s['d_learning']:+.4f} d={s['delta']:+.4f} "
              f"k={student_model.attempts_to_mastery(s['after'])}")
    print("estimate", rec["estimate"], "level", rec["level"], "k", rec["k"], "largest", rec["largest_change"],
          "remaining", rec["remaining_tasks"], "pool_short", rec["pool_short"])
    print("E1 student:", json.dumps(explain.explain_mastery(rec, st["titles"], "student").to_dict(), ensure_ascii=False))
    print("E3 student:", json.dumps(explain.explain_next_step(rec, st["titles"], "student").to_dict(), ensure_ascii=False))
    dec = st["records"]["decision"]
    foils = app.default_foils(st)
    print("foils", foils)
    print("DECISION:", json.dumps(dec, ensure_ascii=False, indent=1))
    print("E2 student:", json.dumps(explain.explain_decision(dec, st["titles"], "student", foils).to_dict(), ensure_ascii=False, indent=1))
    print("task_reasons:", json.dumps(explain.task_reasons(dec, st["titles"], "student"), ensure_ascii=False))
