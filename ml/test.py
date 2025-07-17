import mysql.connector

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    password='',
    database='ecommerce_analytics'
)
cursor = conn.cursor()
cursor.execute('SHOW TABLES')
print(cursor.fetchall())
conn.close()