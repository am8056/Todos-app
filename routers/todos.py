from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from typing import Annotated, List
from models import Todos
from db import engine, SessionLocal
from pydantic import BaseModel,Field

router = APIRouter()

class TodoRequest(BaseModel):
    title :str = Field(..., examples=["Buy Groceries"],max_length = 30)
    description : str = Field(..., examples = ["buy milk, eggs, bread"], min_length = 10, max_length=100)
    priority : int = Field(..., examples = [1], ge=1, le = 5)
    complete:bool = Field(default = False)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
@router.get("/")
def read_db(db: db_dependency):
    return db.query(Todos).all()

@router.get("/todo/{todo_id}")
async def fetch_todo(todo_id:int,db:db_dependency):
    todos_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if todos_model is not None:
        return todos_model
    raise HTTPException(status_code=404, detail="Todo not found")

@router.post("/todo/")
async def create_todo(todo_request: TodoRequest, db: db_dependency):
    todo_model = Todos(**todo_request.dict())
    db.add(todo_model)
    db.commit()

@router.post("/todo/entries")
async def create_new_entries(todo_requests: List[TodoRequest], db: db_dependency):
    todo_models = [Todos(**todo_request.dict()) for todo_request in todo_requests]
    db.add_all(todo_models)
    db.commit()
    return {"inserted": len(todo_models)}

@router.put("/todo/update_todos/{todo_id}")
async def update_todo(db : db_dependency, todo_request: TodoRequest, todo_id:int = Path(ge= 0)):
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority  = todo_request.priority
    todo_model.complete = todo_request.complete

    db.add(todo_model)
    db.commit()

@router.delete('/todo/delete_todo/{todo_id}')
async def delete_todo(db : db_dependency, todo_id:int = Path(ge=0)):
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if todo_model is None: 
        raise HTTPException(status_code=404, detail="Todo not found")
    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()