"""FastAPI entry point for the Student PDF Report microservice."""

from io import BytesIO

from fastapi import FastAPI, HTTPException, Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .config import settings
from .node_client import NodeApiClient, NodeApiError, StudentNotFoundError
from .pdf_report import build_student_report

app = FastAPI(
    title="Student PDF Report Service",
    description="Generates downloadable student PDF reports by consuming the Node.js backend API.",
    version="1.0.0",
)

# Allow the React frontend (different origin) to fetch reports via the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_methods=["GET"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

client = NodeApiClient()


@app.get("/health", tags=["meta"])
def health():
    """Liveness probe — also reports which Node.js API it is wired to."""
    return {"status": "ok", "nodeApi": settings.node_base_url}


@app.get(
    "/api/v1/students/{student_id}/report",
    tags=["reports"],
    responses={
        200: {"content": {"application/pdf": {}}, "description": "PDF report"},
        404: {"description": "Student not found"},
        502: {"description": "Upstream Node.js API error"},
        503: {"description": "Node.js API unreachable"},
    },
)
def student_report(student_id: int = Path(..., ge=1, description="Student user id")):
    """Fetch a student from the Node.js API and return a generated PDF report."""
    try:
        student = client.get_student(student_id)
    except StudentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=exc.message)
    except NodeApiError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)

    pdf_bytes = build_student_report(student)
    filename = f"student-{student_id}-report.pdf"
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return StreamingResponse(BytesIO(pdf_bytes), media_type="application/pdf", headers=headers)


def run():
    """Convenience launcher: `python -m app.main`."""
    import uvicorn

    uvicorn.run("app.main:app", host=settings.SERVICE_HOST, port=settings.SERVICE_PORT, reload=True)


if __name__ == "__main__":
    run()
