import sqlite3


# 连接数据库
def setup_database(path='instance/user.db'):
    conn = sqlite3.connect(path)
    cursor = conn.cursor()
    print("Connected to the database")
    
    # 启用外健约束
    cursor.execute("PRAGMA foreign_keys = ON")

    # 创建表
    # users表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        userRole TEXT DEFAULT 'user'
    );
    """)

    # historyRecords表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS historyRecords(
        id TEXT PRIMARY KEY,
        username TEXT,
        pid TEXT,
        timestamp INTEGER,
        FOREIGN KEY(username) REFERENCES users(username)
    );
    """)

    # favorites表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS favorites(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        pid TEXT,
        timestamp INTEGER,
        FOREIGN KEY(username) REFERENCES users(username),
        UNIQUE(username, pid)
    );
    """)

    # chat_history 表（知识问答会读写该表）
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        message_type TEXT NOT NULL,
        content TEXT NOT NULL,
        sources TEXT,
        timestamp INTEGER NOT NULL,
        FOREIGN KEY(username) REFERENCES users(username)
    );
    """)

    conn.commit()
    conn.close()

if __name__=='__main__':
    setup_database()
    print("Database setup complete.")