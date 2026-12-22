from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Response

from app.api.v1.deps import ContextDep
from app.reports import excel, pdf
from app.services.reports import Report, Section, compile_report

router = APIRouter(prefix="/datasets/{id}")
Sections = Annotated[list[Section], Query(min_length=1, max_length=6)]
DEFAULT: list[Section] = ["Quality", "Diagnosis", "Forecast", "Anomalies", "Scenarios", "Risk"]


@router.get("/report")
def preview(ctx: ContextDep, id: UUID, sections: Sections = DEFAULT) -> Report:
    return compile_report(ctx, id, sections)


@router.get("/report.pdf", response_class=Response)
def document(ctx: ContextDep, id: UUID, sections: Sections = DEFAULT) -> Response:
    return Response(
        pdf.render(preview(ctx, id, sections)),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="stratum.pdf"'},
    )


@router.get("/report.xlsx", response_class=Response)
def workbook(ctx: ContextDep, id: UUID, sections: Sections = DEFAULT) -> Response:
    return Response(
        excel.render(preview(ctx, id, sections)),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="stratum.xlsx"'},
    )
