import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from pipeline import run_pipeline

print("==================================================")
print("1. EVALUATING NEWLY EXPANDED IN-SCOPE QUERIES")
print("==================================================")
new_in_scope = [
    "Who is the Prime Minister of France?",
    "Who is the Prime Minister of Spain?",
    "Who is the Prime Minister of Ireland?",
    "Who is the Prime Minister of Sweden?",
    "Who is the Prime Minister of Poland?",
]

for q in new_in_scope:
    res = run_pipeline(q)
    print(f"Q: '{q}'")
    print(f"   In Scope: {res['in_scope']} | Answer: {res['answer']} | Staleness: {res['staleness_score']}")
    if res['flagged_claims']:
        c = res['flagged_claims'][0]
        print(f"   Flagged: {c['claim']} -> Current Truth: {c['current_truth']} ({c['current_source']})")
    else:
        print("   Flagged: None (Fresh/Current)")

print("\n==================================================")
print("2. EVALUATING DELIBERATELY OUT-OF-SCOPE QUERIES")
print("==================================================")
out_of_scope = [
    "what is the capital of Japan",
    "who won the 2026 world cup",
    "what is quantum computing",
    "how to bake sourdough bread",
    "what is photosynthesis",
]

all_out_passed = True
for q in out_of_scope:
    res = run_pipeline(q)
    passed = (res['in_scope'] is False and res['answer'] is None)
    if not passed:
        all_out_passed = False
    print(f"Q: '{q}' -> In Scope: {res['in_scope']} | Answer: {res['answer']} | Msg: {res['message']}")

print(f"\nAll out-of-scope queries successfully intercepted without generation: {all_out_passed}")
