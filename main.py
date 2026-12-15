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
