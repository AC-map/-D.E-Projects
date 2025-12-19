import psycopg2
try:
  conn = psycopg2.connect(
        dbname = "testdb",
        user = "postgres",
        password = "olu8359",
        host = "localhost",
        port = "5432"
    )
  
except psycopg2.OperationalError as e:
   print("Could not connect to the database.")
   conn = psycopg2.connect(
      dbname = "postgres",  #We use the try and  except block when the datatbase does not exists
      user = "postgres",
      password = "olu8359",
      host = "localhost",
      port = "5432"
   )
   conn.autocommit = True #autocommit allows you to connect to postgres, see the database and leaves
   cur = conn.cursor() #We use cursor to do the operations we want to do in the data base

   cur.execute("CREATE DATABASE testdb;")
   conn.commit() #This commit 
   cur.close()
   conn.close()

   conn = psycopg2.connect(
      dbname = "testdb",
      user = "postgres",
      password = "olu8359",
      host = "localhost",
      port = "5432"
)
finally:
   print("Connected to the database successfully.")

cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS users(
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            age INT NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
""")
conn.commit()

    