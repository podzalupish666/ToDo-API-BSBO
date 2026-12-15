# ToDo API · Матрица Эйзенхауэра

Имеков Тамир Андреевич · FastAPI, PostgreSQL, SQLAlchemy 2, asyncpg, APScheduler.

## Запуск

В корне проекта в Git Bash на Windows выполните команды

```bash
python -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Заполните DATABASE_URL в .env по URI Transaction pooler из Supabase.
Используйте postgresql+asyncpg и URL-кодирование спецсимволов пароля.
Для TLS в репозитории лежит открытый корневой сертификат Supabase.
В новой учебной базе с исходной таблицей public.tasks выполните один раз
sql/04_setup.sql, затем sql/05_deadlines.sql в SQL Editor. Исходная таблица
остаётся без изменений. Для пустой базы создайте схему todo_practice,
таблицы создадутся при запуске. На настроенной базе повторять SQL не нужно.

```bash
python -m unittest -v
python -m uvicorn main:app
```

Откройте [Swagger UI](http://127.0.0.1:8000/docs). Для проверки БД используйте
GET /health и `python check_db.py`. Запускайте один процесс приложения,
чтобы не дублировать задание APScheduler.

## Маршруты под /api/v2

- GET /tasks, /tasks/{id}, /tasks/today, /tasks/search?q=проект
- GET /tasks/quadrant/Q1 и /tasks/status/pending
- POST /tasks, PUT и DELETE /tasks/{id}, PATCH /tasks/{id}/complete
- GET /stats, /stats/timing и /stats/deadlines

Пример POST /api/v2/tasks

```json
{"title":"Подготовить отчёт","is_important":true,"deadline_at":"2026-12-20"}
```

Срок — календарная дата UTC. Три дня и меньше означают срочную задачу.
Без даты задача несрочная, число дней равно null. PUT принимает только изменяемые
поля. Чтобы убрать срок, передайте deadline_at со значением null. Срок и статус
доступны при каждом чтении. Квадрант обновляется при записи и пересчитывается
для активных задач при запуске и ежедневно в 09:00 UTC. В /stats/timing попадают
только задачи с известным сроком и, для выполненных, известной датой завершения.
