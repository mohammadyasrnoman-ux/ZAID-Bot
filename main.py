import os, random, requests
from flask import Flask, request
app = Flask(__name__)
TOKEN = os.environ.get("BOT_TOKEN")
GEMINI = os.environ.get("GEMINI_API_KEY")
admins=set(); points={}; warns={}
requests.get(f"https://api.telegram.org/bot{TOKEN}/setWebhook",params={"url":"https://zaid-bot.onrender.com/webhook"})
Q=[("عاصمة اليمن؟","صنعاء"),("2+2؟","4"),("عاصمة السعودية؟","الرياض")]
def send(c,t):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",json={"chat_id":c,"text":t})
def ask_gemini(q):
    try:
        r=requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI}",json={"contents":[{"parts":[{"text":"انت لولو، بوت قروب لطيف ومرح، رد بالعربي باختصار: "+q}]}]},timeout=30)
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return "تعبت شوي، جرب مرة ثانية 😅"
@app.route("/")
def home(): return "Lulu is alive!"
@app.route("/webhook",methods=["POST"])
def webhook():
    d=request.get_json(silent=True) or {}
    m=d.get("message") or {}
    c=m.get("chat",{}).get("id")
    txt=(m.get("text") or "").strip()
    uid=m.get("from",{}).get("id")
    if not c or not txt: return "ok"
    low=txt.lower()
    if low=="تفعيل":
        admins.add(c); send(c,"تم تفعيل البوت"); return "ok"
    if c not in admins: return "ok"
    if low=="هلا" or low=="السلام عليكم":
        send(c,"هلا نورت القروب")
    elif low=="كيفك":
        send(c,"تمام وانت كيفك؟")
    elif low=="سؤال":
        q,a=random.choice(Q); points[c]=a; send(c,"السؤال: "+q)
    elif points.get(c)==low:
        send(c,"صح عليك! +1 نقطة"); points.pop(c,None)
    elif low=="تحذير" and m.get("reply_to_message"):
        tid=m["reply_to_message"]["from"]["id"]
        warns[tid]=warns.get(tid,0)+1
        send(c,f"تحذير {warns[tid]}/3 لهذا العضو")
    elif low=="كم" and m.get("reply_to_message"):
        send(c,"تم كم العضو")
    elif "لولو" in low:
        send(c,ask_gemini(txt.replace("لولو","").strip() or "هلا"))
    return "ok"
if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",10000)))
