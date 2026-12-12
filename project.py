# AI Usage: 
# Claude explained some of the programming concepts and the error messages that I am not sure of.
# I verified the response by official documentations.
from flask import Flask, render_template, request, redirect, url_for
import database as db

app = Flask(__name__)

@app.route('/', methods=['GET'])
def home():
    cursor = db.database.cursor(dictionary=True )
    home_get_tasks_query = """ 
        select t.task_id, t.task_name, t.due_date, c.course_name, tt.type_name
        from tasks t
        join courses c on t.course_id = c.course_id
        join task_types tt on t.type_id = tt.type_id
        order by t.due_date, t.task_id"""
    cursor.execute(home_get_tasks_query)
    tasks = cursor.fetchall()

    home_get_courses_query = """
        select course_id, course_name
        from courses
        order by course_name"""
    cursor.execute(home_get_courses_query)
    courses = cursor.fetchall()

    home_get_task_types_query = """
        select type_id, type_name
        from task_types
        order by type_name"""
    cursor.execute(home_get_task_types_query)
    task_types = cursor.fetchall()

    cursor.close()

    return render_template('index.html', tasks = tasks, courses = courses, task_types = task_types)

@app.route('/filter', methods=['GET'])
def filter_tasks():
    # https://flask.palletsprojects.com/en/stable/quickstart/#the-request-object
    course_id = request.args.get('course_id')
    type_id = request.args.get('type_id')
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to')

    conditions = []
    parameters = []
    where_clause= ""

    # when conditions != [] = TRUE
    # when conditions == [] = FALSE
    if course_id:
        conditions.append("t.course_id = %s")
        parameters.append(course_id)

    if type_id:
        conditions.append("t.type_id = %s")
        parameters.append(type_id)

    if date_from:
        conditions.append("t.due_date >= %s")
        parameters.append(date_from)

    if date_to:
        conditions.append("t.due_date <= %s")
        parameters.append(date_to)

    # https://docs.python.org/3/builtins/stdtypes.html#str.join
    if conditions:
        where_clause = " WHERE " + " AND ".join(conditions)


    cursor = db.database.cursor(dictionary = True)
    db.database.commit()
    cursor.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
    cursor.execute("START TRANSACTION")

    filter_get_courses_query = """
        SELECT course_id, course_name
        FROM courses
        ORDER BY course_name
        """
    cursor.execute(filter_get_courses_query)
    courses=cursor.fetchall()

    filter_get_task_types_query = """
        SELECT type_id, type_name
        FROM task_types
        ORDER BY type_name
        """
    cursor.execute(filter_get_task_types_query)
    task_types=cursor.fetchall()

    filter_get_filtered_tasks_query = """
        SELECT t.task_id, t.task_name, t.due_date, c.course_name, tt.type_name
        FROM tasks t
        JOIN courses c on t.course_id = c.course_id
        JOIN task_types tt on t.type_id = tt.type_id
        """ + where_clause + """
        ORDER BY t.due_date, t.task_id"""
    cursor.execute(filter_get_filtered_tasks_query, parameters)
    filtered_tasks = cursor.fetchall()

    filter_get_total_tasks_count_query = """
        SELECT COUNT(*) as total_tasks
        FROM tasks t
        JOIN courses c on t.course_id = c.course_id
        JOIN task_types tt on t.type_id = tt.type_id""" + where_clause
    cursor.execute(filter_get_total_tasks_count_query, parameters)
    total_tasks = cursor.fetchone()['total_tasks']

    filter_get_nearest_task_query = """
        SELECT c.course_name, tt.type_name, t.due_date, t.task_name
        FROM tasks t
        JOIN courses c on t.course_id = c.course_id
        JOIN task_types tt on t.type_id = tt.type_id
        """ + where_clause + """
        ORDER BY t.due_date
        LIMIT 1
        """
    cursor.execute(filter_get_nearest_task_query,parameters)
    closest_task = cursor.fetchone()

    db.database.commit()
    cursor.close()

    return render_template(
        'index.html',
        tasks=filtered_tasks,
        courses = courses,
        task_types=task_types,
        total_tasks = total_tasks,
        closest_task = closest_task
    )


#insert
@app.route('/insert', methods=['POST'])
def add_task():
    # https://flask.palletsprojects.com/en/stable/quickstart/#the-request-object
    course_id = request.form['course_id']
    type_id = request.form['type_id']
    task_name = request.form['task_name']
    due_date = request.form['due_date']

    if course_id and type_id and task_name and due_date:
        cursor = db.database.cursor()
        add_task_insert_task_query = """
        INSERT INTO tasks (task_name, course_id, type_id, due_date) 
        VALUES (%s, %s, %s, %s)"""
        parameters = [task_name, course_id, type_id, due_date]
        cursor.execute(add_task_insert_task_query, parameters)
        db.database.commit()
        cursor.close()
    return redirect(url_for('home'))

@app.route('/delete/<int:task_id>', methods=['POST'])
def delete(task_id):
    cursor = db.database.cursor()
    delete_task_query = """
    DELETE FROM tasks WHERE task_id = %s"""
    parameters = [task_id]
    cursor.execute(delete_task_query, parameters)
    db.database.commit()
    cursor.close()
    return redirect(url_for('home'))

@app.route('/edit/<int:task_id>', methods=['POST'])
def edit(task_id):
    # https://flask.palletsprojects.com/en/stable/quickstart/#the-request-object
    course_id = request.form['course_id']
    type_id = request.form['type_id']
    task_name = request.form['task_name']
    due_date = request.form['due_date']

    if course_id and type_id and task_name and due_date:
        cursor = db.database.cursor()
        edit_update_task_query = """
        UPDATE tasks 
        SET task_name = %s, course_id = %s, 
        type_id = %s, due_date = %s where task_id = %s"""
        parameters = [task_name, course_id, type_id, due_date, task_id]
        cursor.execute(edit_update_task_query, parameters)
        db.database.commit()
        cursor.close()
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)
