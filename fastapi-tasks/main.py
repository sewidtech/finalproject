from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os

app = FastAPI(
    title="Final Project: Task Management API",
    description="A complete backend for managing tasks with file persistence",
    version="1.0.0"
)

TASKS_FILE = "tasks.txt"

class TaskCreate(BaseModel):
    title: str 
    description: str | None = None 
    completed: bool = False

class Task(TaskCreate):
    id: int 

def load_tasks():
    
    if not os.path.exists(TASKS_FILE): 
        return []
    with open(TASKS_FILE, "r") as f:
       
        return [json.loads(line) for line in f if line.strip()]

def save_tasks(tasks):
    
    with open(TASKS_FILE, "w") as f: 
        for task in tasks:
            
            f.write(json.dumps(task) + "\n")


@app.get("/")
def root_check():
    
    return {"message": "Task Management API is running"}

@app.get("/tasks", response_model=list[Task])
def get_all_tasks(completed: bool | None = None):
    
    tasks = load_tasks()
    if completed is not None:
        return [t for t in tasks if t["completed"] == completed]
    return tasks

@app.get("/tasks/stats")
def get_task_statistics():
    
    tasks = load_tasks()
    total = len(tasks)
    completed_count = len([t for t in tasks if t["completed"]])
    pending_count = total - completed_count
    percentage = (completed_count / total * 100) if total > 0 else 0
    
    return {
        "total_tasks": total,
        "completed_count": completed_count,
        "pending_count": pending_count,
        "completion_percentage": f"{percentage:.1f}%"
    }

@app.get("/tasks/{task_id}", response_model=Task)
def get_single_task(task_id: int):
    
    tasks = load_tasks()
    task = next((t for t in tasks if t["id"] == task_id), None)
    if not task:
        
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.post("/tasks", response_model=Task)
def create_task(task_data: TaskCreate):
    
    tasks = load_tasks()
    
    new_id = max([t["id"] for t in tasks], default=0) + 1
    
    new_task = task_data.model_dump()
    new_task["id"] = new_id
    
    tasks.append(new_task)
    save_tasks(tasks) 
    return new_task

@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, updated_task: TaskCreate):
    
    tasks = load_tasks()
    for i, t in enumerate(tasks):
        if t["id"] == task_id:
            tasks[i] = updated_task.model_dump()
            tasks[i]["id"] = task_id
            save_tasks(tasks)
            return tasks[i]
    raise HTTPException(status_code=404, detail="Task not found")

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t["id"] != task_id]
    if len(new_tasks) == len(tasks):
        raise HTTPException(status_code=404, detail="Task not found")
    save_tasks(new_tasks) 
    return {"message": f"Task {task_id} deleted successfully"}

@app.delete("/tasks")
def delete_all_tasks():
    
    save_tasks([])
    return {"message": "All tasks cleared"}