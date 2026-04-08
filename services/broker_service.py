import os
import math
from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv


load_dotenv()

class BrokerService:
    def __init__(self):
        api_key = os.getenv('BINANCE_TESTNET_API_KEY')
        api_secret = os.getenv('BINANCE_TESTNET_API_SECRET')
        self.client = Client(api_key, api_secret, testnet=True)

    def get_balances(self, base_asset="BTC"):
        try:
            usdt_info = self.client.get_asset_balance(asset='USDT')
            coin_info = self.client.get_asset_balance(asset=base_asset)
            
            usdt_free = float(usdt_info['free']) if usdt_info else 0.0
            coin_free = float(coin_info['free']) if coin_info else 0.0
            
            if coin_free > 0:
                symbol = f"{base_asset}USDT"
                ticker = self.client.get_symbol_ticker(symbol=symbol)
                current_price = float(ticker['price'])
                
                usd_value = coin_free * current_price
                
                if usd_value < 2.0:
                    coin_free = 0.0

            return {
                'USDT': usdt_free,
                base_asset: coin_free
            }
        except Exception as e:
            print(f"❌ Error obteniendo saldos dinámicos: {e}")
            return {'USDT': 0.0, base_asset: 0.0}

    def execute_order(self, symbol, side, amount_usdt):
        """Ejecuta una orden de compra o venta con protección de LOT_SIZE."""
        try:
            # 1. Obtener precio actual
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            price = float(ticker['price'])
            
            # 2. Calcular la cantidad matemática cruda
            raw_quantity = amount_usdt / price
            
            # === 3. EL FIX DEL LOT_SIZE (Truncar decimales) ===
            # Para ETH y BTC, 4 decimales es el estándar seguro.
            precision = 4
            factor = 10 ** precision
            
            # math.floor corta los decimales extra sin redondear hacia arriba
            quantity = math.floor(raw_quantity * factor) / factor 
            
            print(f"🚀 Ejecutando orden {side} en {symbol} | Cantidad limpia: {quantity} (Aprox ${amount_usdt})")

            # 4. Enviar la orden a Binance
            if side == 'BUY':
                order = self.client.create_order(
                    symbol=symbol,
                    side=self.client.SIDE_BUY,
                    type=self.client.ORDER_TYPE_MARKET,
                    quantity=quantity
                )
            elif side == 'SELL':
                order = self.client.create_order(
                    symbol=symbol,
                    side=self.client.SIDE_SELL,
                    type=self.client.ORDER_TYPE_MARKET,
                    quantity=quantity
                )
            
            print("✅ Orden ejecutada con éxito en Binance.")
            return order

        except Exception as e:
            print(f"❌ Error al ejecutar orden en Binance: {e}")
            return None