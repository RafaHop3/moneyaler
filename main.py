import asyncio
import sqlite3
from datetime import datetime
import os

# Import FastAPI only when available to allow running init_db() without all deps
try:
    from fastapi import FastAPI
    fastapi_available = True
except Exception:
    FastAPI = None
    fastapi_available = False

app = None

# --- Configurações ---
DB_NAME = os.environ.get("DB_NAME", "market_data.db")
TICKER_ALVO = os.environ.get("TICKER_ALVO", "BTC-USD")  # Começamos com Bitcoin (funciona 24/7)
INTERVALO_LOOP = int(os.environ.get("INTERVALO_LOOP", 60))      # Segundos entre coletas

# Variável de controle global do Loop
loop_ativo = True

# --- Banco de Dados (SQLite) ---
def init_db():
    """Inicializa o banco de dados se não existir."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historico_precos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME,
            ticker TEXT,
            preco REAL,
            volume REAL
        )
    ''')
    conn.commit()
    conn.close()

def salvar_dados(ticker, preco, volume):
    """Insere dados no SQLite."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO historico_precos (timestamp, ticker, preco, volume) VALUES (?, ?, ?, ?)",
        (datetime.now(), ticker, preco, volume)
    )
    conn.commit()
    conn.close()

# --- O "Cérebro" (Loop de Coleta) ---
async def data_collection_loop():
    """Loop infinito que coleta dados e (futuramente) toma decisões."""
    print(f"🚀 Loop de Trading iniciado para {TICKER_ALVO}...")

    while True:
        if loop_ativo:
            try:
                # Importa yfinance localmente para evitar falha de importação ao executar apenas init_db
                import yfinance as yf

                # 1. Coleta (yfinance)
                ticker = yf.Ticker(TICKER_ALVO)
                # Baixamos apenas o último dia para ser rápido
                dados = ticker.history(period="1d", interval="1m")

                if not dados.empty:
                    ultimo_dado = dados.iloc[-1]
                    preco_atual = float(ultimo_dado['Close'])
                    volume_atual = float(ultimo_dado['Volume'])

                    # 2. Persistência
                    salvar_dados(TICKER_ALVO, preco_atual, volume_atual)
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] {TICKER_ALVO}: ${preco_atual:.2f}")
                else:
                    print("⚠️ Sem dados recebidos do Yahoo Finance.")

            except Exception as e:
                print(f"❌ Erro no loop: {e}")

        # Espera X segundos antes da próxima iteração
        await asyncio.sleep(INTERVALO_LOOP)

# --- Eventos da Aplicação e Endpoints (criados apenas se FastAPI estiver disponível) ---
if fastapi_available:
    from fastapi import FastAPI
    app = FastAPI(title="AI Trader Agent", version="0.1.0")

    @app.on_event("startup")
    async def startup_event():
        init_db()
        # Inicia o loop em background sem travar a API
        asyncio.create_task(data_collection_loop())

    @app.get("/")
    def home():
        return {"status": "Online", "mode": "Data Collection", "target": TICKER_ALVO}

    @app.get("/dados")
    def ler_ultimos_dados(limit: int = 10):
        """Consulta os últimos registros do banco para a IA analisar."""
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row # Para retornar como dicionário
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM historico_precos ORDER BY id DESC LIMIT ?", (limit,)
        )
        rows = cursor.fetchall()
        conn.close()
        return {"historico": [dict(row) for row in rows]}

    @app.get("/controle/parar")
    def parar_loop():
        global loop_ativo
        loop_ativo = False
        return {"mensagem": "Loop de coleta pausado."}

    @app.get("/controle/iniciar")
    def iniciar_loop():
        global loop_ativo
        loop_ativo = True
        return {"mensagem": "Loop de coleta retomado."}

    if __name__ == "__main__":
        import uvicorn
        uvicorn.run(app, host="0.0.0.0", port=8000)
else:
    # FastAPI não está disponível — ainda podemos usar init_db() manualmente
    # e rodar o loop com um runner separado quando as dependências estiverem instaladas.
    pass

