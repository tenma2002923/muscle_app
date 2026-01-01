from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import date
from .database import Base
from sqlalchemy import Column, Integer, String
from db.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    body_part = Column(String)
    memo = Column(String)

    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User")


# class Record(Base):
#     __tablename__ = "records"
#     id = Column(Integer, primary_key=True)
#     date = Column(Date, default=date.today)
#     weight = Column(Float)
#     reps = Column(Integer)
#     sets = Column(Integer)
#     exercise_id = Column(Integer, ForeignKey("exercises.id"))

#     exercise = relationship("Exercise", back_populates="records")

class Record(Base):
    __tablename__ = "records"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exercise_id = Column(Integer, ForeignKey("exercises.id"), nullable=False)

    weight = Column(Float)
    reps = Column(Integer)
    sets = Column(Integer)
    date = Column(DateTime, default=datetime.utcnow)

    user = relationship("User")
    exercise = relationship("Exercise")
