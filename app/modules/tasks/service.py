from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.modules.tasks.model import Task
from app.modules.tasks.repository import TaskRepository
from app.modules.tasks.schemas import TaskCreate, TaskUpdate
from app.shared.exceptions import (
    BusinessRuleViolationError,
    ResourceNotFoundError,
)


class TaskService:
    def __init__(self, db: Session):
        self.repository = TaskRepository(db)

    def create_task(self, data: TaskCreate) -> Task:
        self._validate_dates(data.assigned_at, data.due_date)
        return self.repository.create(data.model_dump())

    def list_tasks(self, skip: int, limit: int) -> list[Task]:
        return self.repository.list_all(skip=skip, limit=limit)

    def get_task(self, task_id: int) -> Task:
        task = self.repository.get_by_id(task_id)

        if task is None:
            raise ResourceNotFoundError("Tarefa", task_id)

        return task

    def update_task(self, task_id: int, data: TaskUpdate) -> Task:
        task = self.get_task(task_id)
        update_data = data.model_dump(exclude_unset=True)

        assigned_at = update_data.get("assigned_at", task.assigned_at)
        due_date = update_data.get("due_date", task.due_date)
        self._validate_dates(assigned_at, due_date)

        return self.repository.update(task, update_data)

    def delete_task(self, task_id: int) -> None:
        task = self.get_task(task_id)
        self.repository.delete(task)

    @staticmethod
    def _validate_dates(
        assigned_at: datetime | None,
        due_date: datetime | None,
    ) -> None:
        if assigned_at is None or due_date is None:
            return

        normalized_assigned_at = TaskService._as_utc_naive(assigned_at)
        normalized_due_date = TaskService._as_utc_naive(due_date)

        if normalized_due_date < normalized_assigned_at:
            raise BusinessRuleViolationError(
                "A data limite não pode ser anterior à data de atribuição."
            )

    @staticmethod
    def _as_utc_naive(value: datetime) -> datetime:
        if value.tzinfo is None:
            return value
        return value.astimezone(UTC).replace(tzinfo=None)
