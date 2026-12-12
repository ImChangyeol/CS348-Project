import mysql.connector
import db_config

database = mysql.connector.connect(
    host = 'localhost',
    user = 'root',
    password = db_config.MyPassword,
    database = 'cs348_project'
)
