"""Auditor-confirmed mapping. Text overlaps are leads, never audit findings."""
from datetime import datetime, timezone
from fastapi import HTTPException
from pydantic import BaseModel
from .common import control_block, input_hash, keywords


class Mapping(BaseModel):
    attribute_id: str
    evidence_ids: list[int]
    procedures: list[str]


class Approval(BaseModel):
    fingerprint: str
    rows: list[Mapping]


def fingerprint(c, files):
    return input_hash(control_block(c), c.design_procedures,
                      [(e.id, e.sha256, e.purpose) for e in files])


def preview(c, files):
    if not c.attributes or not c.design_procedures:
        raise HTTPException(422, "Define control attributes and procedures before planning.")
    rows = []
    for attr in c.attributes:
        leads = []
        for e in files:
            parts = passages(e, attr["text"])
            if parts and parts[0]["terms"]:
                part = parts[0]
                start = max(0, part["text"].lower().index(part["terms"][0])-40)
                leads.append(dict(id=e.id, location=part["location"],
                                  excerpt=part["text"][start:start+220], terms=part["terms"]))
        rows.append(dict(attribute_id=attr["id"], text=attr["text"], candidates=leads,
                         evidence_ids=[x["id"] for x in leads], procedures=c.design_procedures))
    return dict(fingerprint=fingerprint(c, files), rows=rows, risk=c.risk, version=c.row_version,
                warnings=[f"E{e.id}: {e.extraction_note}" for e in files
                          if (e.extraction_report or {}).get("warnings") or not e.extracted_text or "cut to" in e.extraction_note or "scanned" in e.extraction_note])


def approve(c, files, approval, user):
    if fingerprint(c, files) != approval.fingerprint:
        raise HTTPException(409, "Control or documents changed. Rebuild the plan.")
    attrs = {a["id"]: a["text"] for a in c.attributes}
    available = {e.id for e in files}
    if not attrs or list(attrs) != [r.attribute_id for r in approval.rows]:
        raise HTTPException(422, "Review each control attribute exactly once.")
    rows = []
    for r in approval.rows:
        if not r.evidence_ids or not set(r.evidence_ids) <= available or len(set(r.evidence_ids)) != len(r.evidence_ids):
            raise HTTPException(422, "Map selected documents to every attribute.")
        if not r.procedures or not all(0 < len(p.strip()) <= 4000 for p in r.procedures):
            raise HTTPException(422, "Each attribute needs a procedure.")
        rows.append(dict(**r.model_dump(), text=attrs[r.attribute_id], addresses_risk=c.risk))
    return dict(attributes=rows, fingerprint=approval.fingerprint, approved_by=user.id,
                approved_at=datetime.now(timezone.utc).isoformat(), context=control_block(c))


def chunks(text, size=1400, overlap=160):
    """Bounded character windows with overlap, never crossing PDF page or sheet markers."""
    import re
    markers = list(re.finditer(r"(?m)^\[(page \d+|sheet [^\n]+)\]\s*$", text))
    boundaries = [(0, "Text")] + [(m.start(), m[1]) for m in markers] + [(len(text), "")]
    for (start, label), (end, _) in zip(boundaries, boundaries[1:]):
        while start < end:
            stop = min(start + size, end)
            yield f"{label} · chars {start+1}-{stop}", text[start:stop]
            if stop == end:
                break
            start = stop - overlap


def passages(e, query, budget=5000):
    terms = list(dict.fromkeys(keywords(query)))
    ranked = []
    for loc, text in chunks(e.extracted_text or ""):
        hits = [w for w in terms if w in text.lower()]
        ranked.append((len(hits), loc, text, hits))
    selected = []
    for score, loc, text, hits in sorted(ranked, key=lambda x: -x[0]):
        if budget < 1:
            break
        if not score and selected:
            continue
        if not score and len(ranked) > 1:
            break
        if len(text) > budget:
            continue
        selected.append(dict(location=loc, text=text, terms=hits))
        budget -= len(text)
    return selected
