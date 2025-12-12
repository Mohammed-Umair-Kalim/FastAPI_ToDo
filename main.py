from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel, constr, conint, condecimal
from typing import List, Optional
from datetime import datetime
import uuid

# FastAPI app initialization
app = FastAPI()

# In-memory store for todos
todos = {}

# Pydantic Models for validation
class TodoBase(BaseModel):
    title: constr(min_length=1, max_length=100)  # Title must be non-empty and max 100 chars
    description: Optional[constr(max_length=500)] = None  # Optional, max 500 chars
    due_date: Optional[datetime] = None  # Optional ISO 8601 date
    priority: Optional[conint(ge=1, le=5)] = 3  # Priority between 1 and 5 (default 3)
    completed: bool = False  # Default value for completed is False

class TodoCreate(TodoBase):
    pass  # Same as base for create

class TodoUpdate(TodoBase):
    title: Optional[constr(min_length=1, max_length=100)]  # Optional, but still valid title

class TodoResponse(TodoBase):
    id: int

# Helper function to generate unique IDs for todos
def generate_id():
    return max(todos.keys(), default=0) + 1

@app.get("/", status_code=200)
async def health_check():
    return {"message": "TODO API is up and running!"}

# Endpoint to create a new todo
@app.post("/todos", response_model=TodoResponse, status_code=201)
async def create_todo(todo: TodoCreate):
    todo_id = generate_id()
    new_todo = {**todo.dict(), "id": todo_id}
    todos[todo_id] = new_todo
    return new_todo

# Endpoint to list all todos
@app.get("/todos", response_model=List[TodoResponse], status_code=200)
async def get_all_todos():
    return [TodoResponse(**todo) for todo in todos.values()]

# Endpoint to get a single todo by ID
@app.get("/todos/{todo_id}", response_model=TodoResponse, status_code=200)
async def get_todo(todo_id: int):
    todo = todos.get(todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found.")
    return TodoResponse(**todo)

# Endpoint to update an existing todo (replace entire object)
@app.put("/todos/{todo_id}", response_model=TodoResponse, status_code=200)
async def update_todo(todo_id: int, todo: TodoUpdate):
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found.")
    updated_todo = {**todos[todo_id], **todo.dict(exclude_unset=True)}
    todos[todo_id] = updated_todo
    return TodoResponse(**updated_todo)

# Endpoint to partially update an existing todo
@app.patch("/todos/{todo_id}", response_model=TodoResponse, status_code=200)
async def partial_update_todo(todo_id: int, todo: TodoUpdate):
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found.")
    updated_todo = {**todos[todo_id], **todo.dict(exclude_unset=True)}
    todos[todo_id] = updated_todo
    return TodoResponse(**updated_todo)

# Endpoint to delete a todo by ID
@app.delete("/todos/{todo_id}", status_code=204)
async def delete_todo(todo_id: int):
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found.")
    del todos[todo_id]
    return {"message": f"Todo with ID {todo_id} deleted successfully."}

# Bonus: Toggle the completed status of a todo
@app.patch("/todos/{todo_id}/toggle", response_model=TodoResponse, status_code=200)
async def toggle_todo_status(todo_id: int):
    if todo_id not in todos:
        raise HTTPException(status_code=404, detail=f"Todo with ID {todo_id} not found.")
    todo = todos[todo_id]
    todo['completed'] = not todo['completed']
    todos[todo_id] = todo
    return TodoResponse(**todo)
