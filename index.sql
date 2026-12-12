use cs348_project;

CREATE INDEX index_tasks_due_date ON tasks (due_date) using BTREE;
CREATE INDEX idx_tasks_course ON tasks(course_id) using HASH;