from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database.database import get_db
from models.crop_task import CropTask
from models.farm import Farm
from models.user import User
from api.auth import get_current_user


router = APIRouter(
    prefix="/api/v1/crop-calendar",
    tags=["Crop Calendar"]
)


class CropTaskCreate(BaseModel):
    farm_id: int
    title: str
    description: Optional[str] = None
    task_date: date
    category: Optional[str] = None


class CropTaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    task_date: Optional[date] = None
    category: Optional[str] = None
    is_completed: Optional[bool] = None


def task_to_dict(task):
    return {
        "id": task.id,
        "farm_id": task.farm_id,
        "user_id": task.user_id,
        "title": task.title,
        "description": task.description,
        "task_date": task.task_date.isoformat(),
        "category": task.category,
        "is_completed": task.is_completed
    }


@router.post("/")
def create_task(
    task_data: CropTaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    farm = db.query(Farm).filter(
        Farm.id == task_data.farm_id,
        Farm.user_id == current_user.id
    ).first()

    if not farm:
        raise HTTPException(
            status_code=404,
            detail="Farm not found"
        )

    task = CropTask(
        farm_id=farm.id,
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
        task_date=task_data.task_date,
        category=task_data.category
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return {
        "status": "success",
        "task": task_to_dict(task)
    }


@router.get("/")
def get_tasks(
    farm_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(CropTask).filter(
        CropTask.user_id == current_user.id
    )

    if farm_id is not None:
        query = query.filter(
            CropTask.farm_id == farm_id
        )

    tasks = query.order_by(CropTask.task_date).all()

    return {
        "status": "success",
        "total_tasks": len(tasks),
        "tasks": [task_to_dict(task) for task in tasks]
    }


@router.put("/{task_id}")
def update_task(
    task_id: int,
    task_data: CropTaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(CropTask).filter(
        CropTask.id == task_id,
        CropTask.user_id == current_user.id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    update_data = task_data.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return {
        "status": "success",
        "task": task_to_dict(task)
    }


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(CropTask).filter(
        CropTask.id == task_id,
        CropTask.user_id == current_user.id
    ).first()

    if not task:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    db.delete(task)
    db.commit()

    return {
        "status": "success",
        "message": "Crop task deleted successfully",
        "task_id": task_id
    }