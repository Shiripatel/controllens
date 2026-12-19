"""Source coordinates are 1-based in extracted text, never raw byte offsets."""
from bisect import bisect_left
from hashlib import sha256
import re


def source_windows(e, size=1400, overlap=160):
    text = e.extracted_text or ""
    if not text.strip():
        return
    report = getattr(e, "extraction_report", None) or {}
    sections = [(u["offset"], u["label"]) for u in report.get("units", [])
                if "offset" in u and u["offset"] < len(text)]
    if not sections and not report.get("locator_version"):
        sections = [(m.start(), m[1]) for m in re.finditer(r"(?m)^\[(page \d+|sheet [^\n]+)\]", text)]
    if not sections or sections[0][0]:
        sections.insert(0, (0, "Text"))
    sections.append((len(text), ""))
    lines = [i for i, ch in enumerate(text) if ch == "\n"]
    source = getattr(e, "sha256", "") or sha256(text.encode()).hexdigest()
    for (start, title), (end, _) in zip(sections, sections[1:]):
        while start < end:
            stop = min(start + size, end)
            if stop < end:
                boundary = text.rfind("\n", start + size // 2, stop)
                if boundary >= 0:
                    stop = boundary + 1
            value = text[start:stop]
            line1 = bisect_left(lines, start)+1
            line2 = bisect_left(lines, stop-1)+1
            locator = f"{title} · lines {line1}–{line2}"
            if report.get("kind") == "Workbook":
                matches = re.findall(r"(?m)^\[row (\d+)\] ", value)
                if matches:
                    locator = f"Sheet {title} · row markers {matches[0]}–{matches[-1]}"
            key = sha256(f"v1:{source}:{start}:{stop}:".encode()+value.encode()).hexdigest()[:16]
            yield dict(chunk_id=key, source_sha256=source, start=start+1, end=stop,
                       location=f"{locator} · chars {start+1}-{stop}", text=value)
            if stop == end:
                break
            start = stop-overlap
