"""HTTP do módulo reports: lista, conteúdo e PDF."""

from fastapi import APIRouter, Query
from fastapi.responses import Response

from orbita.core.deps import CurrentUserDep, Db
from orbita.modules.analytics.service import AnalyticsService
from orbita.modules.reports.adapters_weasyprint import WeasyPrintRenderer
from orbita.modules.reports.renderer import render_html
from orbita.modules.reports.schemas import ReportContentOut, ReportIn, ReportSummaryOut
from orbita.modules.reports.service import ReportsService

router = APIRouter(tags=["reports"])


@router.get("/me/reports", response_model=list[ReportSummaryOut], operation_id="listReports")
async def list_reports(db: Db, user: CurrentUserDep) -> list[ReportSummaryOut]:
    return await ReportsService(db).list_reports(user.id)


@router.post(
    "/me/reports", response_model=ReportSummaryOut, status_code=201, operation_id="createReport"
)
async def create_report(payload: ReportIn, db: Db, user: CurrentUserDep) -> ReportSummaryOut:
    return await ReportsService(db).create(user.id, payload)


@router.get("/me/reports/{report_id}", response_model=ReportContentOut, operation_id="getReport")
async def get_report(
    report_id: str,
    db: Db,
    user: CurrentUserDep,
    include_notes: bool = Query(default=False),
    questions: str | None = Query(default=None),
) -> ReportContentOut:
    return await ReportsService(db).get_content(
        user.id, report_id, include_notes=include_notes, questions=questions
    )


@router.get(
    "/me/reports/{report_id}/pdf",
    operation_id="getReportPdf",
    responses={200: {"content": {"application/pdf": {}}}},
)
async def get_report_pdf(
    report_id: str,
    db: Db,
    user: CurrentUserDep,
    include_notes: bool = Query(default=False),
    questions: str | None = Query(default=None),
) -> Response:
    content = await ReportsService(db).get_content(
        user.id, report_id, include_notes=include_notes, questions=questions
    )
    pdf = WeasyPrintRenderer().render(render_html(content))
    await AnalyticsService(db).record(user.id, "report_pdf_downloaded")
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="orbita-relatorio-{report_id}.pdf"'},
    )
