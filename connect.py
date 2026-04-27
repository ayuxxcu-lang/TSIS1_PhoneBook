import psycopg2
from config import params

def connect():
    """ PostgreSQL базасына қосылу """
    conn = None
    try:
        conn = psycopg2.connect(**params)
        print("Базаға сәтті қосылды!")
        return conn
    except (Exception, psycopg2.DatabaseError) as error:
        print(f"Қате: {error}")
        return None

if __name__ == "__main__":
    connect()