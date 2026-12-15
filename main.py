import os, requests, time, json, random
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), BaseHTTPRequestHandler).serve_forever()
threading.Thread(target=keep_alive, daemon=True).start()
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
API = f"https://api.telegram.org/bot{TOKEN}"
offset = 0
active = set()
points = {}; games = {}; locks = {}; warns = {}; flood = {}; logs = []; whispers = {}
BAD = ["سب", "شتيمة", "كلب", "حمار", "غبي"]
QUESTIONS = [("ما أول سورة نزلت؟|العلق","دينية"),("من أول الخلفاء؟|ابو بكر","دينية"),("عاصمة العثمانيين؟|اسطنبول","تاريخية"),("من بنى الأهرامات؟|الفراعنة","تاريخية"),("أكبر دولة؟|روسيا","ثقافية"),("ألوان قوس قزح؟|7","ثقافية")]
TF = [("مكة أول مدينة في الإسلام|صح","صح"),("الشمس تدور حول الأرض|خطأ","خطأ")]
CHARS = [("نبي ابتلعه الحوت؟|يونس","يونس")]
PUZZ = [("له أسنان ولا يعض؟|المشط","المشط"),("يصعد ولا ينزل؟|العمر","العمر")]
REPLIES = {"هلا":"هلااا نورت 😍 وينك مختفي؟","السلام عليكم":"وعليكم السلام نورت القروب ❤️","كيفك":"تمام الحمدلله وانت كيفك؟
def send(chat_id, text, reply_to=None):
    d = {"chat_id": chat_id, "text": text}
    if reply_to: d["reply_to_message_id"] = reply_to
    requests.post(f"{API}/sendMessage", data=d)
def dele(chat_id, mid):
    requests.post(f"{API}/deleteMessage", data={"chat_id": chat_id, "message_id": mid})
def warn(chat_id, user_id, name, msg_id):
    k=f"{chat_id}_{user_id}"
    warns[k]=warns.get(k,0)+1
    if warns[k]>=3:
        requests.post(f"{API}/restrictChatMember", data={"chat_id": chat_id, "user_id": user_id, "permissions": json.dumps({"can_send_messages": False}), "until_date": int(time.time())+3600})
        send(chat_id, f"⚠️ {name} وصل 3 إنذارات وتم كتمه ساعة")
        warns[k]=0
    else:
        send(chat_id, f"⚠️ تحذير {name} ({warns[k]}/3)", msg_id)
while True:
    try:
        r = requests.get(f"{API}/getUpdates", params={"offset": offset, "timeout": 30}).json()
        for u in r.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message", {})
            if not msg: continue
            chat_id = msg["chat"]["id"]
            msg_id = msg["message_id"]
            user_id = msg["from"]["id"]
            name = msg["from"].get("first_name","")
            text = msg.get("text","").strip()
            reply = msg.get("reply_to_message")
            if text == "تفعيل":
                active.add(chat_id)
                send(chat_id, "✅ تم تفعيل البوت\nاكتب: سؤال / لغز / منشن / همس", msg_id)
                continue
            if text == "تعطيل":
                active.discard(chat_id)
                send(chat_id, "تم تعطيل البوت ⛔")
                continue
            if chat_id not in active: continue
            if chat_id not in locks: locks[chat_id]=set()
            L = locks[chat_id]
            if "new_chat_members" in msg:
                for m in msg["new_chat_members"]:
                    send(chat_id, f"أهلاً {m.get('first_name','')} نورت 🌹")
                continue
            k=f"{chat_id}_{user_id}"
            now=time.time()
            flood[k]=[t for t in flood.get(k,[]) if now-t<5]+[now]
            if len(flood[k])>5:
                dele(chat_id, msg_id)
                warn(chat_id, user_id, name, msg_id)
                continue
            if "المجموعة" in L and text not in ["فتح المجموعة"]:
                dele(chat_id, msg_id)
                continue
            if "photo" in msg and "الصور" in L:
                dele(chat_id, msg_id)
                continue
            if "video" in msg and "الفيديو" in L:
                dele(chat_id, msg_id)
                continue
            if "sticker" in msg and "الملصقات" in L:
                dele(chat_id, msg_id)
                continue
            if "forward_from" in msg and "التوجيه" in L:
                dele(chat_id, msg_id)
                continue
            if ("http" in text or "t.me/" in text) and "الروابط" in L:
                dele(chat_id, msg_id)
                send(chat_id, f"ممنوع الروابط يا {name} 🚫")
                continue
                        if text=="سؤال":
                q,cat=random.choice(QUESTIONS)
                qq,ans=q.split("|")
                games[chat_id]=ans
                send(chat_id, f"سؤال {cat} ❓\n{qq}")
                continue
            if text=="صح ام خطأ":
                q,ans=random.choice(TF)
                games[chat_id]=ans
                send(chat_id, f"صح أم خطأ؟ 🤔\n{q}")
                continue
            if text=="خمن":
                q,ans=random.choice(CHARS)
                games[chat_id]=ans
                send(chat_id, f"تخمين 🕵️\n{q}")
                continue
            if text=="لغز":
                q,ans=random.choice(PUZZ)
                games[chat_id]=ans
                send(chat_id, f"لغز 🧩\n{q}")
                continue
            if text=="نقاطي":
                send(chat_id, f"نقاطك يا {name}: {points.get(f'{chat_id}_{user_id}',0)} 🏆")
                continue
            if text=="ترتيب":
                arr=sorted([(kk,v) for kk,v in points.items() if kk.startswith(str(chat_id))], key=lambda x:-x[1])[:5]
                send(chat_id, "🏆 ترتيب الفائزين:\n"+"\n".join([f"{i+1}. {v} نقطة" for i,(kk,v) in enumerate(arr)]) if arr else "مافي نقاط")
                continue
            if chat_id in games and text:
                if text==games[chat_id]:
                    kk=f"{chat_id}_{user_id}"
                    points[kk]=points.get(kk,0)+10
                    send(chat_id, f"صح يا {name} 🎉 +10 | نقاطك: {points[kk]}")
                    del games[chat_id]
                    continue
                                if not reply: continue
            target=reply["from"]["id"]
            tname=reply["from"].get("first_name","")
            if text=="رفع مشرف":
                requests.post(f"{API}/promoteChatMember", data={"chat_id": chat_id, "user_id": target, "can_delete_messages": True, "can_restrict_members": True})
                send(chat_id, f"تم رفع {tname} مشرف 👑")
            elif text=="تنزيل مشرف":
                requests.post(f"{API}/promoteChatMember", data={"chat_id": chat_id, "user_id": target, "can_delete_messages": False, "can_restrict_members": False})
                send(chat_id, f"تم تنزيل {tname}")
            elif text=="كتم":
                requests.post(f"{API}/restrictChatMember", data={"chat_id": chat_id, "user_id": target, "permissions": json.dumps({"can_send_messages": False}), "until_date": int(time.time())+3600})
                send(chat_id, f"تم كتم {tname} 🔇")
            elif text=="فك كتم":
                requests.post(f"{API}/restrictChatMember", data={"chat_id": chat_id, "user_id": target, "permissions": json.dumps({"can_send_messages": True, "can_send_media_messages": True, "can_send_other_messages": True, "can_add_web_page_previews": True})})
                send(chat_id, f"تم فك كتم {tname} 🔊")
            elif text=="تقييد":
                requests.post(f"{API}/restrictChatMember", data={"chat_id": chat_id, "user_id": target, "permissions": json.dumps({"can_send_messages": False, "can_send_media_messages": False})})
                send(chat_id, f"تم تقييد {tname} ⛔")
            elif text=="تحذير":
                warn(chat_id, target, tname, msg_id)
            elif text=="حظر":
                requests.post(f"{API}/banChatMember", data={"chat_id": chat_id, "user_id": target})
                send(chat_id, f"تم حظر {tname} 🚫")
            elif text=="فك حظر":
                requests.post(f"{API}/unbanChatMember", data={"chat_id": chat_id, "user_id": target})
                send(chat_id, f"تم فك حظر {tname} ✅")
            elif text=="طرد":
                requests.post(f"{API}/banChatMember", data={"chat_id": chat_id, "user_id": target})
                requests.post(f"{API}/unbanChatMember", data={"chat_id": chat_id, "user_id": target})
                send(chat_id, f"تم طرد {tname} 👋")
    except Exception as e:
        print(e)
        time.sleep(3)
