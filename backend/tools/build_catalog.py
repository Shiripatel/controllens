"""Rebuild the offline reference using Python 3.11+. Pass a local OSCAL JSON file."""
import hashlib
import json
import re
import sys
from pathlib import Path

# https://github.com/usnistgov/oscal-content/tree/main/nist.gov/SP800-53/rev5/json
data = Path(sys.argv[1]).read_bytes()
if hashlib.sha256(data).hexdigest() != "64ca6b4161de51ab6af098a7d101d326f14c95e1abf721396cd8a049e8115eeb":
    sys.exit("Unexpected NIST release. Review changes before replacing the snapshot.")
source = json.loads(data)["catalog"]
records = []


def lines(part):
    if part.get("prose"):
        yield part["prose"]
    for child in part.get("parts", []):
        yield from lines(child)


def extract(c, group):
    params = {p["id"]: p for p in c.get("params", [])}

    def replace(match):
        key = match[1].strip()
        p = params.get(key, {})
        choices = p.get("select", {}).get("choice", [])
        return "[" + (p.get("label") or " / ".join(choices) or key) + "]"

    def render(part):
        text = "\n".join(lines(part))
        for _ in range(3):
            text = re.sub(r"{{\s*insert:\s*param,\s*([^}]+)}}", replace, text)
        return text.strip()

    ref = next(p["value"] for p in c["props"] if p["name"] == "label" and not p.get("class"))
    record = dict(ref=ref, title=c["title"], family=group["title"], domain=group["id"].upper(),
                  kind="Enhancement" if "." in c["id"] else "Base", methods={})
    for part in c["parts"]:
        if part["name"] == "assessment-method":
            method = next(p["value"] for p in part["props"] if p["name"] == "method")
            record["methods"][method] = render(part)
        elif part["name"] in ("statement", "guidance", "assessment-objective"):
            record[part["name"]] = render(part)
    return record


for group in source["groups"]:
    for base in group["controls"]:
        for item in [base, *base.get("controls", [])]:
            if not any(p["name"] == "status" and p["value"] == "withdrawn" for p in item["props"]):
                records.append(extract(item, group))
assert len({r["ref"] for r in records}) == len(records) == 1014
assert all(r["statement"] for r in records)
out = Path(__file__).resolve().parents[1] / "app" / "nist.json"
out.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n]\n", encoding="utf8")
