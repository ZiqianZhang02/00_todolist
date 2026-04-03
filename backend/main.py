from fastapi import FastAPI, HTTPException, Query, UploadFile, File, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from database import Base, engine
from models import TaskModel, AttachmentModel
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
import os
import shutil
from pathlib import Path

UPLOAD_DIR = Path("uploads")
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ToDoList API")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR.absolute())), name="uploads")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ""
    completed: bool = False
    due_date: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    due_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    attachments: List[dict] = []

    class Config:
        orm_mode = True


@app.get("/api/tasks", response_model=List[TaskResponse])
def get_tasks(
    status: str = Query("all", pattern="^(all|pending|completed)$"),
    keyword: str = Query(""),
    db: Session = Depends(get_db)
):
    query = db.query(TaskModel)
    if status == "pending":
        query = query.filter(TaskModel.completed == False)
    elif status == "completed":
        query = query.filter(TaskModel.completed == True)
    if keyword:
        query = query.filter(
            (TaskModel.title.contains(keyword)) | (TaskModel.description.contains(keyword))
        )
    tasks = query.order_by(TaskModel.due_date.asc().nullslast(), TaskModel.created_at.desc()).all()
    result = []
    for task in tasks:
        task_dict = {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "due_date": task.due_date,
            "created_at": task.created_at,
            "updated_at": task.updated_at,
            "attachments": [
                {"id": a.id, "filename": a.filename}
                for a in task.attachments
            ]
        }
        result.append(task_dict)
    return result


@app.post("/api/tasks", response_model=TaskResponse)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    db_task = TaskModel(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return {
        "id": db_task.id,
        "title": db_task.title,
        "description": db_task.description,
        "completed": db_task.completed,
        "due_date": db_task.due_date,
        "created_at": db_task.created_at,
        "updated_at": db_task.updated_at,
        "attachments": []
    }


@app.put("/api/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task: TaskUpdate, db: Session = Depends(get_db)):
    db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    update_data = task.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)
    db_task.updated_at = datetime.now()
    db.commit()
    db.refresh(db_task)
    return {
        "id": db_task.id,
        "title": db_task.title,
        "description": db_task.description,
        "completed": db_task.completed,
        "due_date": db_task.due_date,
        "created_at": db_task.created_at,
        "updated_at": db_task.updated_at,
        "attachments": [{"id": a.id, "filename": a.filename} for a in db_task.attachments]
    }


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    for attachment in db_task.attachments:
        if os.path.exists(attachment.filepath):
            os.remove(attachment.filepath)
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted"}


@app.post("/api/tasks/{task_id}/attachment")
def upload_attachment(task_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    db_task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    UPLOAD_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    filename = f"{timestamp}_{file.filename}"
    filepath = UPLOAD_DIR / filename
    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)
    attachment = AttachmentModel(task_id=task_id, filename=file.filename, filepath=str(filepath))
    db.add(attachment)
    db.commit()
    return {"id": attachment.id, "filename": attachment.filename}


@app.get("/api/tasks/{task_id}/attachment/{attachment_id}")
def download_attachment(task_id: int, attachment_id: int, db: Session = Depends(get_db)):
    attachment = db.query(AttachmentModel).filter(
        AttachmentModel.id == attachment_id,
        AttachmentModel.task_id == task_id
    ).first()
    if not attachment or not os.path.exists(attachment.filepath):
        raise HTTPException(status_code=404, detail="Attachment not found")
    
    media_type = None
    ext = attachment.filename.split('.')[-1].lower()
    if ext in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
        media_type = f"image/{ext}"
    elif ext == 'pdf':
        media_type = "application/pdf"
    
    return FileResponse(attachment.filepath, filename=attachment.filename, media_type=media_type)


@app.delete("/api/tasks/{task_id}/attachment/{attachment_id}")
def delete_attachment(task_id: int, attachment_id: int, db: Session = Depends(get_db)):
    attachment = db.query(AttachmentModel).filter(
        AttachmentModel.id == attachment_id,
        AttachmentModel.task_id == task_id
    ).first()
    if not attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")
    if os.path.exists(attachment.filepath):
        os.remove(attachment.filepath)
    db.delete(attachment)
    db.commit()
    return {"message": "Attachment deleted"}


@app.get("/", response_class=HTMLResponse)
def root():
    with open("../frontend/index.html", "r") as f:
        return HTMLResponse(content=f.read())