import io
import zipfile
from openpyxl import Workbook
from pypdf import PdfWriter
from app.extraction import inspect_document, MAX_CHARS


def test_csv_limit_preserves_full_record_count():
    raw = b"id,value\n" + b'1,"abc,def"\n' * 21000
    text, _, info = inspect_document(raw, "sample.csv")
    assert info["status"] == "partial" and info["truncated"]
    assert len(text) == MAX_CHARS and info["extracted"] == len(raw)
    assert info["units"][0]["count"] == 21000


def test_workbook_coordinates():
    wb = Workbook()
    wb.active.title = "Summary"
    ws = wb.create_sheet("Grants")
    ws.append(["user", "role"])
    ws.append([None, None])
    ws.append(["U01", "AR"])
    wb.active = 1
    file = io.BytesIO()
    wb.save(file)
    text, _, info = inspect_document(file.getvalue(), "sap.xlsx")
    assert "[sheet Grants]" in text and "[row 3] U01 | AR" in text
    assert info["sampling_sheet"] == "Grants" and info["units"][1]["data_rows"] == 1


def test_visual_and_failure():
    pdf = PdfWriter()
    pdf.add_blank_page(width=120,height=120)
    file = io.BytesIO()
    pdf.write(file)
    assert inspect_document(file.getvalue(),"scan.pdf")[2]["status"] == "visual"
    assert inspect_document(b"bad","bad.xlsx")[2]["status"] == "failed"
    assert inspect_document(b"  ","blank.txt")[2]["status"] == "empty"
    assert inspect_document(b"demo","screenshot.png")[2]["status"] == "visual"


def test_invalid_columns():
    for raw in (b"id,id\n1,2",b"user,role\nabc",b",role\na,b"):
        assert inspect_document(raw,"roles.csv")[2]["invalid_table"]


def test_word():
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w") as z:
        z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:t>A &amp; B</w:t></w:p></w:document>')
    assert inspect_document(file.getvalue(),"memo.docx")[0].strip()=="A & B"
