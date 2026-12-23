from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from app.services.reports import Report, Row

SCENARIO_COLUMNS = 5


def render(report: Report) -> bytes:
    book = Workbook()
    book.remove(book.worksheets[0])
    for title, rows in report.sections.items():
        sheet = book.create_sheet(title)
        sheet.freeze_panes = "A4"
        sheet.sheet_view.showGridLines = False
        header: list[Row] = [[report.title], [report.subtitle], [title]]
        for i, row in enumerate(header + rows, 1):
            for j, value in enumerate(row, 1):
                cell = sheet.cell(i, j, value)
                if isinstance(value, str):
                    cell.data_type = "s"
                cell.alignment = Alignment(wrap_text=True, vertical="center")
                if i <= len(header):
                    cell.font = Font(bold=True, color="FFFFFF")
                    cell.fill = PatternFill("solid", fgColor="216458")
                sheet.column_dimensions[get_column_letter(j)].width = 46
            sheet.row_dimensions[i].height = 46 if title != "Scenarios" else 90
            if (
                title == "Scenarios"
                and len(row) == SCENARIO_COLUMNS
                and isinstance(row[3], float)
                and isinstance(row[1], float)
                and isinstance(row[2], float)
                and round(row[1] - row[2], 2) == row[3]
            ):
                sheet.cell(i, 4).value = f"=ROUND(B{i}-C{i},2)"
    output = BytesIO()
    book.save(output)
    return output.getvalue()
