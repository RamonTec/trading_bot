import sqlite3
import os
from contextlib import contextmanager
from dotenv import load_dotenv

load_dotenv()

class DatabaseManager:
    
    def __init__(self, db_name=os.getenv("DB_NAME")):
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), db_name)

    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def initialize_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT,
                    side TEXT,
                    quantity REAL,
                    price REAL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS llm_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    decision TEXT,
                    confidence_score INTEGER,
                    reasoning TEXT,
                    price REAL,
                    rsi REAL,
                    trend TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            print("✅ Base de datos inicializada correctamente.")

    def log_llm_reasoning(self, decision, confidence_score, reasoning, price, rsi, trend):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO llm_logs (decision, confidence_score, reasoning, price, rsi, trend)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (decision, confidence_score, reasoning, price, rsi, trend))
            conn.commit()

    def get_last_buy_price(self, symbol):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT price FROM trades 
                WHERE symbol = ? AND side = 'COMPRAR' 
                ORDER BY timestamp DESC LIMIT 1
            ''', (symbol,))
            row = cursor.fetchone()
            return row['price'] if row else None

if __name__ == "__main__":
    db = DatabaseManager()
    db.initialize_db()