from sqlalchemy.orm import Session
from .models import Exercise, Record
from sqlalchemy import func
from .models import Record, Exercise
from datetime import date
from .models import Record
from sqlalchemy import extract
from .models import Record
from db.models import User
from auth import hash_password

def create_record(db, exercise_id, weight, reps, sets, user_id):
    record = Record(
        exercise_id=exercise_id,
        weight=weight,
        reps=reps,
        sets=sets,
        user_id=user_id
    )
    db.add(record)
    db.commit()

def create_user(db, username: str, password: str):
    user = User(
        username=username,
        hashed_password=hash_password(password)
    )
    db.add(user)
    db.commit()
    return user

def get_user_by_username(db, username: str):
    return db.query(User).filter(User.username == username).first()

def get_training_days(db, year: int, month: int):
    """
    指定月に記録がある「日」のリストを返す
    """
    days = (
        db.query(Record.date)
        .filter(extract("year", Record.date) == year)
        .filter(extract("month", Record.date) == month)
        .all()
    )

    # date -> day(int) に変換（重複排除）
    return sorted({d.date.day for d in days})

def get_records_by_date(db, target_date: date):
    return (
        db.query(Record)
        .filter(Record.date == target_date)
        .all()
    )

def get_exercise_rankings(db):
    """
    種目ごとの最高重量・最大1RMを返す
    """
    records = (
        db.query(
            Exercise.id,
            Exercise.name,
            func.max(Record.weight).label("max_weight"),
            func.max(Record.weight * (1 + Record.reps / 30)).label("max_1rm")
        )
        .join(Record)
        .group_by(Exercise.id, Exercise.name)
        .all()
    )

    return records

def get_exercises(db: Session):
    return db.query(Exercise).all()

def create_exercise(db, name, body_part, memo, user_id):
    exercise = Exercise(
        name=name,
        body_part=body_part,
        memo=memo,
        user_id=user_id,
    )
    db.add(exercise)
    db.commit()


# def create_record(db: Session, exercise_id: int, weight: float, reps: int, sets: int):
#     record = Record(
#         exercise_id=exercise_id,
#         weight=weight,
#         reps=reps,
#         sets=sets
#     )
#     db.add(record)
#     db.commit()

def get_records(db: Session):
    return db.query(Record).order_by(Record.date.desc()).all()

def delete_record(db, record_id: int):
    record = db.query(Record).filter(Record.id == record_id).first()
    if record:
        db.delete(record)
        db.commit()

def get_records_by_exercise(db, exercise_id: int):
    return (
        db.query(Record)
        .filter(Record.exercise_id == exercise_id)
        .order_by(Record.date)
        .all()
    )

def get_records_by_user(db, user_id):
    return (
        db.query(Record)
        .filter(Record.user_id == user_id)
        .all()
    )

def get_records_by_user(db, user_id: int):
    return (
        db.query(Record)
        .filter(Record.user_id == user_id)
        .order_by(Record.date.desc())
        .all()
    )

def get_records_for_exercise(db, exercise_id, user_id):
    return (
        db.query(Record)
        .filter(
            Record.exercise_id == exercise_id,
            Record.user_id == user_id
        )
        .order_by(Record.date)
        .all()
    )

def get_exercises_by_user(db, user_id: int):
    return db.query(Exercise).filter(Exercise.user_id == user_id).all()
