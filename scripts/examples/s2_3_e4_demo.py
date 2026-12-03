"""E4 example for thesis section 2.3 (writer-s2-3). Run from Project/:
   PYTHONUTF8=1 python ../scripts/examples/s2_3_e4_demo.py > ../materials/data/examples/s2-3-e4.txt"""
import sys, json; sys.path.insert(0, ".")
import content, misconceptions as M
cat = content.catalogue(content.load_content())
code = "n = int(input())\nfor i in range(1, n):\n    print(i)\n"
sub = M.Submission(task_id=26, concept_id="for-range", code=code,
                   results=(M.TestResult(ok=True, output="1\n2\n3\n4\n", error="", timeout=False),),
                   expected=("1\n2\n3\n4\n5",), visible=(True,), stdins=("5",))
for d in M.diagnose(sub, cat):
    print(json.dumps(d.to_dict(), ensure_ascii=False)); print("  ->", M.student_text(d))
