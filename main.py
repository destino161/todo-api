from fastapi import Depends
from sqlalchemy.orm import Session
from database import get_db
from models import Todo
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import auth
from auth import get_current_user
from auth import user_dependency
app = FastAPI()
app.include_router(auth.router)

class Item(BaseModel):
    id: int | None = None
    text: str = None
    is_done : bool = False
    model_config = {"from_attributes": True}

@app.get("/") #this is for root directory
def read_root():
    return {"Hello": "World"}


@app.post("/items", response_model=Item)
def create_item(user: user_dependency, item: Item, db: Session = Depends(get_db)):
    todo = Todo(text=item.text, is_done=item.is_done, user_id=user["user_id"])
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo

@app.get("/items", response_model=list[Item])
def list_items(user: user_dependency, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(Todo).filter(Todo.user_id == user["user_id"]).limit(limit).all()


@app.get("/items/{item_id}", response_model=Item)
def get_item(user: user_dependency, item_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(
        Todo.id == item_id, Todo.user_id == user["user_id"]
    ).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return todo

@app.put("/items/{item_id}", response_model=Item)
def update_item(user: user_dependency, item_id: int, item: Item, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(
        Todo.id == item_id, Todo.user_id == user["user_id"]
    ).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Item not found")
    todo.text = item.text
    todo.is_done = item.is_done
    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/items/{item_id}")
def delete_item(user: user_dependency, item_id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(
        Todo.id == item_id, Todo.user_id == user["user_id"]
    ).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(todo)
    db.commit()
    return {"message": "deleted"}

