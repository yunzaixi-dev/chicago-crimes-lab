"""HTTP API exposing dataset, analyses, and record search."""

from __future__ import annotations

from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response

from ..config import get_settings
from ..service.dataset_service import DatasetStatusPayload, get_dataset_status
from ..service.image_service import fetch_record_map_image, get_record_images
from ..service.results_service import (
    get_analysis_payload,
    get_summary_payload,
    list_analyses_payload,
)
from ..service.search_service import (
    get_record_detail,
    search_documents,
    suggest_queries,
)


def create_app() -> FastAPI:
    app = FastAPI(title="Chicago Crimes Lab API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/v1/healthz")
    def api_healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/v1/dataset/status")
    def dataset_status() -> DatasetStatusPayload:
        return get_dataset_status()

    @app.get("/api/v1/analyses")
    def analyses() -> list[dict[str, object]]:
        return list_analyses_payload()

    @app.get("/api/v1/analyses/{slug}")
    def analysis_detail(slug: str) -> dict[str, object]:
        payload = get_analysis_payload(slug)
        if payload is None:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return payload

    @app.get("/api/v1/summary")
    def summary() -> dict[str, object]:
        return get_summary_payload()

    @app.get("/api/v1/search")
    def search(q: str = "", limit: int = 20, offset: int = 0) -> dict[str, object]:
        if not q.strip():
            return {
                "query": "",
                "limit": limit,
                "offset": offset,
                "hasMore": False,
                "hits": [],
            }
        return search_documents(q, limit=limit, offset=offset)

    @app.get("/api/v1/records/{crime_id}")
    def record_detail(crime_id: int) -> dict[str, object]:
        payload = get_record_detail(crime_id)
        if payload is None:
            raise HTTPException(status_code=404, detail="Record not found")
        return payload

    @app.get("/api/v1/records/{crime_id}/images")
    def record_images(crime_id: int, refresh: bool = False) -> dict[str, object]:
        payload = get_record_images(crime_id, refresh=refresh)
        if payload is None:
            raise HTTPException(status_code=404, detail="Record not found")
        return payload

    @app.get("/api/v1/records/{crime_id}/map")
    def record_map(crime_id: int) -> Response:
        payload = fetch_record_map_image(crime_id)
        if payload is None:
            raise HTTPException(status_code=404, detail="Record not found")
        content, media_type = payload
        return Response(
            content=content,
            media_type=media_type,
            headers={
                "Cache-Control": "no-store, max-age=0",
                "X-Content-Type-Options": "nosniff",
            },
        )

    @app.get("/api/v1/search/suggest")
    def search_suggest(q: str = "", limit: int = 8) -> dict[str, object]:
        if not q.strip():
            return {"query": "", "suggestions": []}
        return suggest_queries(q, limit=limit)

    @app.get("/api/v1/assets/plots/{filename}")
    def plot_asset(filename: str):
        candidate = Path(filename)
        if candidate.name != filename or any(
            part in {"..", "."} for part in candidate.parts
        ):
            raise HTTPException(status_code=400, detail="Invalid plot filename")
        if candidate.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
            raise HTTPException(status_code=400, detail="Unsupported plot asset type")
        settings = get_settings()
        file_path = settings.plots_dir / candidate.name
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Plot not found")
        return FileResponse(file_path)

    return app


app = create_app()


def run() -> None:
    settings = get_settings()
    uvicorn.run(
        "chicago_crimes_lab.api.app:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=False,
    )


if __name__ == "__main__":
    run()
