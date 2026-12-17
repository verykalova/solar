import os
import sqlite3
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import auth, battery, db, pvgis
from .schemas import Credentials, RegisterIn, SiteIn

@asynccontextmanager
async def lifespan(_):
    db.init()
    yield

app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


# ---- error format: {"error": "..."} or {"errors": {"field": "message"}} ----
@app.exception_handler(StarletteHTTPException)
async def http_error(_, exc):
    return JSONResponse({"error": exc.detail}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_error(_, exc):
    errors: dict[str, str] = {}
    for e in exc.errors():
        loc = [str(p) for p in e["loc"]]
        field = loc[1] if len(loc) > 1 else loc[0]
        msg = e["msg"].removeprefix("Value error, ")
        errors.setdefault(field, msg)
    return JSONResponse({"errors": errors}, status_code=422)



def start_session(response: Response, conn, user_id: int, email: str) -> dict:
    token, csrf = auth.create_session(conn, user_id)
    response.set_cookie(
        auth.COOKIE_NAME, token, max_age=auth.SESSION_TTL, httponly=True,
        samesite="lax", secure=auth.COOKIE_SECURE, path="/",
    )
    return {"email": email, "csrfToken": csrf}


# auth
@app.post("/api/register", status_code=201)
def register(body: RegisterIn, response: Response, conn=Depends(db.get_db)):
    try:
        cur = conn.execute(
            "INSERT INTO users (email, password_hash, created_at) VALUES (?,?,?)",
            (body.email, auth.hash_password(body.password), int(time.time())),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(409, "An account with this email already exists")
    return start_session(response, conn, cur.lastrowid, body.email)


@app.post("/api/login", status_code=200)
def login(body: Credentials, response: Response, conn=Depends(db.get_db)):
    email = body.email.strip().lower()
    row = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()

    if not row or not auth.verify_password(body.password, row["password_hash"]):
        raise HTTPException(401, "Wrong email or password")

    return start_session(response, conn, row["id"], email)


@app.post("/api/logout", status_code=204)
def logout(request: Request, conn=Depends(db.get_db)):
    # Not CSRF-protected on purpose: the worst a forged logout does is sign someone out.
    token = request.cookies.get(auth.COOKIE_NAME)
    if token:
        auth.delete_session(conn, token)
    resp = Response(status_code=204)
    resp.delete_cookie(auth.COOKIE_NAME, path="/")
    return resp

@app.get("/api/me", status_code=200)
def me(user=Depends(auth.current_user)):
    return {"email": user["email"], "csrfToken": user["csrfToken"]}


# sites
def own_site(conn, user, site_id: str):
    try:
        sid = int(site_id)
    except ValueError:
        raise HTTPException(404, "Site not found")
    row = conn.execute(f"SELECT {SITE_COLUMNS} FROM sites WHERE id = ? AND userId = ?", (sid, user["id"])).fetchone()
    if not row:
        raise HTTPException(404, "Site not found")
    return dict(row)


SITE_COLUMNS = "id, clientName, address, latitude, longitude, roofAreaM2, peakKwp"

@app.get("/api/sites", status_code=200)
def list_sites(user=Depends(auth.current_user), conn=Depends(db.get_db)):
    rows = conn.execute(f"SELECT {SITE_COLUMNS} FROM sites WHERE userId = ? ORDER BY id", (user["id"],)).fetchall()
    return [dict(r) for r in rows]


@app.post("/api/sites", status_code=201)
def create_site(body: SiteIn, user=Depends(auth.current_user), conn=Depends(db.get_db)):
    cur = conn.execute(
        """INSERT INTO sites (userId, clientName, address, latitude, longitude, roofAreaM2, peakKwp)
           VALUES (:userId, :clientName, :address, :latitude, :longitude, :roofAreaM2, :peakKwp)""",
        {**body.model_dump(), "userId": user["id"]},
    )
    conn.commit()
    return {"id": cur.lastrowid, **body.model_dump()}


@app.get("/api/sites/{site_id}")
def get_site(site_id: str, user=Depends(auth.current_user), conn=Depends(db.get_db)):
    return own_site(conn, user, site_id)


@app.put("/api/sites/{site_id}")
def update_site(site_id: str, body: SiteIn, user=Depends(auth.current_user), conn=Depends(db.get_db)):
    site = own_site(conn, user, site_id)
    conn.execute(
        """UPDATE sites SET clientName=:clientName, address=:address, latitude=:latitude,
           longitude=:longitude, roofAreaM2=:roofAreaM2, peakKwp=:peakKwp
           WHERE id=:id AND userId=:userId""",
        {**body.model_dump(), "id": site["id"], "userId": user["id"]},
    )
    conn.commit()
    return {"id": site["id"], **body.model_dump()}


@app.delete("/api/sites/{site_id}", status_code=204)
def delete_site(site_id: str, user=Depends(auth.current_user), conn=Depends(db.get_db)):
    row = own_site(conn, user, site_id)
    conn.execute("DELETE FROM sites WHERE id = ? AND userId = ?", (row["id"], user["id"]))
    conn.commit()
    return Response(status_code=204)

# pvgis
@app.get("/api/sites/{site_id}/production")
def production(site_id: str, user=Depends(auth.current_user), conn=Depends(db.get_db)):
    s = own_site(conn, user, site_id)
    yearly, months = pvgis.monthly(s["latitude"], s["longitude"], s["peakKwp"])
    return {
        "yearlyKwh": round(yearly, 1),
        "monthlyKwh": [{"month": i + 1, "kwh": round(v, 1)} for i, v in enumerate(months)],
    }


@app.get("/api/sites/{site_id}/battery")
def battery_view(
    site_id: str,
    capacityKwh: float = Query(..., ge=0, le=1000),
    annualUseKwh: float = Query(battery.DEFAULT_ANNUAL_USE_KWH, gt=0, le=1_000_000),
    user=Depends(auth.current_user),
    conn=Depends(db.get_db),
):
    s = own_site(conn, user, site_id)
    series = pvgis.hourly(s["latitude"], s["longitude"], s["peakKwp"])
    return battery.compare(series, capacityKwh, annualUseKwh)


#  frontend
STATIC_DIR = os.environ.get("STATIC_DIR", "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
