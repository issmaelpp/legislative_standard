from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.data_paths import STATIC_DIR
from app.core.limiter import limiter, public_read_limit
from app.db import init_db
from app.routes.people import router as people_router
from app.routes.organizations import router as org_router
from app.routes.areas import router as area_router
from app.routes.posts import router as post_router
from app.routes.memberships import router as membership_router
from app.routes.motions import router as motion_router
from app.routes.events import router as event_router
from app.routes.vote_events import router as vote_event_router
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.oauth import router as oauth_router
from app.routes.speeches import router as speech_router
from app.routes.legislative_stages import router as legislative_stages_router
from app.routes.committee_reports import router as committee_reports_router
from app.routes.agenda_items import router as agenda_items_router
from app.routes.attendance import router as attendance_router
from app.routes.minutes import router as minutes_router
from app.routes.upload import router as upload_router
from app.routes.web import router as web_router
from app.routes.citizen_notes import router as citizen_notes_router
from app.routes.document_templates import router as document_templates_router
from app.routes.export import router as export_router
from app.routes.feeds import router as feeds_router
from app.routes.communications import router as communications_router
from app.routes.dashboard import router as dashboard_router

templates = Jinja2Templates(directory="app/templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.templates = templates
    init_db()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="API REST basada en la especificacion Popolo Project para datos legislativos abiertos.",
    version="1.0.0",
    lifespan=lifespan
)

# --------------- Rate Limiting ---------------
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# --------------- Security Headers Middleware ---------------
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    if settings.ENVIRONMENT == "development":
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' cdn.jsdelivr.net; "
            "img-src 'self' data:; "
            "font-src 'self' data:"
        )
    else:
        response.headers["Content-Security-Policy"] = "default-src 'self'"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

# --------------- CSRF Protection Middleware ---------------
CSRF_EXEMPT_PATHS = [
    f"{settings.API_V1_STR}/auth/login",
    f"{settings.API_V1_STR}/auth/register",
    f"{settings.API_V1_STR}/auth/refresh",
    f"{settings.API_V1_STR}/auth/logout",
    f"{settings.API_V1_STR}/auth/forgot-password",
    f"{settings.API_V1_STR}/auth/reset-password",
    f"{settings.API_V1_STR}/oauth",
    f"{settings.API_V1_STR}/upload",
    f"{settings.API_V1_STR}/notas/tracking",
    f"{settings.API_V1_STR}/notas",
    f"{settings.API_V1_STR}/templates",
    f"{settings.API_V1_STR}/export",
    f"{settings.API_V1_STR}/feeds",
    f"{settings.API_V1_STR}/communications",
]


@app.middleware("http")
async def csrf_protection(request: Request, call_next):
    if request.method in ("POST", "PUT", "DELETE", "PATCH"):
        path = request.url.path.rstrip("/")
        if not any(path.startswith(p) for p in CSRF_EXEMPT_PATHS):
            csrf_header = request.headers.get("X-Requested-With")
            if csrf_header != "XMLHttpRequest":
                return JSONResponse(
                    status_code=403,
                    content={"detail": "CSRF token missing or invalid"}
                )
    return await call_next(request)

# --------------- CORS ---------------
cors_origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",")]

# --------------- Public Read CORS Middleware ---------------
PUBLIC_READ_PREFIXES = (
    f"{settings.API_V1_STR}/people",
    f"{settings.API_V1_STR}/organizations",
    f"{settings.API_V1_STR}/areas",
    f"{settings.API_V1_STR}/posts",
    f"{settings.API_V1_STR}/memberships",
    f"{settings.API_V1_STR}/motions",
    f"{settings.API_V1_STR}/events",
    f"{settings.API_V1_STR}/vote-events",
    f"{settings.API_V1_STR}/speeches",
    f"{settings.API_V1_STR}/legislative-stages",
    f"{settings.API_V1_STR}/committee-reports",
    f"{settings.API_V1_STR}/agenda-items",
    f"{settings.API_V1_STR}/attendance",
    f"{settings.API_V1_STR}/minutes",
    f"{settings.API_V1_STR}/notas/tracking",
    f"{settings.API_V1_STR}/export",
    f"{settings.API_V1_STR}/feeds",
)


@app.middleware("http")
async def public_read_cors(request: Request, call_next):
    path = request.url.path.rstrip("/")
    is_public = any(path.startswith(p) for p in PUBLIC_READ_PREFIXES)
    if is_public and request.method in ("GET", "HEAD", "OPTIONS"):
        if request.method == "OPTIONS":
            response = JSONResponse(content=None, status_code=204)
            response.headers["Access-Control-Allow-Origin"] = "*"
            response.headers["Access-Control-Allow-Methods"] = "GET, HEAD, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type"
            response.headers["Access-Control-Max-Age"] = "86400"
            return response
        response = await call_next(request)
        response.headers["Access-Control-Allow-Origin"] = "*"
        return response
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

app.include_router(web_router)
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(users_router, prefix=settings.API_V1_STR)
app.include_router(oauth_router, prefix=settings.API_V1_STR)
app.include_router(people_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(org_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(area_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(post_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(membership_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(motion_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(event_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(vote_event_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(speech_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(legislative_stages_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(committee_reports_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(agenda_items_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(attendance_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(minutes_router, prefix=settings.API_V1_STR, dependencies=[Depends(public_read_limit)])
app.include_router(citizen_notes_router, prefix=settings.API_V1_STR)
app.include_router(document_templates_router, prefix=settings.API_V1_STR)
app.include_router(upload_router, prefix=settings.API_V1_STR)
app.include_router(export_router, prefix=settings.API_V1_STR)
app.include_router(feeds_router, prefix=settings.API_V1_STR)
app.include_router(communications_router, prefix=settings.API_V1_STR)
app.include_router(dashboard_router, prefix=settings.API_V1_STR)
