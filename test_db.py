import pymysql
print("Script started")
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='',
    database='mysql',
    port=3306
)
print("Connected!")
conn.close()