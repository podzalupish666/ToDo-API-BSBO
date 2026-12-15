BEGIN;
CREATE TABLE todo_practice.users (
    id serial PRIMARY KEY,
    nickname varchar(50) UNIQUE NOT NULL,
    email varchar(100) UNIQUE NOT NULL,
    hashed_password varchar(255) NOT NULL,
    role varchar(10) NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    token_version integer NOT NULL DEFAULT 0
);
ALTER TABLE todo_practice.tasks ADD COLUMN user_id integer
    REFERENCES todo_practice.users(id) ON DELETE CASCADE;
CREATE INDEX ix_tasks_user_id ON todo_practice.tasks(user_id);
COMMIT;
-- После назначения владельцев старым задачам выполните
-- ALTER TABLE todo_practice.tasks ALTER COLUMN user_id SET NOT NULL;
