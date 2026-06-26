from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.modules.tasks.model import Task


class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: dict[str, Any]) -> Task:
        task = Task(**data)
        self.db.add(task)
        self._commit()
        self.db.refresh(task)
        return task

    def list_all(self, skip: int, limit: int) -> list[Task]:
        statement = (
            select(Task)
            .order_by(Task.created_at.desc(), Task.id.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(statement).all())

    def get_by_id(self, task_id: int) -> Task | None:
        return self.db.get(Task, task_id)

    def update(self, task: Task, data: dict[str, Any]) -> Task:
        for field, value in data.items():
            setattr(task, field, value)

        self._commit()
        self.db.refresh(task)
        return task

    def delete(self, task: Task) -> None:
        self.db.delete(task)
        self._commit()

    def _commit(self) -> None:
        try:
            self.db.commit()
        except SQLAlchemyError:
            self.db.rollback()
            raise
