BEGIN;
ALTER TABLE todo_practice.tasks ADD COLUMN deadline_at date;
UPDATE todo_practice.tasks SET deadline_at = (now() AT TIME ZONE 'UTC')::date +
    CASE WHEN is_urgent THEN 2 ELSE 5 END
WHERE NOT completed;
COMMIT;
