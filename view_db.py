import sqlite3
import pandas as pd

def view_database():
    conn = sqlite3.connect('trading_bot_v4.db')
    
    print("\n" + "="*50)
    print("📊 HISTORIAL DE ÓRDENES (TRADES)")
    print("="*50)
    df_trades = pd.read_sql_query("SELECT * FROM trades ORDER BY timestamp DESC LIMIT 5", conn)
    if df_trades.empty:
        print("No hay órdenes registradas todavía.")
    else:
        print(df_trades.to_string(index=False))

    print("\n" + "="*50)
    print("🧠 REGISTROS DE LA IA (LLM LOGS)")
    print("="*50)
    df_logs = pd.read_sql_query(
        "SELECT id, decision, price, rsi, trend, reasoning, timestamp FROM llm_logs ORDER BY timestamp DESC LIMIT 5", 
        conn
    )
    if df_logs.empty:
        print("No hay registros de IA todavía.")
    else:
        print(df_logs.to_string(index=False))
        
    conn.close()

if __name__ == "__main__":
    view_database()