"""Turn uploaded evidence into text the agents can read."""
import io
import zipfile

MAX_CHARS = 200_000

ALLOWED_EXT = {".pdf", ".txt", ".csv", ".log", ".md", ".json", ".xml", ".xlsx", ".xlsm",
               ".docx", ".png", ".jpg", ".jpeg", ".eml"}


def inspect_document(raw: bytes, filename: str):
    """Read once at upload. Count source units separately from retained search text."""
    import csv
    name = filename.lower()
    report = {"version": 1, "locator_version": 1, "warnings": [], "units": [], "truncated": False}
    warnings = report["warnings"]
    parts = []
    total = 0
    content = False

    def append(value, marker=False):
        nonlocal total, content
        if not marker and value.strip():
            content = True
        if total < MAX_CHARS:
            parts.append(value[:MAX_CHARS-total])
        total += len(value)

    def warn(message):
        if message not in warnings:
            warnings.append(message)

    def unit(label, count, **extra):
        report["units"].append(dict(label=label, count=count, **extra))

    visual = False
    failed = False
    kind = "Text"
    try:
        if name.endswith(".pdf"):
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            kind = "PDF"
            for i, page in enumerate(reader.pages, 1):
                value = page.extract_text() or ""
                sparse = len(value.strip()) < 20
                unit(f"Page {i}", len(value), measure="characters", sparse=sparse, offset=total)
                append(f"[page {i}]\n", True)
                append(value + "\n")
            weak = sum(x["sparse"] for x in report["units"])
            if weak:
                warn(f"{weak} page(s) have little or no text. Check the original for scanned content.")
            visual = weak == len(reader.pages)
        elif name.endswith((".xlsx", ".xlsm")):
            import openpyxl
            kind = "Workbook"
            wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
            try:
                for ws in wb.worksheets:
                    sheet_start = total
                    append(f"[sheet {ws.title}]\n", True)
                    rows = data_rows = 0
                    header = []
                    invalid = False
                    for index, values in enumerate(ws.iter_rows(values_only=True), 1):
                        if index == 1:
                            header = [str(v).strip() if v is not None else "" for v in values]
                            while header and not header[-1]:
                                header.pop()
                            invalid = not header or not all(header) or len(set(x.casefold() for x in header)) != len(header)
                        elif any(v not in (None, "") for v in values):
                            data_rows += 1
                            invalid |= any(v not in (None, "") for v in values[len(header):])
                        if any(v not in (None, "") for v in values):
                            rows += 1
                            append(f"[row {index}] ", True)
                            append(" | ".join("" if v is None else str(v).replace("\n", " ").replace("\r", " ") for v in values)+"\n")
                    unit(ws.title, rows, measure="nonblank rows incl. header", active=ws == wb.active,
                         data_rows=data_rows, columns=len(header), offset=sheet_start)
                    if ws == wb.active and (invalid or not data_rows):
                        report["invalid_table"] = True
                        warn("Active sheet needs unique column headers in row 1 and at least one data row for sampling.")
                if not any(u["active"] for u in report["units"]):
                    warn("No active worksheet available for sampling.")
                    report["invalid_table"] = True
                report["sampling_sheet"] = wb.active.title if wb.active else None
                report["scope"] = "Stored cell values only. Formulas are not recalculated. Sampling uses the active sheet."
            finally:
                wb.close()
        elif name.endswith(".docx"):
            from xml.etree import ElementTree as ET
            kind = "Word"
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                root = ET.fromstring(z.read("word/document.xml"))
            ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            count = 0
            for para in root.iter(ns+"p"):
                value = "".join(n.text or "" for n in para.iter(ns+"t"))
                if value.strip():
                    append(value+"\n")
                    count += 1
            unit("Body", count, measure="paragraphs")
            report["scope"] = "Body text only. Check headers, footers and embedded images separately."
        elif name.endswith((".png", ".jpg", ".jpeg")):
            kind = "Image"
            visual = True
        else:
            value = raw.decode("utf-8-sig", errors="replace")
            if "\ufffd" in value:
                warn("Some characters could not be decoded. Verify the source encoding.")
            if "\x00" in value:
                raise ValueError("Unsupported encoding")
            append(value)
            if name.endswith(".csv"):
                kind = "CSV"
                reader = csv.reader(io.StringIO(value), strict=True)
                header = next(reader, [])
                count = mismatches = 0
                for row in reader:
                    if any(v.strip() for v in row):
                        count += 1
                        mismatches += len(row) != len(header)
                report["headers"] = [h[:100] for h in header[:12]]
                unit("CSV", count, measure="nonblank data rows", columns=len(header))
                if not count or mismatches or not header or any(not x.strip() for x in header) or len(
                        {x.strip().casefold() for x in header}) != len(header):
                    warn("Check CSV headers, data rows and inconsistent column counts before sampling.")
                    report["invalid_table"] = True
            else:
                unit(kind, len(value), measure="characters")
                if name.endswith(".eml"):
                    warn("Raw email only. Attachments and encoded content require separate review.")
    except Exception as exc:
        failed = True
        warn(f"Extraction failed ({type(exc).__name__}). Supply a readable copy.")
    if failed:
        status = "failed"
    elif visual:
        status = "visual"
        warn("Visual review required. Local OCR is not enabled.")
    elif not content:
        status = "empty"
        warn("No usable text was found.")
    else:
        status = "text"
    text = "".join(parts) if content and not failed else ""
    if "\x00" in text:
        text = text.replace("\x00", " ")
        warn("Null characters removed. Verify source text.")
    if total > MAX_CHARS:
        warn(f"Extraction cut to {MAX_CHARS} characters. Check omitted content against the original.")
    report.update(kind=kind, status="partial" if status == "text" and warnings else status,
                  truncated=total > MAX_CHARS, stored=len(text), extracted=total if not failed else None)
    note = kind + (" (may be scanned)" if visual else "")
    if warnings:
        note += " · " + " ".join(warnings)
    return text, note[:255], report


def extract(raw: bytes, filename: str) -> tuple[str, str]:
    text, note, _ = inspect_document(raw, filename)
    return text, note
