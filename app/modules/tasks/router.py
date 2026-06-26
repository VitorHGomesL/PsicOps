from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.modules.tasks.schemas import TaskCreate, TaskResponse, TaskUpdate
from app.modules.tasks.service import TaskService


router = APIRouter(prefix="/tasks", tags=["Tasks"])


def get_task_service(
    db: Annotated[Session, Depends(get_db)],
) -> TaskService:
    return TaskService(db)


TaskServiceDependency = Annotated[TaskService, Depends(get_task_service)]


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_task(
    data: TaskCreate,
    service: TaskServiceDependency,
) -> TaskResponse:
    return service.create_task(data)


@router.get("/", response_model=list[TaskResponse])
def list_tasks(
    service: TaskServiceDependency,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[TaskResponse]:
    return service.list_tasks(skip=skip, limit=limit)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    service: TaskServiceDependency,
    task_id: Annotated[int, Path(gt=0)],
) -> TaskResponse:
    return service.get_task(task_id)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    data: TaskUpdate,
    service: TaskServiceDependency,
    task_id: Annotated[int, Path(gt=0)],
) -> TaskResponse:
    return service.update_task(task_id, data)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_task(
    service: TaskServiceDependency,
    task_id: Annotated[int, Path(gt=0)],
) -> Response:
    service.delete_task(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
