-- Выполняется один раз. При повторном запуске CREATE SCHEMA прервёт транзакцию.
BEGIN;
CREATE SCHEMA todo_practice;
CREATE TABLE todo_practice.tasks (
    id serial PRIMARY KEY, title varchar(256) NOT NULL, description text,
    is_important boolean NOT NULL DEFAULT false,
    is_urgent boolean NOT NULL DEFAULT false,
    quadrant varchar(2) NOT NULL CHECK (quadrant IN ('Q1','Q2','Q3','Q4')),
    completed boolean NOT NULL DEFAULT false,
    created_at timestamp NOT NULL DEFAULT timezone('UTC', now()),
    completed_at timestamp
);
INSERT INTO todo_practice.tasks
    (title, description, is_important, is_urgent, quadrant, completed, created_at, completed_at)
SELECT title, description, is_important, is_urgent, quadrant, completed, created_at, completed_at
FROM public.tasks ORDER BY id;
INSERT INTO todo_practice.tasks (title, is_important, is_urgent, quadrant)
VALUES ('Сдать отчёт по базам данных', true, true, 'Q1'),
       ('Изучить асинхронные запросы', true, false, 'Q2'),
       ('Забрать книги в библиотеке', false, true, 'Q3'),
       ('Разобрать фотографии', false, false, 'Q4');
COMMIT;
