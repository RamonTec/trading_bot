import json
from database.db_manager import DatabaseManager
from services.market_service import MarketService
from services.analyzer_service import AnalyzerService
from services.llm_service import LlmService
from services.broker_service import BrokerService
import time

BASE_ASSET = "ETH"
SYMBOL = f"{BASE_ASSET}USDT"
TRADE_AMOUNT_USDT = 10.0

def run_bot():
    print("🤖 Iniciando ciclo del Bot de Trading...")
    
    db = DatabaseManager()
    db.initialize_db()
    
    market = MarketService()
    analyzer = AnalyzerService()
    llm = LlmService()
    broker = BrokerService()

    klines = market.get_historical_klines(SYMBOL, limit=50)
    if not klines:
        print("❌ Error en Puerta 1: No se pudieron obtener los datos (Klines) del mercado.")
        return
        
    market_summary = analyzer.get_market_summary(klines)
    if not market_summary:
        print("❌ Error en Puerta 2: Falló el cálculo de indicadores (Analyzer).")
        return

    balances = broker.get_balances(base_asset=BASE_ASSET)
    usdt_balance = balances['USDT']
    coin_balance = balances[BASE_ASSET]
    print(f"💰 Saldo Testnet: ${usdt_balance} USDT | {coin_balance} {BASE_ASSET}")

    last_buy_price = db.get_last_buy_price(SYMBOL)

    decision_data = llm.get_decision(market_summary, usdt_balance, coin_balance, BASE_ASSET, last_buy_price)
    decision = decision_data['decision']
    
    confidence = decision_data.get('confidence_score', 0)
    reasoning = decision_data.get('reasoning', 'Sin razón')
    
    print(f"🧠 Decisión: {decision} | Confianza: {confidence}%")
    print(f"   Razón: {reasoning}")   

    order_executed = False
    executed_price = market_summary['precio_actual']
    
    if decision == "COMPRAR" and usdt_balance >= TRADE_AMOUNT_USDT:
        order = broker.execute_order(SYMBOL, "BUY", TRADE_AMOUNT_USDT)
        if order: order_executed = True
                
    elif decision == "VENDER" and coin_balance > 0:
        order = broker.execute_order(SYMBOL, "SELL", TRADE_AMOUNT_USDT)
        if order: order_executed = True

    with db.get_connection() as conn:
        if order_executed:
            conn.execute(
                "INSERT INTO trades (symbol, side, quantity, price) VALUES (?, ?, ?, ?)", 
                (SYMBOL, decision, TRADE_AMOUNT_USDT, executed_price)
            )
            conn.commit()
            
        db.log_llm_reasoning(
            decision=decision,
            confidence_score=confidence,
            reasoning=reasoning,
            price=market_summary['precio_actual'],
            rsi=market_summary['rsi_valor'],
            trend=market_summary['tendencia_corta']
        )
        
    print("✅ Ciclo finalizado. Registros guardados en la base de datos.")

if __name__ == "__main__":
    print("🚀 Iniciando el Bot de Trading en modo continuo...")
    print("⚠️  Presiona Ctrl + C en esta terminal para detener el bot de forma segura.\n")
    
    MINUTOS_ESPERA = 5
    
    while True:
        try:
            run_bot()
            
        except KeyboardInterrupt:
            print("\n🛑 Bot detenido manualmente por el usuario. ¡Hasta luego!")
            break
            
        except Exception as e:
            print(f"\n❌ Error crítico en el ciclo actual: {e}")
            print("🔄 El bot intentará recuperarse en el próximo ciclo.")
            
        print(f"\n⏳ Durmiendo... Próximo análisis en {MINUTOS_ESPERA} minutos.")
        print("-" * 50)
        time.sleep(MINUTOS_ESPERA * 60)