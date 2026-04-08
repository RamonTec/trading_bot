import sqlite3
import pandas as pd
from dotenv import load_dotenv
import os

load_dotenv()

def analyze_performance():
    conn = sqlite3.connect(os.getenv("DB_NAME"))
    
    df = pd.read_sql_query("SELECT * FROM trades", conn, parse_dates=['timestamp'])
    conn.close()

    if df.empty or len(df) < 2:
        print("⏳ Aún no hay suficientes operaciones registradas para un análisis.")
        return

    print("\n" + "="*50)
    print("📈 REPORTE DE RENDIMIENTO DEL BOT (SPOT)")
    print("="*50)
    
    print(f"⏱️  Periodo analizado: Desde {df['timestamp'].min().strftime('%Y-%m-%d %H:%M')} hasta {df['timestamp'].max().strftime('%Y-%m-%d %H:%M')}")
    print(f"🔄 Total de operaciones ejecutadas: {len(df)}")

    buys = df[df['side'] == 'COMPRAR']
    sells = df[df['side'] == 'VENDER']

    print("\n🛒 COMPRAS (Acumulación de BTC):")
    print(f"   Total operaciones de compra: {len(buys)}")
    if not buys.empty:
        avg_buy_price = buys['price'].mean()
        total_usdt_spent = buys['quantity'].sum()
        print(f"   Precio promedio de compra: ${avg_buy_price:,.2f}")
        print(f"   Capital invertido (USDT): ${total_usdt_spent:,.2f}")

    print("\n💰 VENTAS (Toma de Ganancias):")
    print(f"   Total operaciones de venta: {len(sells)}")
    if not sells.empty:
        avg_sell_price = sells['price'].mean()
        total_usdt_recovered = sells['quantity'].sum()
        print(f"   Precio promedio de venta: ${avg_sell_price:,.2f}")
        print(f"   Capital recuperado (USDT): ${total_usdt_recovered:,.2f}")

    if not buys.empty and not sells.empty:
        print("\n📊 RENTABILIDAD ESTIMADA:")
        spread_usd = avg_sell_price - avg_buy_price
        spread_pct = (spread_usd / avg_buy_price) * 100
        
        print(f"   Diferencia promedio (Venta vs Compra): {spread_pct:,.2f}%")
        
        if spread_pct > 0:
            print("   🟢 ESTADO: SALUDABLE. El bot está logrando vender más caro de lo que compra.")
        else:
            print("   🔴 ESTADO: EN PÉRDIDA. El bot está vendiendo por debajo de su precio de compra (o el mercado está en caída libre).")

if __name__ == "__main__":
    analyze_performance()