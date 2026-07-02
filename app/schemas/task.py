from pydantic import Field
from pydantic import BaseModel

class CreateTask(BaseModel):
    title: str = Field(..., min_length=3, examples=["Buy groceries"])
    description: str | None = Field(None, examples=["Milk, Eggs, Bread"])

class UpdateTask(BaseModel):
    title: str | None = Field(None, examples="Task one")
    description: str | None = Field(None, examples="Description one")
    