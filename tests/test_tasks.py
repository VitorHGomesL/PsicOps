from collections.abc import Generator
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.database.connection import get_db
from app.main import create_app


@pytest.fixture
def client(tmp_path) -> Generator[TestClient, None, None]:
    database_path = tmp_path / "test.db"
    test_engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    testing_session = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    Base.metadata.create_all(bind=test_engine)

    application = create_app(init_database=False)

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    application.dependency_overrides[get_db] = override_get_db

    backend_options = (
        {"use_uvloop": True}
        if sys.platform != "win32"
        else {}
    )
    with TestClient(application, backend_options=backend_options) as test_client:
        yield test_client

    application.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_complete_task_crud(client: TestClient) -> None:
    create_response = client.post(
        "/tasks/",
        json={
            "title": "Registrar emoções",
            "description": "Anotar como me senti durante o dia.",
            "assigned_at": "2026-06-18T09:00:00-03:00",
            "due_date": "2026-06-18T21:00:00-03:00",
        },
    )

    assert create_response.status_code == 201
    created_task = create_response.json()
    task_id = created_task["id"]
    assert created_task["title"] == "Registrar emoções"
    assert created_task["status"] == "pending"

    list_response = client.get("/tasks/")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    get_response = client.get(f"/tasks/{task_id}")
    assert get_response.status_code == 200
    assert get_response.json()["id"] == task_id

    update_response = client.patch(
        f"/tasks/{task_id}",
        json={
            "title": "Registrar emoções do dia",
            "status": "completed",
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Registrar emoções do dia"
    assert update_response.json()["status"] == "completed"

    delete_response = client.delete(f"/tasks/{task_id}")
    assert delete_response.status_code == 204
    assert delete_response.content == b""

    missing_response = client.get(f"/tasks/{task_id}")
    assert missing_response.status_code == 404


def test_rejects_due_date_before_assigned_at(client: TestClient) -> None:
    response = client.post(
        "/tasks/",
        json={
            "title": "Tarefa com datas inválidas",
            "assigned_at": "2026-06-19T10:00:00",
            "due_date": "2026-06-18T10:00:00",
        },
    )

    assert response.status_code == 422
    assert "data limite" in response.json()["detail"].lower()


def test_rejects_empty_update(client: TestClient) -> None:
    create_response = client.post(
        "/tasks/",
        json={"title": "Tarefa de teste"},
    )
    task_id = create_response.json()["id"]

    response = client.patch(f"/tasks/{task_id}", json={})

    assert response.status_code == 422


def test_health_and_documentation_are_available(client: TestClient) -> None:
    health_response = client.get("/")
    docs_response = client.get("/docs")

    assert health_response.status_code == 200
    assert health_response.json()["docs"] == "/docs"
    assert docs_response.status_code == 200


def test_preserves_date_order_when_offsets_are_different(
    client: TestClient,
) -> None:
    create_response = client.post(
        "/tasks/",
        json={
            "title": "Tarefa com fusos diferentes",
            "assigned_at": "2026-06-18T10:00:00+03:00",
            "due_date": "2026-06-18T09:00:00+00:00",
        },
    )
    task = create_response.json()

    update_response = client.patch(
        f"/tasks/{task['id']}",
        json={"title": "Título atualizado"},
    )

    assert create_response.status_code == 201
    assert task["assigned_at"].startswith("2026-06-18T07:00:00")
    assert task["due_date"].startswith("2026-06-18T09:00:00")
    assert update_response.status_code == 200


def test_returns_not_found_when_updating_or_deleting_missing_task(
    client: TestClient,
) -> None:
    update_response = client.patch(
        "/tasks/999",
        json={"status": "completed"},
    )
    delete_response = client.delete("/tasks/999")

    assert update_response.status_code == 404
    assert delete_response.status_code == 404


def test_rejects_null_required_fields_on_update(client: TestClient) -> None:
    create_response = client.post(
        "/tasks/",
        json={"title": "Tarefa de teste"},
    )
    task_id = create_response.json()["id"]

    title_response = client.patch(
        f"/tasks/{task_id}",
        json={"title": None},
    )
    status_response = client.patch(
        f"/tasks/{task_id}",
        json={"status": None},
    )

    assert title_response.status_code == 422
    assert status_response.status_code == 422


def test_rejects_unknown_fields_without_echoing_input(
    client: TestClient,
) -> None:
    sensitive_value = "conteudo-que-nao-deve-voltar"

    response = client.post(
        "/tasks/",
        json={
            "title": "Tarefa de teste",
            "due_data": sensitive_value,
        },
    )

    assert response.status_code == 422
    assert sensitive_value not in response.text
