"""Write the 1-3 star reviews since 2025-07-01 into batches for coding (kept in .cache, not published)."""
import json, os, random
R = [json.loads(l) for l in open(".cache/derived/reviews.jsonl")]
sub = [r for r in R if r["date"] >= "2025-07-01" and r["stars"] <= 3]
sub.sort(key=lambda r: r["id"])
os.makedirs(".cache/coding/in", exist_ok=True)
os.makedirs(".cache/coding/out", exist_ok=True)
B = 420
for i in range(0, len(sub), B):
    with open(f".cache/coding/in/batch_{i//B:02d}.jsonl", "w") as f:
        for r in sub[i:i+B]:
            f.write(json.dumps({"id": r["id"], "stars": r["stars"], "title": r["title"], "text": r["text"][:1200]}, ensure_ascii=False) + "\n")
# independent validation sample, coded a second time by a stronger model
random.seed(20261201)
val = random.sample(sub, 300)
with open(".cache/coding/in/validation.jsonl", "w") as f:
    for r in val:
        f.write(json.dumps({"id": r["id"], "stars": r["stars"], "title": r["title"], "text": r["text"][:1200]}, ensure_ascii=False) + "\n")
print(len(sub), "reviews in", (len(sub) + B - 1) // B, "batches; validation 300")
