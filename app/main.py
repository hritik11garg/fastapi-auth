from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.openapi.utils import get_openapi

from app.api.v1 import auth as auth_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine

app = FastAPI(title="Auth Service")

# ---- Swagger: Simple Bearer Token Auth ----
app.openapi_schema = None

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Auth Service",
        version="1.0.0",
        description="Authentication API with JWT",
        routes=app.routes,
    )

    security_scheme = {
        "HTTPBearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }

    if "components" not in openapi_schema:
        openapi_schema["components"] = {}

    openapi_schema["components"]["securitySchemes"] = security_scheme

    # OPTIONAL: secure all endpoints by default:
    openapi_schema["security"] = [{"HTTPBearerAuth": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
# -------------------------------------------

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth_router.router, prefix="/api/v1/auth", tags=["auth"])
