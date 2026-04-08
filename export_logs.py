import sqlite3
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

def export_today_logs():
    hoy = datetime.now().strftime('%Y-%m-%d')
    archivo_salida = f"reporte_IA_HOY_{hoy}.txt"
    
    print(f"📅 Buscando registros del día: {hoy}...")

    pd.set_option('display.max_colwidth', None)
    pd.set_option('display.max_rows', None)
    pd.set_option('display.width', 1000)

    conn = sqlite3.connect(os.getenv("DB_NAME"))
    
    with open(archivo_salida, 'w', encoding='utf-8') as f:
        f.write(f"REPORTE DE AUDITORÍA DEL BOT - FECHA: {hoy}\n")
        f.write("="*80 + "\n\n")
        
        f.write("📊 OPERACIONES EJECUTADAS (TRADES)\n")
        f.write("-" * 50 + "\n")
        df_trades = pd.read_sql_query(f"SELECT * FROM trades WHERE date(timestamp) = '{hoy}'", conn)
        
        if df_trades.empty:
            f.write("No se ejecutaron compras ni ventas hoy.\n")
        else:
            f.write(df_trades.to_string(index=False) + "\n")
            
        f.write("\n" + "="*80 + "\n\n")
        
        f.write("🧠 TELEMETRÍA DE LA IA (LOGS)\n")
        f.write("-" * 50 + "\n")
        f.write("Nota: Se muestran todas las decisiones de COMPRAR/VENDER y una muestra de las decisiones de ESPERAR.\n\n")
        
        query_acciones = f"SELECT decision, price, rsi, trend, reasoning, timestamp FROM llm_logs WHERE date(timestamp) = '{hoy}' AND decision != 'ESPERAR' ORDER BY timestamp ASC"
        df_acciones = pd.read_sql_query(query_acciones, conn)
        
        if not df_acciones.empty:
            f.write("🔥 ACCIONES TOMADAS (COMPRAS/VENTAS):\n")
            f.write(df_acciones.to_string(index=False) + "\n\n")
        
        query_esperas = f"SELECT decision, price, rsi, trend, reasoning, timestamp FROM llm_logs WHERE date(timestamp) = '{hoy}' AND decision = 'ESPERAR' AND id % 12 = 0 ORDER BY timestamp ASC"
        df_esperas = pd.read_sql_query(query_esperas, conn)
        
        f.write("⏳ MUESTRA DE DECISIONES DE ESPERA (1 por hora aprox):\n")
        if df_esperas.empty:
            f.write("No hay registros de espera para mostrar.\n")
        else:
            f.write(df_esperas.to_string(index=False) + "\n")

    conn.close()
    print(f"✅ ¡Éxito! El reporte completo se ha guardado en el archivo: {archivo_salida}")

if __name__ == "__main__":
    export_today_logs()