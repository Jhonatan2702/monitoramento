import time
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Variáveis globais para controlar o estado
last_ping_times = {}  # Dicionário para armazenar o último tempo de ping para cada supervisor
is_down = {}  # Dicionário para armazenar o estado de cada supervisor (ativo ou inativo)
notificacao_enviada = {}  # Dicionário para garantir que a notificação "iniciado" seja enviada apenas uma vez
CHAT_IDS = ["1320368679","5350961732"]  # Substitua pelo seu chat ID

# Função para enviar a notificação no Telegram
def send_telegram_notification(message):
    TOKEN = '7649414318:AAFfC_fxvyqUlvHy0fNjWpAaYElo2AUXO34'
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    for chat_id in CHAT_IDS:
        payload = {"chat_id": chat_id, "text": message}
        try:
            response = requests.post(url, data=payload)  # Envia a mensagem no Telegram
            if response.status_code == 200:
                print(f"Mensagem enviada para {chat_id}")
            else:
                print(f"Erro ao enviar mensagem para {chat_id}: {response.status_code}")
        except Exception as e:
            print(f"Erro ao enviar mensagem para o Telegram: {e}")

# Rota para receber os pings dos supervisores
@app.route('/ping', methods=['POST'])
def ping():
    global last_ping_times, is_down, notificacao_enviada  # Declara as variáveis globais
    supervisor_name = request.json.get("supervisor_name")  # Recebe o nome do supervisor que está enviando o ping
    if not supervisor_name:
        return jsonify({"status": "Supervisor não identificado"}), 400

    last_ping_times[supervisor_name] = time.time()  # Atualiza o tempo do último ping para o supervisor

    # Verifica se a notificação de "início" já foi enviada
    if supervisor_name not in notificacao_enviada:
        send_telegram_notification(f"✅ {supervisor_name} iniciou!")
        notificacao_enviada[supervisor_name] = True  # Marca a notificação como enviada

    # Verifica se o supervisor estava "down" e voltou ao normal
    if supervisor_name in is_down and is_down[supervisor_name]:
        send_telegram_notification(f"✅ {supervisor_name} voltou ao normal e está ativo novamente.")
        is_down[supervisor_name] = False  # Restabelece o estado do supervisor para "ativo"

    return jsonify({"status": "Ping recebido"})

# Função para monitorar a falta de pings de cada supervisor
def monitor_pings():
    global last_ping_times, is_down
    while True:
        time.sleep(20)  # Verifica a cada 10 segundos
        for supervisor_name, last_ping_time in last_ping_times.items():
            current_time = time.time()  # Obter o tempo atual em segundos (float)
            if current_time - last_ping_time > 30:  # Se não receber o ping dentro de 30 segundos
                if supervisor_name not in is_down or not is_down[supervisor_name]:  # Só envia notificação se o status não for "down"
                    send_telegram_notification(f"⚠️ {supervisor_name} está inativo!")
                    is_down[supervisor_name] = True  # Marca que o supervisor está "down"
            else:
                print(f"{supervisor_name} está ativo!")

if __name__ == '__main__':
    import threading
    threading.Thread(target=monitor_pings, daemon=True).start()  # Inicia o monitoramento em uma thread separada
    app.run(host='0.0.0.0', port=5000)  # Configuração do servidor Flask
