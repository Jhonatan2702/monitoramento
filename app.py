# monitor_bot.py (roda na nuvem)
from fastapi import FastAPI, Request
from datetime import datetime, timedelta
import telegram
import asyncio

app = FastAPI()
BOT_TOKEN = '7649414318:AAFfC_fxvyqUlvHy0fNjWpAaYElo2AUXO34'
CHAT_ID = '1320368679'
DISPOSITIVOS = {}  # {"nome_pc": datetime_ultimo_ping}
TEMPO_LIMITE = timedelta(minutes=2)

bot = telegram.Bot(token=BOT_TOKEN)

@app.post("/ping/{nome_pc}")
async def ping(nome_pc: str):
    DISPOSITIVOS[nome_pc] = datetime.utcnow()
    return {"status": "ok", "msg": f"Ping recebido de {nome_pc}"}

@app.get("/status")
def status():
    agora = datetime.utcnow()
    return {
        nome: str(agora - ultimo_ping)
        for nome, ultimo_ping in DISPOSITIVOS.items()
    }

async def monitorar_dispositivos():
    while True:
        agora = datetime.utcnow()
        for nome, ultimo_ping in DISPOSITIVOS.items():
            if agora - ultimo_ping > TEMPO_LIMITE:
                await bot.send_message(chat_id=CHAT_ID, text=f"⚠️ {nome} está offline!")
        await asyncio.sleep(60)

@app.on_event("startup")
async def startup():
    asyncio.create_task(monitorar_dispositivos())
