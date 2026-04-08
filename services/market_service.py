from binance.client import Client

class MarketService:
    def __init__(self):
        self.public_client = Client("", "") 

    def get_historical_klines(self, symbol="ETHUSDT", interval=Client.KLINE_INTERVAL_15MINUTE, limit=50):
        try:
            klines = self.public_client.get_klines(
                symbol=symbol, 
                interval=interval, 
                limit=limit
            )
            
            if not klines or len(klines) < 21:
                print(f"⚠️ El mercado real devolvió pocas velas ({len(klines) if klines else 0}).")
                return None
            
            return klines
            
        except Exception as e:
            print(f"❌ Error de conexión al obtener velas del mercado real: {e}")
            return None