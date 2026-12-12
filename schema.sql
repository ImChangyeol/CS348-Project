use cs348_project;

drop table if exists tasks;
drop table if exists courses;
drop table if exists task_types;


create table courses(
    course_id int AUTO_INCREMENT PRIMARY KEY,
    course_name varchar(20) not null unique #longest would be SLHS 49800
);

create table task_types(
    type_id int AUTO_INCREMENT primary key,
    type_name varchar(20) not null unique #exam, assignment
);

create table tasks(
    task_id int auto_increment primary key,
    task_name varchar(100) not null,
    course_id int not null,
    type_id int not null,
    due_date DATE not null,
    FOREIGN KEY(course_id) REFERENCES courses(course_id),
    FOREIGN KEY(type_id) REFERENCES task_types(type_id)
);