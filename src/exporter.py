import csv
import io
from datetime import datetime

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    excel_is_available = True
except ImportError:
    excel_is_available = False

COLUMN_KEYS    = ["title", "snippet", "link", "date", "source", "platform"]
COLUMN_HEADERS = ["Title", "Description", "LinkedIn URL", "Date", "Source", "Platform"]

def export_to_csv(posts):
    fake_file = io.StringIO()
    writer    = csv.DictWriter(fake_file, fieldnames=COLUMN_KEYS, extrasaction="ignore")
    writer.writeheader()
    for post in posts:
        writer.writerow({key: post.get(key, "") for key in COLUMN_KEYS})
    return fake_file.getvalue().encode("utf-8")

def export_to_excel(posts):
    if not excel_is_available:
        return export_to_csv(posts)

    workbook    = openpyxl.Workbook()
    sheet       = workbook.active
    sheet.title = "LinkedIn Posts"

    orange_header = PatternFill("solid", fgColor="C96442")
    bold_white    = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    centered      = Alignment(horizontal="center", vertical="center", wrap_text=True)
    normal_text   = Font(name="Calibri", size=10)
    wrapped       = Alignment(vertical="top", wrap_text=True)
    not_wrapped   = Alignment(vertical="top", wrap_text=False)
    light_orange  = PatternFill("solid", fgColor="FDF0EB")
    light_brown   = PatternFill("solid", fgColor="F0EDE8")
    thin_gray     = Side(border_style="thin", color="E5E0D8")
    cell_border   = Border(left=thin_gray, right=thin_gray, top=thin_gray, bottom=thin_gray)

    for col_num, header in enumerate(COLUMN_HEADERS, start=1):
        cell           = sheet.cell(row=1, column=col_num, value=header)
        cell.font      = bold_white
        cell.fill      = orange_header
        cell.alignment = centered
        cell.border    = cell_border
    sheet.row_dimensions[1].height = 30

    for row_num, post in enumerate(posts, start=2):
        row_color = light_orange if "Person" in post.get("source", "") else light_brown
        for col_num, col_key in enumerate(COLUMN_KEYS, start=1):
            value          = post.get(col_key, "")
            cell           = sheet.cell(row=row_num, column=col_num, value=value)
            cell.font      = normal_text
            cell.fill      = row_color
            cell.border    = cell_border
            if col_key == "link" and value:
                cell.hyperlink = value
                cell.font      = Font(name="Calibri", size=10, color="C96442", underline="single")
                cell.alignment = not_wrapped
            else:
                cell.alignment = wrapped
        sheet.row_dimensions[row_num].height = 60

    for i, width in enumerate([45, 70, 40, 15, 20, 12], start=1):
        sheet.column_dimensions[get_column_letter(i)].width = width
    sheet.freeze_panes = "A2"

    summary        = workbook.create_sheet("Summary")
    summary["A1"] = "LinkedIn Post Extractor — Summary"
    summary["A1"].font = Font(name="Calibri", bold=True, size=14, color="C96442")
    person_count  = sum(1 for p in posts if "Person"  in p.get("source", ""))
    company_count = sum(1 for p in posts if "Company" in p.get("source", ""))
    for row in [
        ("", ""),
        ("Export Date",       datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Total Posts Found", len(posts)),
        ("Person Mentions",   person_count),
        ("Adya AI Mentions",  company_count),
        ("", ""),
        ("Data Source",       "SerpAPI → Google Search Index"),
    ]:
        summary.append(row)
    summary.column_dimensions["A"].width = 25
    summary.column_dimensions["B"].width = 40

    fake_file = io.BytesIO()
    workbook.save(fake_file)
    fake_file.seek(0)
    return fake_file.read()
