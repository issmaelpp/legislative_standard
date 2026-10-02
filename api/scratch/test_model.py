# scratch/test_model.py
from __future__ import annotations
import sys
print("Python version:", sys.version)

try:
    from sqlmodel import SQLModel, Field
    from typing import Optional

    class TestArea(SQLModel, table=True):
        id: Optional[str] = Field(default=None, primary_key=True)
        name: str

    print("Success! SQLModel evaluated successfully.")
except Exception as e:
    import traceback
    traceback.print_exc()
