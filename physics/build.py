"""Run every exercise script (each asserts its own checks), then write data/index.json."""
import json, subprocess, sys, pathlib, datetime

root = pathlib.Path(__file__).resolve().parent
out = root.parent / "docs" / "physics" / "data"
for f in sorted((root / "src").glob("ex*.py")):
    r = subprocess.run([sys.executable, str(f)], capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr); sys.exit(f"build failed in {f.name}")
    print(r.stdout.strip())

items = []
for p in sorted(out.glob("[0-9]*.json")):
    d = json.loads(p.read_text())
    items.append({"slug": d["slug"], "number": d["number"], "title": d["title"], "topic": d["topic"], "course": d.get("course", "8.01"), "steps": len(d["steps"])})
items.sort(key=lambda e: e["number"])
nums = [e["number"] for e in items]
assert nums == list(range(1, len(nums) + 1)), f"exercise numbers must be 1..n without gaps: {nums}"
(out / "index.json").write_text(json.dumps({"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(), "exercises": items}, indent=1))
print(f"index: {len(items)} exercises")
