# scratch/test_validation.py
from __future__ import annotations
from sqlmodel import SQLModel
from pydantic import ValidationError

class PersonBase(SQLModel):
    name: str

class PersonCreate(PersonBase):
    pass

try:
    p = PersonCreate()
    print("Success without name")
except ValidationError as e:
    print("ValidationError raised successfully!")
    print(e)
