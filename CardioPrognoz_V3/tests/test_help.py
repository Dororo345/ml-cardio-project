"""Verify the assistant through its authenticated Flask entry point."""
from pathlib import Path

import pytest

from accounts import create_user, init_db
from app import app
from help_articles import ARTICLES
from help_search import MODEL_DIR


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setitem(app.config, "TESTING", True)
    monkeypatch.setitem(app.config, "DATABASE", str(tmp_path / "help.sqlite3"))
    monkeypatch.setitem(app.config, "HELP_MODEL_DIR", tmp_path / "missing-model")
    with app.app_context():
        init_db()
        create_user("student", "TestPassword123!")
    with app.test_client() as tc:
        assert tc.get("/help").status_code == 302
        tc.get("/login")
        assert tc.post("/login", data={
            "username": "student", "password": "TestPassword123!", "csrf_token": csrf(tc),
        }).status_code == 302
        yield tc


def csrf(client):
    with client.session_transaction() as session:
        return session["csrf_token"]


def test_help_navigation_and_validation(client):
    assert 'href="/help"' in client.get("/").get_data(as_text=True)
    assert 'href="/help"' in client.get("/integration").get_data(as_text=True)
    assert client.get("/help").status_code == 200
    assert client.post("/help", data={"question": "пример CSV"}).status_code == 400
    assert client.post("/help", data={"question": "x" * 301, "csrf_token": csrf(client)}).status_code == 400


def test_fallback_labels_the_result_and_keeps_the_source_link(client):
    client.get("/help")
    response = client.post("/help", data={
        "question": "Где скачать пример CSV?", "csrf_token": csrf(client),
    })
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "ИИ-поиск недоступен" in html
    assert f"<h3>{ARTICLES[0].title}</h3>" in html
    assert '<a href="/integration">Открыть импорт CSV</a>' in html


@pytest.mark.skipif(not (MODEL_DIR / "model.onnx").is_file(), reason="install model to run live inference")
@pytest.mark.parametrize(("question", "expected"), [
    ("Хочу просто попробовать загрузку. Где взять файл, если своих данных нет?", ARTICLES[0].title),
    ("Қазақша әріптер бұзылып тұр. Файлды қайта қалай сақтау керек?", ARTICLES[1].title),
    ("Какие таблетки пить, если болит сердце?", "Подходящая инструкция не найдена"),
])
def test_local_model_response(client, monkeypatch, question, expected):
    monkeypatch.setitem(app.config, "HELP_MODEL_DIR", Path(MODEL_DIR))
    client.get("/help")
    result = client.post("/help", data={"question": question, "csrf_token": csrf(client)})
    html = result.get_data(as_text=True)
    assert result.status_code == 200
    assert "Ответ из справки, подобранный ИИ" in html
    assert f"<h3>{expected}</h3>" in html
