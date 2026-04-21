from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
import uuid
from typing import Dict, Any

from app.workflow.graph import run_workflow

router = APIRouter()

# In-memory store for task states (Use a DB in production)
TASKS_DB: Dict[str, Dict[str, Any]] = {}

class TaskRequest(BaseModel):
    objective: str

class TaskResponse(BaseModel):
    task_id: str
    status: str

@router.post("/workflow/submit-task", response_model=TaskResponse)
async def submit_task(request: TaskRequest, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    TASKS_DB[task_id] = {
        "status": "pending",
        "objective": request.objective,
        "result": None
    }
    
    # Run the workflow in the background to not block the API response
    background_tasks.add_task(execute_workflow_task, task_id, request.objective)
    
    return TaskResponse(task_id=task_id, status="pending")

@router.get("/workflow/{task_id}/status")
async def get_task_status(task_id: str):
    if task_id not in TASKS_DB:
        raise HTTPException(status_code=404, detail="Task not found")
    return TASKS_DB[task_id]

def execute_workflow_task(task_id: str, objective: str):
    TASKS_DB[task_id]["status"] = "in_progress"
    try:
        # Calls the LangGraph execution block
        result = run_workflow(objective)
        TASKS_DB[task_id]["status"] = "completed"
        TASKS_DB[task_id]["result"] = result
    except Exception as e:
        TASKS_DB[task_id]["status"] = "failed"
        TASKS_DB[task_id]["error"] = str(e)
