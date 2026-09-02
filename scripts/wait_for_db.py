import time
import psycopg2
import sys
import os

def wait_for_db():
    retries = 30
    delay = 1
    
    db_name = os.environ.get('DB_NAME', 'pramaan_db')
    db_user = os.environ.get('DB_USER', 'pramaan_user')
    db_pass = os.environ.get('DB_PASSWORD', 'pramaan_pass')
    db_host = os.environ.get('DB_HOST', 'postgres')
    db_port = os.environ.get('DB_PORT', '5432')

    for _ in range(retries):
        try:
            conn = psycopg2.connect(
                dbname=db_name,
                user=db_user,
                password=db_pass,
                host=db_host,
                port=db_port
            )
            conn.close()
            print("Database is ready!")
            return 0
        except psycopg2.OperationalError:
            print("Waiting for database...")
            time.sleep(delay)
    print("Database connection failed.")
    return 1

if __name__ == "__main__":
    sys.exit(wait_for_db())
