from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth_router, entities_router, org_units_router, unit_actions_router, versions_router

app = FastAPI(title="نظام تطوير الهياكل التنظيمية", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(entities_router.router)
app.include_router(versions_router.router)
app.include_router(org_units_router.router)
app.include_router(unit_actions_router.router)


@app.get("/health")
def health():
    return {"status": "ok"}
