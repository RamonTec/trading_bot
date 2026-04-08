import pandas as pd
import pandas_ta as ta

class AnalyzerService:
    def _create_dataframe(self, raw_klines):
        df = pd.DataFrame(raw_klines, columns=[
            'timestamp', 'open', 'high', 'low', 'close', 'volume',
            'close_time', 'quote_asset_volume', 'number_of_trades',
            'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
        ])
        df['close'] = df['close'].astype(float)
        return df

    def get_market_summary(self, raw_klines):
        try:
            if not raw_klines or len(raw_klines) < 21:
                print(f"⚠️ Error: No hay suficientes velas para el cálculo matemático. Se recibieron: {len(raw_klines) if raw_klines else 0}")
                return None

            df = self._create_dataframe(raw_klines)
            
            df.ta.rsi(length=14, append=True)
            df.ta.sma(length=20, append=True)

            latest = df.iloc[-1]
            current_price = latest['close']

            rsi_col = next((col for col in df.columns if 'RSI' in col), None)
            sma_col = next((col for col in df.columns if 'SMA' in col), None)

            if not rsi_col or not sma_col:
                print("⚠️ Error: pandas-ta no generó las columnas RSI o SMA correctamente.")
                return None

            current_rsi = latest[rsi_col]
            current_sma = latest[sma_col]

            trend = "Alcista" if current_price > current_sma else "Bajista"
            rsi_value = round(current_rsi, 2) if not pd.isna(current_rsi) else 50.0

            if rsi_value >= 58:
                rsi_status = "SOBRECOMPRA (Permitido VENDER. Prohibido COMPRAR)."
            elif rsi_value <= 42:
                rsi_status = "SOBREVENTA (Permitido COMPRAR. Prohibido VENDER)."
            else:
                rsi_status = "NEUTRAL (Prohibido operar por RSI. Obligatorio ESPERAR)."

            return {
                "precio_actual": current_price,
                "rsi_valor": rsi_value,
                "rsi_estado": rsi_status,
                "tendencia_corta": trend
            }
            
        except Exception as e:
            print(f"🧨 Error interno en AnalyzerService: {e}")
            return None