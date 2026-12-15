import os, requests, random
from flask import Flask, request
TOKEN = os.environ.get("BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"
app = Flask(__name__)
admins = set()
warns = {}
points = {}
Q = [("عاصمة اليمن؟", "صنعاء"), ("2+2 كم؟", "4"), ("عاصمة السعودية؟", "الرياض")]
def send(c, t):
    requests.post(f"{API}/sendMessage", data={"chat_id": c, "text": t})
@app.route("/", methods=["GET"])
def home():
    return "Bot is running"
@app.route("/", methods=["POST"])
def webhook():
    d = request.get_json(force=True, silent=True) or {}
    m = d.get("message", {})
    c = m.get("chat", {}).get("id")
    txt = (m.get("text") or "").strip()
    uid = m.get("from", {}).get("id")
    if not c or not txt:
        return "ok"
    low = txt.lower()
    if low == "تفعيل":
        admins.add(c)
        send(c, "تم تفعيل البوت")
        return "ok"
    if c not in admins:
        return "ok"
    if low == "هلا" or low == "السلام عليكم":
        send(c, "هلا نورت القروب")
    elif low == "كيفك":
        send(c, "تمام وانت كيفك؟")
    elif low == "سؤال":
        q, a = random.choice(Q)
        points[c] = a
        send(c, "السؤال: " + q)
    elif low in ["صنعاء", "4", "الرياض"] and points.get(c) == low:
        send(c, "صح عليك! +1 نقطة")
        points.pop(c, None)
    elif low == "تحذير" and m.get("reply_to_message"):
        tid = m["reply_to_message"]["from"]["id"]
        warns[tid] = warns.get(tid, 0) + 1
        send(c, f"تحذير {warns[tid]}/3 لهذا العضو")
    elif low == "كتم" and m.get("reply_to_message"):
        send(c, "تم كتم العضو")
    return "ok"
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
