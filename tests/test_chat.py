import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_full_chat_flow(client: AsyncClient):
    # 1. Регистрация и логин
    reg_res = await client.post("/auth/register", json={"username": "cyber_v", "password": "password123"})
    assert reg_res.status_code == 201

    login_res = await client.post("/auth/login", data={"username": "cyber_v", "password": "password123"})
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Тест создания сессии
    session_res = await client.post("/chat/session", headers=headers)
    assert session_res.status_code == 201
    session_id = session_res.json()["id"]

    # 3. Тест отправки сообщения и ответа бота
    msg_res = await client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "У меня перегрев импланта"},
        headers=headers
    )
    assert msg_res.status_code == 200
    data = msg_res.json()
    assert data["user_message"]["text"] == "У меня перегрев импланта"
    assert "ТЕРМОРЕГУЛЯЦИИ" in data["bot_message"]["text"]

    # 4. Тест получения истории
    hist_res = await client.get(f"/chat/history/{session_id}", headers=headers)
    assert hist_res.status_code == 200
    messages = hist_res.json()["messages"]
    assert len(messages) == 2
    assert messages[0]["sender"] == "user"
    assert messages[1]["sender"] == "bot"

@pytest.mark.asyncio
async def test_access_denied_to_foreign_session(client: AsyncClient):
    # Создаем первого пользователя и его сессию
    await client.post("/auth/register", json={"username": "user1", "password": "password123"})
    t1 = (await client.post("/auth/login", data={"username": "user1", "password": "password123"})).json()["access_token"]
    s1 = (await client.post("/chat/session", headers={"Authorization": f"Bearer {t1}"})).json()["id"]

    # Создаем второго пользователя и пытаемся прочитать чужую сессию
    await client.post("/auth/register", json={"username": "user2", "password": "password123"})
    t2 = (await client.post("/auth/login", data={"username": "user2", "password": "password123"})).json()["access_token"]

    res = await client.get(f"/chat/history/{s1}", headers={"Authorization": f"Bearer {t2}"})
    assert res.status_code == 403
