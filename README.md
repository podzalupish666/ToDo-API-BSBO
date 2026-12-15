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

Сгенерируйте ключ командой `python -c "import secrets; print(secrets.token_hex(32))"`.
Сохраните результат локально в SECRET_KEY файла .env.
Заполните DATABASE_URL в .env по URI Transaction pooler из Supabase.
Используйте postgresql+asyncpg и URL-кодирование спецсимволов пароля.
Для TLS в репозитории лежит открытый корневой сертификат Supabase.
В новой учебной базе с исходной таблицей public.tasks выполните один раз
sql/04_setup.sql, затем sql/05_deadlines.sql и sql/06_users.sql в SQL Editor. Исходная таблица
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

## Регистрация и доступ

1. POST /api/v2/auth/register принимает nickname, email и password (6–128 символов).
2. В Swagger нажмите Authorize, в поле username укажите email. Прямой вход
   через POST /api/v2/auth/login использует форму username и password.
3. GET /api/v2/auth/me возвращает профиль. PATCH /api/v2/auth/change-password
   принимает old_password и new_password. После смены пароля войдите заново.
4. Пользователь видит свои записи. Администратор видит все задачи и может
   получить GET /api/v2/admin/users с числом задач каждого участника.

При миграции существующей базы зарегистрируйте пользователей, назначьте
владельцев старым задачам и укажите администратора в SQL Editor. Пример
для выбранных вручную идентификаторов (сверьте их перед выполнением)

```sql
UPDATE todo_practice.users SET role = 'admin' WHERE id = 1;
UPDATE todo_practice.tasks SET user_id = 1 WHERE user_id IS NULL;
ALTER TABLE todo_practice.tasks ALTER COLUMN user_id SET NOT NULL;
```

Роли проверяются по базе при каждом запросе. Пароли хешируются Argon2.
Время действия JWT составляет 24 часа. Секреты и реальные пароли не включайте в Git.
