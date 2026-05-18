# 📈 AI-Driven Algorithmic Trading Engine (ETH/USDT)

An automated, AI-integrated financial execution engine built in Python. This system ingests real-time market data from the Binance API, processes technical indicators, and utilizes a locally hosted Large Language Model (LLM) to make autonomous trading decisions. 

## 🏗️ System Architecture & SOLID Principles
The system is explicitly designed using SOLID principles to ensure high cohesion and low coupling. Responsibilities are strictly segregated into independent services, orchestrated by a central configuration module.

### Core Modules

*   **Orchestrator (`main.py`):** Acts as the system's entry point. It manages dependency injection for the services and utilizes constant scoping for configuration variables to guarantee immutability across the execution lifecycle.
*   **Market Data Layer (`market_service.py`):** Responsible solely for data ingestion. It interfaces with the Binance API to fetch specific market klines (candlesticks) based on the target symbol and temporal limits.
*   **Technical Analysis Engine (`analyzer_service.py`):** Processes the raw kline data applying strict business rules. It calculates technical indicators (RSI and SMA) to evaluate market momentum (overbought/oversold/neutral). It outputs a standardized JSON state object:
    ```json
    {
      "current_price": 3100.50,
      "rsi_value": 72.4,
      "rsi_state": "OVERBOUGHT",
      "short_trend": "BULLISH"
    }
    
AI Decision Matrix (llm_service.py): The core logic engine. It passes the structured market status and technical indicators into a locally hosted Ollama LLM. Using highly constrained prompt engineering, the LLM evaluates the state and outputs strict execution commands (BUY, SELL, or HOLD).

Execution Layer (broker_service.py): Handles secure environment management (secrets) to interface with either the Binance Testnet or Production API. It queries wallet balances, retrieves asset pricing, and executes the final market/limit orders dictated by the LLM.

Persistence Layer (db_manager.py): Manages database connections and schema creation. It maintains two critical tables: trades (to track execution history and calculate metrics like the last buy price) and llm_logs (to maintain an immutable audit trail of the AI's decision-making telemetry).

### Core scripts
This trading bot was designed to save logs after each operation, to analyze bot behavvior and find bugs across records, this allow to improve logic across diferent modules. exports_logs.py

🚀 Technical Implementation
Language: Python 3.x

AI Integration: Local Ollama LLM

Exchange Integration: Binance API (Testnet/Production)

Architecture: Modular Service-Oriented Design

📊 Observability & Auditing
A critical feature of this system is the llm_logs table. Because AI models can behave unpredictably, the system records the exact market state, the prompt provided to the LLM, and the LLM's raw output prior to execution. This ensures complete observability and allows for continuous refinement of the prompt architecture.

⚠️ Disclaimer
This repository contains the system architecture and execution logic for educational and portfolio purposes. It is not financial advice.
Implemented db sqlit to create db, connections and queries for bot functionality.
