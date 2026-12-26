import hashlib
import hmac
import json
import logging
import secrets
import time
from collections import defaultdict, deque
from datetime import timedelta
from pathlib import Path
from threading import Lock

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm.exc import StaleDataError
from starlette.exceptions import HTTPException as HTTPError

from .. import db
from .models import Audit

logger = logging.getLogger("uvicorn.error")
hasher = PasswordHasher(time_cost=3, memory_cost=32768, parallelism=2)
COOKIE = "replicai_session"


def audit(s, user_id, action, resource):
    s.add(Audit(user_id=user_id, action=action, resource=str(resource)))


def confined(root: Path, path):
    file = Path(path).resolve()
    if not file.is_relative_to(root) or file == root:
        raise HTTPException(404, "File unavailable")
    return file


class RequestLimits:
    def __init__(self, app, cfg):
        self.app, self.cfg = app, cfg
        self.requests = defaultdict(deque)
        self.lock = Lock()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        request = Request(scope)
        request.state.request_id = rid = secrets.token_hex(12)
        path = scope["path"]
        start = time.monotonic()

        async def respond(message):
            if message["type"] == "http.response.start":
                message["headers"].extend(
                    [
                        *(
                            []
                            if any(k == b"x-request-id" for k, _ in message["headers"])
                            else [(b"x-request-id", rid.encode())]
                        ),
                        (b"x-content-type-options", b"nosniff"),
                        (
                            b"x-frame-options",
                            b"SAMEORIGIN"
                            if any(
                                k == b"content-type" and v.startswith(b"application/pdf")
                                for k, v in message["headers"]
                            )
                            else b"DENY",
                        ),
                        (b"permissions-policy", b"geolocation=(), microphone=(), camera=()"),
                        (b"cross-origin-resource-policy", b"same-origin"),
                        (b"cache-control", b"no-store"),
                        (b"referrer-policy", b"no-referrer"),
                    ]
                )
                route = scope.get("route")
                logger.info(
                    json.dumps(
                        dict(
                            request_id=rid,
                            method=request.method,
                            route=getattr(route, "path", None),
                            status=message["status"],
                            elapsed_ms=round((time.monotonic() - start) * 1000),
                        )
                    )
                )
            await send(message)

        async def fail(code, detail):
            await JSONResponse({"detail": detail, "request_id": rid}, status_code=code)(
                scope, receive, respond
            )

        origin = request.headers.get("origin")
        write = request.method not in ("GET", "HEAD", "OPTIONS")
        if write and origin and origin not in self.cfg.origins:
            return await fail(403, "Origin is not allowed")
        if write and request.headers.get("sec-fetch-site") == "cross-site":
            return await fail(403, "Cross-site writes are not allowed")
        expensive = (
            "/discovery/" in path
            or "/graph" in path
            or "/preview/" in path
            or path.endswith(("/doi", "/health"))
            or request.query_params.get("probe") == "true"
        )
        activity = path.startswith(
            tuple(
                "/api/v1/" + prefix
                for prefix in (
                    "workflows",
                    "agents",
                    "memory",
                    "repairs",
                    "hypotheses",
                    "optimization",
                    "approvals",
                    "system/agent",
                    "system/mcp",
                    "overview",
                    "portfolio",
                    "evaluations",
                )
            )
        )
        if write or expensive or activity:
            group = (
                "credentials"
                if path.endswith(("/login", "/register"))
                else ("activity" if activity and not write else "read" if expensive else "write")
            )
            key = (request.client.host if request.client else "", group)
            with self.lock:
                q = self.requests[key]
                while q and q[0] < start - 60:
                    q.popleft()
                blocked = len(q) >= (
                    20 if group == "credentials" else 900 if group == "activity" else 90
                )
                if not blocked:
                    q.append(start)
                if len(self.requests) > 4096:
                    self.requests = defaultdict(
                        deque,
                        {k: v for k, v in self.requests.items() if v and v[-1] > start - 60},
                    )
            if blocked:
                return await fail(429, "Too many requests. Wait a minute before retrying.")
            limit = 1_000_000
            if path.endswith(("/upload", "/papers")):
                # Starlette spools multipart bodies before normal endpoint dependencies.
                if not request.cookies.get(COOKIE) and not request.headers.get("authorization"):
                    return await fail(401, "Sign in before uploading")
                limit += (
                    self.cfg.dataset_mb * 1000000
                    if path.endswith("/datasets/upload")
                    else self.cfg.limit * (self.cfg.max_batch if path.endswith("/upload") else 1)
                )
            length = request.headers.get("content-length", "0")
            if not length.isdecimal() or len(length) > 12 or int(length) > limit:
                return await fail(413, "Request exceeds upload limit")
        remaining = limit if write else 1_000_000

        async def bounded():
            nonlocal remaining
            msg = await receive()
            remaining -= len(msg.get("body", b""))
            if remaining < 0:
                raise HTTPException(413, "Request exceeds upload limit")
            return msg

        await self.app(scope, bounded, respond)


def protect(app, cfg):
    app.add_middleware(RequestLimits, cfg=cfg)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
        expose_headers=["X-Request-ID"],
    )

    @app.exception_handler(HTTPError)
    @app.exception_handler(RequestValidationError)
    @app.exception_handler(Exception)
    @app.exception_handler(SQLAlchemyError)
    @app.exception_handler(StaleDataError)
    @app.exception_handler(IntegrityError)
    async def error(request, exc):
        code, detail = 500, "Internal service error. Retry or contact the operator."
        if isinstance(exc, HTTPError):
            code, detail = exc.status_code, exc.detail
        elif isinstance(exc, RequestValidationError):
            code, detail = (
                422,
                " · ".join(
                    f"{(e['loc'] or ['request'])[-1]} — {e['msg']}" for e in exc.errors()[:4]
                ),
            )
        elif isinstance(exc, (IntegrityError, StaleDataError)):
            code, detail = (
                409,
                "Duplicate or conflicting record. Refresh and try again.",
            )
        elif isinstance(exc, SQLAlchemyError):
            code, detail = (
                503,
                "Database unavailable. Check DATABASE_URL and migrations.",
            )
        rid = getattr(request.state, "request_id", "")
        if code >= 500:
            logger.error(json.dumps(dict(request_id=rid, error=type(exc).__name__)))
        return JSONResponse(
            dict(detail=detail, request_id=rid),
            status_code=code,
            headers={"X-Request-ID": rid} if code == 500 else {},
        )


def digest(request):
    auth = request.headers.get("authorization")
    if auth:
        if not auth.startswith("Bearer "):
            raise HTTPException(401, "Invalid authorization")
        return hashlib.sha256(auth[7:].encode()).hexdigest()
    token = request.cookies.get(COOKIE)
    if not token:
        raise HTTPException(401, "Sign in to continue")
    return hmac.new(request.app.state.cookie_key, token.encode(), "sha256").hexdigest()


def install_auth(app, cfg, user, session, Credentials, verify_password):
    app.state.cookie_key = cfg.auth_secret.get_secret_value().encode() or secrets.token_bytes(32)
    dummy = hasher.hash(secrets.token_hex(32))

    def issue(s, u, response, cookie):
        token = secrets.token_urlsafe(32)
        hashed = (
            hmac.new(app.state.cookie_key, token.encode(), "sha256").hexdigest()
            if cookie
            else hashlib.sha256(token.encode()).hexdigest()
        )
        s.add(
            db.Session(
                user_id=u.id,
                token_hash=hashed,
                expires_at=db.now() + timedelta(hours=cfg.session_hours),
            )
        )
        s.execute(delete(db.Session).where(db.Session.expires_at <= db.now()))
        audit(s, u.id, "session.issued", u.id)
        s.commit()
        ttl = cfg.session_hours * 3600
        if cookie:
            response.set_cookie(
                COOKIE,
                token,
                httponly=True,
                secure=cfg.app_env == "production",
                samesite="strict",
                max_age=ttl,
            )
            return {"id": u.id, "email": u.email, "expires_in": ttl}
        return {"access_token": token, "token_type": "bearer", "expires_in": ttl}

    @app.post("/api/v1/auth/register", status_code=201)
    @app.post("/auth/register", status_code=201)
    def register(body: Credentials, s=Depends(session)):
        email = body.email.lower()
        if s.scalar(select(db.User.id).where(db.User.email == email)):
            raise HTTPException(409, "Email already registered")
        u = db.User(email=email, password_hash=hasher.hash(body.password))
        s.add(u)
        s.flush()
        audit(s, u.id, "register", u.id)
        s.commit()
        return {"id": u.id, "email": u.email}

    @app.post("/api/v1/auth/login")
    @app.post("/auth/login")
    def login(body: Credentials, request: Request, response: Response, s=Depends(session)):
        u = s.scalar(select(db.User).where(db.User.email == body.email.lower()))
        encoded = u.password_hash if u else dummy
        try:
            valid = (
                hasher.verify(encoded, body.password)
                if encoded.startswith("$argon2")
                else verify_password(body.password, encoded)
            )
        except (VerificationError, InvalidHashError):
            valid = False
        if not valid or not u:
            raise HTTPException(401, "Invalid credentials")
        if not encoded.startswith("$argon2") or hasher.check_needs_rehash(encoded):
            u.password_hash = hasher.hash(body.password)
        return issue(s, u, response, request.url.path.startswith("/api/v1/"))

    def revoke(request, s, u):
        removed = s.execute(
            delete(db.Session).where(
                db.Session.token_hash == digest(request), db.Session.user_id == u.id
            )
        )
        if removed.rowcount != 1:
            raise HTTPException(401, "Session expired")
        audit(s, u.id, "session.revoked", u.id)

    @app.post("/api/v1/auth/refresh")
    def refresh(request: Request, response: Response, u=Depends(user), s=Depends(session)):
        revoke(request, s, u)
        return issue(s, u, response, True)

    @app.post("/api/v1/auth/logout")
    @app.post("/auth/logout")
    def logout(request: Request, response: Response, u=Depends(user), s=Depends(session)):
        revoke(request, s, u)
        s.commit()
        response.delete_cookie(COOKIE)
        return {"status": "signed out"}

    @app.get("/api/v1/auth/me")
    @app.get("/me")
    def profile(u=Depends(user)):
        return {"id": u.id, "email": u.email}
