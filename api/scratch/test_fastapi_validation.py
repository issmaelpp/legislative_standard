# scratch/test_fastapi_validation.py
from __future__ import annotations
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Field
from typing import Optional

app = FastAPI()

class PersonTest(SQLModel, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    name: str

@app.post("/test")
def create_person(person: PersonTest):
    return {"message": "Success", "person": person.model_dump()}

client = TestClient(app)
response = client.post("/test", json={"gender": "male"})
print("Response Status Code:", response.status_code)
print("Response JSON:", response.json())
