# RipperDoc OS — Чат-бот техподдержки нейроимплантов

Веб-приложение на базе **FastAPI**, реализующее REST API для чат-бота технической диагностики с аутентификацией по JWT и хранением истории диалогов.

## Установка и запуск

1. **Клонируйте репозиторий и создайте виртуальное окружение:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # для Windows: venv\Scripts\activate
   ```
2. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Примените миграции базы данных:**
   ```bash
   alembic upgrade head
   ```
4. **Запустите сервер:**
   ```bash
   uvicorn app.main:app --reload
   ```
5. **Откройте интерактивную документацию Swagger UI:**
   Перейдите в браузере по адресу: `http://127.0.0`

## Запуск автотестов
```bash
pytest -v
```

## Примеры запросов (cURL)

* **Регистрация:**
  `curl -X POST http://127.0.0 -H "Content-Type: application/json" -d '{"username": "netrunner", "password": "secretpassword"}'`
* **Получение токена:**
  `curl -X POST http://127.0.0 -d "username=netrunner&password=secretpassword"`
* **Создание сессии:**
  `curl -X POST http://127.0.0 -H "Authorization: Bearer <ВАШ_ТОКЕН>"`
* **Отправка сообщения:**
  `curl -X POST http://127.0.0 -H "Authorization: Bearer <ВАШ_ТОКЕН>" -H "Content-Type: application/json" -d '{"session_id": 1, "text": "Помехи в оптике"}'`
