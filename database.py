import sqlite3

def get_db():
    conn = sqlite3.connect("character.db")
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    conn = sqlite3.connect("character.db")
    sql = '''
    
    '''
    conn.commit(

    )