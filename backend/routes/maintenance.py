"""
PredictaGuard 2.0 — Maintenance routes

POST  /maintenance/schedule/{machine_id}  → add task to heapq repair queue
GET   /maintenance/queue                  → return all pending tasks sorted by priority
PATCH /maintenance/complete/{task_id}     → mark task as completed
"""
import heapq
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from backend.store import store
from backend.models.schemas import MaintenanceRequest, MaintenanceTask

router = APIRouter(prefix="/maintenance", tags=["maintenance"])


@router.post("/schedule/{machine_id}", response_model=MaintenanceTask)
def schedule_task(machine_id: str, req: MaintenanceRequest):
    """Add a repair task to the priority queue."""
    ts = datetime.now(timezone.utc).isoformat()

    with store["_lock"]:
        store["_task_counter"] += 1
        task_id = f"TASK-{store['_task_counter']:05d}"

        task = {
            "task_id": task_id,
            "machine_id": machine_id,
            "domain": req.domain,
            "priority": req.priority,
            "notes": req.notes,
            "status": "pending",
            "created_at": ts,
            "completed_at": None,
        }

        # heapq uses (priority, counter, task) to ensure stable ordering
        heapq.heappush(store["repair_queue"], (req.priority, store["_task_counter"], task))
        store["repair_tasks"][task_id] = task

    return task


@router.get("/queue", response_model=list[MaintenanceTask])
def get_queue():
    """Return all pending tasks sorted by priority."""
    with store["_lock"]:
        # Rebuild sorted list from heap (heap is only partially ordered)
        tasks = sorted(store["repair_queue"], key=lambda x: (x[0], x[1]))
        pending = [t[2] for t in tasks if t[2]["status"] == "pending"]
    return pending


@router.patch("/complete/{task_id}", response_model=MaintenanceTask)
def complete_task(task_id: str):
    """Mark a repair task as completed."""
    with store["_lock"]:
        task = store["repair_tasks"].get(task_id)
        if not task:
            raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

        task["status"] = "completed"
        task["completed_at"] = datetime.now(timezone.utc).isoformat()

    return task
