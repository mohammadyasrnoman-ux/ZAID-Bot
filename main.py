import os, requests, time
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("BOT_TOKEN")
URL = f"https://api.telegram.org/bot{TOKEN}/"
def api(m,d=None): return requests.post(URL+m, data=d).json()
def send(c,t,r=None):
    d={"chat_id":c,"text":t}
    if r: d["reply_to_message_id"]=r
    return api("sendMessage",d)
def dele(c,m): api("deleteMessage",{"chat_id":c,"message_id":m})
active=set()
replies={"هلا":"هلاااا 🎀 نورت","كيفك":"انا تمام وانت كيفك؟ 😍","شكرا":"العفو حبيبي ❤️","احبك":"وانا احبك اكثر 🎀","من انت":"انا لولو 🎀
