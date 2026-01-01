from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from fastapi.responses import JSONResponse
from datetime import date
import calendar

from db.database import Base, engine, SessionLocal
from db import crud

from starlette.middleware.sessions import SessionMiddleware
from auth import verify_password
from fastapi.responses import RedirectResponse
from fastapi import Depends
from fastapi import HTTPException, status

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.add_middleware(
    SessionMiddleware,
    secret_key="super-secret-key"
)

def login_required(request: Request):
    if "user_id" not in request.session:
        raise HTTPException(
            status_code=status.HTTP_303_SEE_OTHER,
            headers={"Location": "/login"}
        )

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    user = crud.get_user_by_username(db, username)

    if not user or not verify_password(password, user.hashed_password):
        return RedirectResponse("/login", status_code=303)

    request.session["user_id"] = user.id
    return RedirectResponse("/", status_code=303)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)

@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@app.post("/register")
def register(username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    crud.create_user(db, username, password)
    return RedirectResponse("/login", status_code=303)

def calc_1rm(weight: float, reps: int) -> float:
    return round(weight * (1 + reps / 30), 1)

@app.get("/")
def index(request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    db = SessionLocal()

    exercises = crud.get_exercises_by_user(db, user_id)
    records = crud.get_records_by_user(db, user_id)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "exercises": exercises,
            "records": records,
            "today": date.today().isoformat(),
        }
    )

@app.get("/record/graph/{exercise_id}")
def record_graph(exercise_id: int):
    db = SessionLocal()
    records = crud.get_records_by_exercise(db, exercise_id)

    data = [
        {
            "date": r.date.strftime("%Y-%m-%d"),
            "weight": r.weight
        }
        for r in records
    ]
    return JSONResponse(content=data)

@app.get("/date/{target_date}")
def records_by_date(request: Request, target_date: date):
    db = SessionLocal()
    records = crud.get_records_by_date(db, target_date)
    exercises = crud.get_exercises(db)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "records": records,
            "exercises": exercises,
            "selected_date": target_date
        }
    )

@app.post("/exercise/add")
def add_exercise(
    request: Request,
    name: str = Form(...),
    body_part: str = Form(""),
    memo: str = Form(""),
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    db = SessionLocal()
    crud.create_exercise(db, name, body_part, memo, user_id)

    return RedirectResponse("/", status_code=303)

@app.post("/record/add")
def add_record(
    request: Request,
    exercise_id: int = Form(...),
    weight: float = Form(1),
    reps: int = Form(...),
    sets: int = Form(...)
):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse("/login", status_code=303)

    db = SessionLocal()
    crud.create_record(db, exercise_id, weight, reps, sets, user_id)

    return RedirectResponse(url="/", status_code=303)

@app.post("/record/delete")
def delete_record(record_id: int = Form(...)):
    db = SessionLocal()
    crud.delete_record(db, record_id)
    return RedirectResponse(url="/", status_code=303)

@app.get("/calendar")
def calendar_view(request: Request, year: int | None = None, month: int | None = None):
    today = date.today()
    year = year or today.year
    month = month or today.month

    cal = calendar.monthcalendar(year, month)

    db = SessionLocal()
    training_days = crud.get_training_days(db, year, month)

    return templates.TemplateResponse(
        "calendar.html",
        {
            "request": request,
            "year": year,
            "month": month,
            "calendar": cal,
            "training_days": training_days
        }
    )

@app.post("/record/add")
def add_record(
    request: Request,
    exercise_id: int = Form(...),
    weight: float = Form(...),
    reps: int = Form(...),
    sets: int = Form(...)
):
    user_id = request.session["user_id"]

    db = SessionLocal()
    crud.create_record(db, exercise_id, weight, reps, sets, user_id)

    return RedirectResponse("/", status_code=303)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
