import os, requests, time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), BaseHTTPRequestHandler).serve_forever()
threading.Thread(target=keep_alive, daemon=True).start()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
URL = f"https://api.telegram.org/bot{TOKEN}"

def api(method, data=None):
    return requests.post(f"{URL}/{method}", json=data).json()

offset = 0
while True:
    try:
        res = api("getUpdates", {"offset": offset, "timeout": 30})
        for u in res.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message")
            if not msg:
                continue
            chat_id = msg["chat"]["id"]
            text = msg.get("text", "")
            if text == "/start":
                api("sendMessage", {"chat_id": chat_id, "text": "هلااا نورت"})
            else:
                api("sendMessage", {"chat_id": chat_id, "text": "تمام وانت كيفك؟"})
    except Exception as e:
        print(e)
        time.sleep(2)
