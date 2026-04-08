import requests
import json

class LlmService:
    def __init__(self):
        self.api_url = "http://localhost:11434/api/generate"
        self.model = "qwen2.5-coder:7b" 

    def get_decision(self, market_summary, usdt_balance, coin_balance, base_asset, last_buy_price=None):
        
        current_price = market_summary['precio_actual']
        tendencia = market_summary['tendencia_corta']
        rsi_estado = market_summary['rsi_estado']
        
        pnl_pct = 0.0
        tiene_monedas = "SI" if coin_balance > 0.001 else "NO"
        tiene_capital = "SI" if usdt_balance >= 10.0 else "NO"
        en_perdida = "NO"
        meta_ganancia_alcanzada = "NO"

        if last_buy_price and coin_balance > 0.001:
            pnl_pct = ((current_price - last_buy_price) / last_buy_price) * 100
            if pnl_pct < 0:
                en_perdida = "SI"
            elif pnl_pct >= 0.5:
                meta_ganancia_alcanzada = "SI"

        bloqueo_caida = "🚨 BLOQUEADO (PROHIBIDO COMPRAR)" if tendencia == "Bajista" else "✅ SEGURO PARA COMPRAR"
        bloqueo_perdida = "🚨 BLOQUEADO (PROHIBIDO VENDER)" if en_perdida == "SI" else "✅ SEGURO PARA VENDER"

        prompt = f"""
ACTÚAS COMO UN TRADUCTOR DE REGLAS. LEE LAS BANDERAS EXACTAS Y EMITE LA DECISIÓN.

=== BANDERAS EVALUADAS POR EL SISTEMA (NO DISCUTIR) ===
- ESTADO TENDENCIA: {bloqueo_caida}
- ESTADO PÉRDIDAS: {bloqueo_perdida}
- ESTADO RSI: {rsi_estado}
- CAPITAL (USDT): {tiene_capital}
- MONEDAS ({base_asset}): {tiene_monedas}
- GANANCIA ALCANZADA: {meta_ganancia_alcanzada}

=== MATRIZ DE DECISIÓN ESTRICTA ===
REGLA DE COMPRA: 
SI (ESTADO TENDENCIA incluye "SEGURO") Y (CAPITAL es "SI") Y (ESTADO RSI incluye "SOBREVENTA") -> DECISIÓN: COMPRAR.

REGLA DE VENTA: 
SI (ESTADO PÉRDIDAS incluye "SEGURO") Y (MONEDAS es "SI") Y (GANANCIA ALCANZADA es "SI") Y (ESTADO RSI incluye "SOBRECOMPRA") -> DECISIÓN: VENDER.

ZONA MUERTA (POR DEFECTO): 
Si no puedes aplicar la REGLA DE COMPRA ni la REGLA DE VENTA exactamente como están escritas, tu decisión obligatoria es ESPERAR.

=== RESPUESTA OBLIGATORIA (JSON) ===
{{
  "reasoning": "Cita textualmente qué Banderas te obligaron a tomar la decisión.",
  "confidence_score": 100,
  "decision": "COMPRAR" o "VENDER" o "ESPERAR"
}}
"""
        
        payload = {"model": self.model, "prompt": prompt, "stream": False, "format": "json"}

        try:
            response = requests.post(self.api_url, json=payload, timeout=120)
            result_text = response.json().get("response", "")
            return json.loads(result_text)
        except Exception as e:
            return {"decision": "ESPERAR", "confidence_score": 0, "reasoning": f"Error: {e}"}