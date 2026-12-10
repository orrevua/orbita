"""HTTP do painel admin. Tudo aqui exige role=admin e entra no audit_log."""

from fastapi import APIRouter, Response

from orbita.core.deps import AdminUserDep, Db
from orbita.modules.admin.schemas import MetricsOut
from orbita.modules.admin.service import AdminService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/metrics", response_model=MetricsOut, operation_id="getAdminMetrics")
async def get_metrics(db: Db, user: AdminUserDep) -> MetricsOut:
    return await AdminService(db).metrics(user.id)


@router.get("/research-export.csv", operation_id="getResearchExport")
async def get_research_export(db: Db, user: AdminUserDep) -> Response:
    csv_text = await AdminService(db).research_csv(user.id)
    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="orbita-pesquisa.csv"'},
    )
