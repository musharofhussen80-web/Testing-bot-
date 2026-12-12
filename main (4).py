import requests
import time
import json
import os
import copy
import queue
import firebase_admin
from firebase_admin import credentials, firestore
import uuid
import threading
import random
import re
import html
import pyotp
from collections import Counter 
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin

# ==========================================
# Configuration (Token & Owner ID)
# ==========================================
TOKEN = "8931026502:AAE9wIY5OcG531ay5qnNoz4SJXTEe_SPCl8"
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"

OWNER_ID = 5409553122
BOT_USERNAME = ""
DB_FILE = "bot_data.json"

# ==========================================
# Premium Emoji Database
# ==========================================
PEM = {
    "ok": '<tg-emoji emoji-id="5352694861990501856">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="5420130255174145507">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="5336944168944047463">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="5353032893096567467">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="5352861489541714456">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5352721946054268944">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5352597830089347330">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="5352877703043258544">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="5348469219761626211">💸</tg-emoji>',
    "gift": '<tg-emoji emoji-id="5420396762189831222">🎁</tg-emoji>',
    "msg": '<tg-emoji emoji-id="5337302974806922068">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5420155432272438703">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="5420517437885943844">🔗</tg-emoji>',
    "trash": '<tg-emoji emoji-id="5422557736330106570">🗑</tg-emoji>',
    "upload": '<tg-emoji emoji-id="5353001161878182134">📤</tg-emoji>',
    "world": '<tg-emoji emoji-id="5336972142066047577">🌐</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5353022963132174959">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5337132498965010628">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="5352922460897452503">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="5352552689983067014">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5353027129250453493">👋</tg-emoji>'
}

GLOBAL_BODY_EMOJIS = {
    "➖": "5870818207383686839", "🚫": "5334807341109908955", "😒": "5334763399299506604",
    "🖥": "5334880948259427772", "🌐": "5334590977837403844", "🌟": "5337102391244263212",
    "🕓": "5336983442125001376", "⌛": "5337172996211648018", "💬": "5337302974806922068",
    "🔐": "5337255927735163754", "🍏": "5337132498965010628", "❔": "5336850036145823599",
    "⚠️": "5336944168944047463", "🔥": "5337267511261960341", "💸": "5348469219761626211",
    "🥚": "5348390922507817684", "👨‍⚖": "5334763399299506604", "🐁": "5348494358205207761",
    "🧻": "5348486915026884464", "⚗": "5346311574221000149", "🛴": "5348075478634766440",
    "📊": "5353032893096567467", "🔢": "5352862640592949843", "👤": "5352861489541714456",
    "📁": "5352721946054268944", "🚀": "5352597830089347330", "💎": "5352838545826420397",
    "📍": "5352922460897452503", "👋": "5353027129250453493", "✅": "5352694861990501856",
    "1️⃣": "5352651766288652742", "2️⃣": "5355186458418257716", "3️⃣": "5352867219028091093",
    "4️⃣": "5352566657216714037", "5️⃣": "5353086880835474989", "6️⃣": "5354859211975071385",
    "7️⃣": "5352859127309707652", "8️⃣": "5352957533600389988", "9️⃣": "5353060913463204207",
    "🔤": "5352727417842606016", "📣": "5352980533150259581", "📤": "5353001161878182134",
    "✨": "5352552689983067014", "🔹": "5352638632278660622", "🎙": "5355102594886833928",
    "💴": "5352985330628730418", "📅": "5352585194295564660", "📴": "5352974971167611327",
    "✏️": "5395444784611480792", "📱": "5337132498965010628", "🔗": "5420517437885943844",
    "❌": "5420130255174145507", "⚙️": "5420155432272438703", "🫂": "5420145051336485498",
    "➕": "5420323438508155202", "🗑": "5422557736330106570", "🎁": "5420396762189831222",
    "➤": "5420618897898381296", "🏢": "5420156334215565595", "💳": "5190899075968441286",
    "📝": "5192739271886282680", "🛡": "5190447043545438788", "🤝": "5192805934073685937",
    "💰": "5190576863226933563", "👀": "5190645917711114179", "🕹": "5193100774988617665",
    "🟢": "5192812028632274956", "🧪": "5190781475468915802", "🎨": "5190751148704833975",
    "📂": "5257969839313526622", "🌍": "5780471598922337683", "📌": "5318986077455795572",
    "📢": "5789428375261023681", "🆔": "5352862640592949843", "📈": "5352877703043258544",
    "🔔": "5352980533150259581", "🏦": "5348469219761626211", "🧾": "5192739271886282680",
    "👨‍⚖️": "5334763399299506604", "🔍": "5463352748751753567",
    "🔑": "5197288647275071607"
}

DEFAULT_CUSTOM_MESSAGES = {
    "start": {"text": '╭━━〔 <tg-emoji emoji-id="5461117441612462242">⭐</tg-emoji> 𝐑𝐌 𝐗𝐄𝐋 𝐁𝐎𝐓 〕━━╮\n\n<tg-emoji emoji-id="5253690290950141189">✨</tg-emoji> 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 <tg-emoji emoji-id="5253744033875915388">✨</tg-emoji>\n\n<tg-emoji emoji-id="5337080053119336309">🤖</tg-emoji> RM XEL BOT <tg-emoji emoji-id="5325547803936572038">🔹</tg-emoji> -এ আপনাকে স্বাগতম!\n\n<tg-emoji emoji-id="5461131730968651745">⚡</tg-emoji> Fast • <tg-emoji emoji-id="5229178191037351807">🧠</tg-emoji> Smart • <tg-emoji emoji-id="5258500400918587241">🔒</tg-emoji> Secure\n\n❤️ ধন্যবাদ আমাদের সাথে থাকার জন্য।\n\n╰━━━<tg-emoji emoji-id="5332644013327526955">🌟</tg-emoji> 𝐄𝐧𝐣𝐨𝐲 <tg-emoji emoji-id="5332644013327526955">🌟</tg-emoji>━━━╯', "buttons": []},
    "get_number": {"text": f"{PEM['pin']} Select a service:", "buttons": []},
    "select_country": {"text": f"📌 Select a country for {{service}}:", "buttons": []}, 
    "search_number": {"text": "╔═══════════╗\n     🔍 <b>SEARCH NUMBER</b>\n╚═══════════╝\n✅ Enter 3 to 9 digits  \nto search for a number.\n━━━━━━━━━━━━━\n📝 Example:\n➥ 880\n➥ 9227373\n━━━━━━━━━━━━━\n🔍 Fast Number Lookup System", "buttons": []},
    "traffic": {"text": f"{PEM['graph']} <b>Traffic Overview</b>\n\n{PEM['ok']} Available Numbers: {{avail}}\n{PEM['rocket']} Assigned Numbers: {{assigned}}", "buttons": []},
    "refer": {"text": f"➖➖➖➖➖➖➖\n« {PEM['gift']} REFER & EARN »\n➖➖➖➖➖➖➖\n{PEM['link']} YOUR LINK:\n<code>{{ref_link}}</code>\n➖➖➖➖➖➖➖\n{PEM['user']} TOTAL REFERS: <b>{{total_ref}}</b>\n➖➖➖➖➖➖➖\n{PEM['money']} PER REFER: <b>{{ref_reward}} BDT</b>\n➖➖➖➖➖➖➖", "buttons": []},
    "withdrawal": {"text": "➖➖➖➖➖➖➖\n《 😒 WITHDRAWAL 》\n➖➖➖➖➖➖➖\n👋 Total Otp: {total_otp}\n➖➖➖➖➖➖➖\n🫂 Total Reffer :{total_ref}\n➖➖➖➖➖➖➖\n📅 BALANCE: {bal} BDT\n➖➖➖➖➖➖➖\n🔐 MINIMUM: {min_w} BDT\n➖➖➖➖➖➖➖\nSELECT METHOD:", "buttons": []},
    "support": {"text": f"{PEM['msg']} Live Support\n\nSend your message and our admin will reply shortly.", "buttons": []}
}

# ==========================================
# Firebase Setup
# ==========================================
firebase_credentials_json = r"""
{
  "type": "service_account",
  "project_id": "xpanel-bot",
  "private_key_id": "9c1564bc3a3a89ec51aeeecf4dbcf3d7040b8aa4",
  "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvAIBADANBgkqhkiG9w0BAQEFAASCBKYwggSiAgEAAoIBAQDrxYp87G4scJoQ\nnqtR10lw+7hia/w9aNuHdTAxgberGi/wQtX3XodRXpYwyJ02IqFvLNmIOF4/v9Nv\nRRv5fQMrMvjopK3TTIFEeQGgze4raP+AH97uhzX7ycJLHUb/j7uLop9xoim8x3hS\nmlhf00EmtRyTgyn7Xf+ViDzJEY/Tm8nrtyKQH7qLanFZ/jNFaCqrbrKjy/73uyGX\n63n1O5JCIeHZEozYadeTCxi4I92q46K12W607VdcRsO05YhZ1VIVbSN0hafveJB5\nIcIv+qeXtxk0EEI+l08MY9jcpXNIIWCzKTVzZrOjtPlggSZEszR+VBygIhBCca8n\nrNdBSnSBAgMBAAECgf8za7dIh51/vmSGO2oh71I/0fvk0KhdZwEktJT44dGs/4kf\nsslM/3uDw51TW8Lt4PT/H55R7KP27goEZTjfW48qsh3sn1NJ7OWZ3spRcphUihHa\nCm6/Qb4EVtHekAQWuMJZMfPpqfRwYmYGSKNS7ZVysQ1fyWYz7Hb8UI+b9WM+QyYb\ngHfZsoVDs0/Wt94M7b+Wu98bd7vcEtdQkjJ6NrpjvaAah5jWAlrPic7b1eKDMfOu\nSRjG1hv/pvZNAFWD+4S3sHhMsgS8KTdC0UcdubOpZHi2/MX9J4V8hNas69huroJH\nL5GOYfi61tEMPNfzhSJZ0vj0MoEYIy6MtII01WECgYEA+Af5bqaycPqQ7MDx1JVV\nNH/lVKe0+PvKsM4PDYzFp0QagK4dGy6ShQOpTwudV00KbWJwxA6v8uGxifJCWi2y\n6JqgZ/6KAw+0IOELJyHtOeUN0o7AFl67myhcqhGSAPIISkv4Mkur3IsmWnQPi1/M\neZwKk9A8XevcpRpaLlvE/NkCgYEA81i70+u5iGdVuqzHaa63awJaK4NSl/g8s8i8\nRfoQGqlZE+9n6kFs/cw+F1P8nsDTQh8ey/zmCMUJj5BejNpxuxgIPi+vS8jIe2oV\nqeDzhGB2OrD20Qu/YXpi7C7BlWVB277xhj+kjTf9+mEdR38gankFkXjEQ7lGl1To\n75tbC+kCgYEA5cFdSSaZfRZeUTGZ0jZSq0MeCIEhntJ/O7BlOUQBg6QOeMzQoXFO\nwHBX0aUMpuXylsjtdG+2hOKUNxh2ZlqWs+koVazv404UqbBNSH6g5VRMrZMWVKKE\nXoHQ9Kk5+i45h7k/vDdkh/NOH9QK4ixnmO72zV3DzazCwx3aE79mhmECgYEAp3Jf\njKuftySj8RgC/82hmJi9w0NSChBedLekFeLEQhRVn0oVjzQF834fG55HLlYxCEax\nwlv7Tf2HXqpQ5UtLBxq6UVAup0855PJShdqstmJJ+IjczWvv/PtiJnLl8g8DClqR\nh3czm5jzwt4gb5oijCFKm5cmNhO/Z1KeFoIoXEECgYAkozTMP5+e6LqwmH81mgbA\nZyEzxRvAuzW5h+sqODVQ9Z3uRy7TWY1gbPOePpS39r1TAwOoD72AOrbjZzHeSmC3\nc7qzA0Z5eCMBFfWzG5FsBTeLdswNFCp3sR1aUK/i4V6ScWYSSJrWpw6ArlTvd7FM\nwe0030/UyeyGtvPZWmO2Qg==\n-----END PRIVATE KEY-----\n",
  "client_email": "firebase-adminsdk-fbsvc@xpanel-bot.iam.gserviceaccount.com",
  "client_id": "113053886920614848853",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/firebase-adminsdk-fbsvc%40xpanel-bot.iam.gserviceaccount.com",
  "universe_domain": "googleapis.com"
}
"""

try:
    cred_dict = json.loads(firebase_credentials_json)
    cred = credentials.Certificate(cred_dict)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    print("✅ Firebase Connected! (Full Sync Enabled)")
except Exception as e:
    print(f"❌ Firebase Error: {e}")
    db = None

bot_settings = {
    "admins": [OWNER_ID],
    "panels": [], 
    "fw_groups": [], 
    "otp_link": "https://t.me/your_otp_group",
    "withdraw_on": True,
    "min_withdraw": 30.0,
    "otp_reward": 0.1,
    "service_otp_rates": {},
    "country_otp_rates": {},
    "service_country_rates": {},
    "console_fw_on": True,
    "console_fw_sources": {"s": True, "v": True, "z": True},   # per-panel console forward ON/OFF (s=Stex, v=Voltx, z=Zenex)
    "console_fw_services": {"FACEBOOK": True, "INSTAGRAM": True, "WHATSAPP": True, "TELEGRAM": True},
    "user_otp_rates": {},
    "refer_reward": 0.2,
    "cooldown": 10,
    "num_req": 3,
    "num_share": 1, 
    "support_link": "https://t.me/your_support",
    "w_methods": ["bKash", "Nagad", "Rocket"],
    "w_group": "", 
    "payout_services": [],
    
    "fj_on": False,
    "fj_channels": [], 
    "fj_links": {},
    "stex_keys": [], 
    "voltx_keys": [],
    "zenex_keys": [],
    "search_countries": [],
    "stex_services": {},
    "voltx_services": {},
    "zenex_services": {},
    "zenex_search_countries": [],
    "zenex_auto": False,
    "ivas_keys": [],
    "ivas_services": {},
    "ivas_search_countries": [],
    "univ_keys": [],
    "premium_flags": {
        "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5913463998522592692"},
        "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5911365056594973179"},
        "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5913754823643107921"},
        "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5913705895375672082"},
        "44": {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"}
    },
    "premium_apps": {
        "FACEBOOK": {"char": "🚫", "id": "5334807341109908955", "name": "Facebook"},
        "WHATSAPP": {"char": "🚫", "id": "5334759662677957452", "name": "WhatsApp"}
    },
    "custom_messages": DEFAULT_CUSTOM_MESSAGES.copy(),
    "main_menu_buttons": {
        "get_number": True,
        "two_fa": True,
        "balance": True,
        "traffic": True,
        "live_support": True,
        "leaderboard": True,
        "admin_panel": True,
    },
    "main_menu_layout": {
        "get_number": "side",
        "two_fa": "side",
        "balance": "side",
        "traffic": "side",
        "live_support": "side",
        "leaderboard": "side",
        "admin_panel": "single",
    }
}

FS_KEYS = [
    "admins", "panels", "fw_groups", "otp_link", "withdraw_on", 
    "min_withdraw", "otp_reward", "otp_per_number_limit", "service_otp_rates", "country_otp_rates", "service_country_rates", "console_fw_on", "console_fw_sources", "console_fw_services", "console_btn", "user_otp_rates", "refer_reward", "cooldown", 
    "num_req", "num_share", "support_link", "w_methods", "w_group", "stex_keys", "voltx_keys", "zenex_keys", "zenex_services", "zenex_search_countries", "zenex_auto", "ivas_keys", "ivas_services", "ivas_search_countries", "univ_keys", "search_countries", "stex_services", "voltx_services",
    "fj_on", "fj_channels", "fj_links", "fj_alert_on", "fj_daily", "voltx_auto", "stex_auto", "main_menu_buttons", "main_menu_layout", "otp_tpl_emoji", "otp_card_width", "otp_anim_on", "payout_services"
]

number_batches = {}
used_numbers_list = []
stex_assigned_numbers = {} 
voltx_assigned_numbers = {}
zenex_assigned_numbers = {}
ivas_assigned_numbers = {}      # number -> chat_id (IVAS pool numbers handed out to users)
ivas_assigned_ts = {}           # number -> time it was handed out (hold timer)
ZENEX_BASE_URL = "https://api.zenexnetwork.com"        # Core API  (header: mapikey)
ZENEX_WEB_URL = "https://www.zenexnetwork.com"         # Web API   (public global live console)
STEX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tness/@public/api"
VOLTX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api"
total_uploaded_stats = 0
total_assigned_stats = 0
processed_otps = set() 
_otp_baseline_done = set()  # sources whose first fetch (old OTPs) was already marked as seen without forwarding
recent_traffic = []
# Leaderboard lives in the local DB file (bot_data.json), NOT in Firebase
leaderboard_data = {"otps": {}, "refs": {}, "names": {}, "w_history": []}
_lb_lock = threading.Lock()
user_banned_cache = {}
pending_withdrawals = {}
BUTTON_CACHE = {}

# Active HTTP sessions for Auto Captcha Panels
panel_sessions = {}

# 🌟 sAjaxSource (AJAX/DataTable) এবং Fallback HTML Parser Helper Function
def fetch_cpt_panel_cdrs(p, session, check_url):
    res = session.get(check_url, timeout=15)
    html_text = res.text
    
    # সেশন শেষ হয়েছে বা লগইন পেজে রিডাইরেক্ট করেছে কি না তা চেক করা
    if "login" in html_text.lower() or "signin" in html_text.lower() or any(x in html_text for x in ["Sign in to your account", "Please sign in", "Welcome back!"]):
        raise Exception("Session expired")
        
    soup = BeautifulSoup(html_text, 'html.parser')
    s_ajax_source = ""
    for script in soup.find_all("script"):
        script_text = script.string or ""
        match = re.search(r'sAjaxSource":\s*"([^"]+)"', script_text)
        if match:
            s_ajax_source = match.group(1)
            break
            
    results = []
    
    n_col_name = p.get("num_col_name", "number").lower()
    m_col_name = p.get("msg_col_name", "message").lower()
    n_idx = int(p.get("num_col_idx", 1)) - 1 if p.get("num_col_idx") else 1
    m_idx = int(p.get("msg_col_idx", 2)) - 1 if p.get("msg_col_idx") else 2

    # ৫.১ যদি sAjaxSource AJAX লিংক পাওয়া যায়
    if s_ajax_source:
        baseUrl = p.get("login_url", "").split("/client")[0].split("/login")[0].strip()
        if not baseUrl.startswith("http"):
            baseUrl = "http://" + baseUrl
            
        full_ajax_url = ""
        if s_ajax_source.startswith("http"):
            full_ajax_url = s_ajax_source
        elif s_ajax_source.startswith("/"):
            full_ajax_url = f"{baseUrl}{s_ajax_source}"
        else:
            last_slash_idx = check_url.rfind("/")
            current_dir = check_url[:last_slash_idx]
            full_ajax_url = f"{current_dir}/{s_ajax_source}"

        if "iDisplayLength" not in full_ajax_url:
            # 250 এর জায়গায় 10000 করে দেওয়া হলো যাতে সব মেসেজ ফেচ করতে পারে
            query_params = "sEcho=1&iColumns=7&iDisplayStart=0&iDisplayLength=10000&sSearch=&iSortingCols=1&iSortCol_0=0&sSortDir_0=desc"
            divider = "&" if "?" in full_ajax_url else "?"
            full_ajax_url += f"{divider}{query_params}"

        ajax_headers = {
            "Referer": check_url,
            "X-Requested-With": "XMLHttpRequest"
        }
        
        ajax_res = session.get(full_ajax_url, headers=ajax_headers, timeout=15)
        data_dict = ajax_res.json()
        rows = data_dict.get("aaData", [])
        for row_val in rows:
            if not isinstance(row_val, list):
                continue
                
            if len(row_val) < max(n_idx, m_idx) + 1:
                continue
                
            num_val = row_val[n_idx] if (0 <= n_idx < len(row_val)) else row_val[2]
            msg_val = row_val[m_idx] if (0 <= m_idx < len(row_val)) else row_val[4]
            
            clean_num = re.sub(r'\D', '', str(num_val))
            if clean_num and 5 <= len(clean_num) <= 18:
                otp = extract_otp_code(msg_val)
                if otp and len(msg_val) > 4:
                    results.append({"number": clean_num, "message": msg_val, "otp": otp})
                    
    else:
        # ৫.২ ডাইরেক্ট HTML টেবিল থেকে রিড করার ব্যাকআপ লজিক
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if not rows: continue
            
            final_n_idx = n_idx
            final_m_idx = m_idx
            
            header_cells = rows[0].find_all(['th', 'td'])
            for i, cell in enumerate(header_cells):
                c_text = cell.get_text(strip=True).lower()
                if n_col_name in c_text: final_n_idx = i
                if m_col_name in c_text: final_m_idx = i

            for row in rows:
                cols = row.find_all(['td', 'th'])
                if all(c.name == 'th' for c in cols): continue
                
                if len(cols) > max(final_n_idx, final_m_idx):
                    num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                    msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)
                    
                    clean_num = re.sub(r'\D', '', num_text)
                    if clean_num and 5 <= len(clean_num) <= 18:
                        otp = extract_otp_code(msg_text)
                        if otp and len(msg_text) > 4:
                            results.append({"number": clean_num, "message": msg_text, "otp": otp})
                            
    return results, html_text

# Track active number sessions to expire them automatically
user_active_sessions = {}

def load_db():
    global bot_settings, number_batches, used_numbers_list, total_uploaded_stats, total_assigned_stats, recent_traffic, stex_assigned_numbers, voltx_assigned_numbers, zenex_assigned_numbers, ivas_assigned_numbers, pending_withdrawals
    
    loaded_from_local = False
    
    # ১. প্রথমে Local DB লোড করবে (এটি সবচেয়ে আপডেট থাকে, তাই Key হারাবে না)
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding='utf-8') as f:
                data = json.load(f)
                saved_settings = data.get("bot_settings", {})
                for key, val in saved_settings.items():
                    if key == "custom_messages":
                        for m_key, m_val in val.items():
                            bot_settings["custom_messages"][m_key] = m_val
                    else:
                        bot_settings[key] = val
                        
                for m_key, m_val in DEFAULT_CUSTOM_MESSAGES.items():
                    if m_key not in bot_settings["custom_messages"]:
                        bot_settings["custom_messages"][m_key] = m_val

                # BDT system: drop the old USDT withdrawal method and relabel saved texts to BDT.
                migrated_methods = []
                for method in bot_settings.get("w_methods", []):
                    method_text = str(method).strip()
                    if method_text and method_text.upper() != "USDT" and method_text not in migrated_methods:
                        migrated_methods.append(method_text)
                bot_settings["w_methods"] = migrated_methods or ["bKash", "Nagad", "Rocket"]
                for message_data in bot_settings["custom_messages"].values():
                    if isinstance(message_data, dict) and isinstance(message_data.get("text"), str):
                        message_data["text"] = message_data["text"].replace("USDT", "BDT")

                number_batches = data.get("number_batches", {})
                used_numbers_list = data.get("used_numbers_list", [])
                total_uploaded_stats = data.get("total_uploaded_stats", 0)
                total_assigned_stats = data.get("total_assigned_stats", 0)
                recent_traffic = data.get("recent_traffic", [])
                stex_assigned_numbers = data.get("stex_assigned_numbers", {})
                voltx_assigned_numbers = data.get("voltx_assigned_numbers", {})
                zenex_assigned_numbers = data.get("zenex_assigned_numbers", {})
                ivas_assigned_numbers = data.get("ivas_assigned_numbers", {})
                pending_withdrawals = data.get("pending_withdrawals", {})
                _lb = data.get("leaderboard", {})
                if isinstance(_lb, dict):
                    for _k, _default in (("otps", {}), ("refs", {}), ("names", {}), ("w_history", [])):
                        leaderboard_data[_k] = _lb.get(_k, _default)
                loaded_from_local = True
            print("✅ Local Stock/UI DB Loaded Successfully!")
        except Exception as e:
            print(f"❌ Error loading local DB: {e}")

    # ২. এরপর Firestore থেকে শুধু মিসিং ডেটা লোড করবে (Local ডেটা ওভাররাইট করবে না)
    if db:
        try:
            doc = db.collection('settings').document('bot_config').get()
            if doc.exists:
                fs_data = doc.to_dict()
                for k in FS_KEYS:
                    # যদি Local-এ ডেটা না থাকে (ফাঁকা থাকে), তবেই শুধুমাত্র Firestore থেকে আনবে
                    if k in fs_data and (not loaded_from_local or bot_settings.get(k) in [None, [], ""]):
                        bot_settings[k] = fs_data[k]
                print("✅ Config Synced with Firestore!")
            else:
                fs_data = {k: bot_settings[k] for k in FS_KEYS if k in bot_settings}
                db.collection('settings').document('bot_config').set(fs_data)
                print("✅ Firestore Config Initialized!")
        except Exception as e:
            print(f"❌ Error loading from Firestore: {e}")

    migrated_methods = []
    for method in bot_settings.get("w_methods", []):
        method_text = str(method).strip()
        if method_text and method_text.upper() != "USDT" and method_text not in migrated_methods:
            migrated_methods.append(method_text)
    bot_settings["w_methods"] = migrated_methods or ["bKash", "Nagad", "Rocket"]

_LOCAL_DB_LOCK = threading.Lock()

def save_local_db():
    local_data = {
        "bot_settings": bot_settings,
        "number_batches": number_batches,
        "used_numbers_list": used_numbers_list,
        "total_uploaded_stats": total_uploaded_stats,
        "total_assigned_stats": total_assigned_stats,
        "recent_traffic": recent_traffic,
        "stex_assigned_numbers": stex_assigned_numbers,
        "voltx_assigned_numbers": voltx_assigned_numbers,
        "zenex_assigned_numbers": zenex_assigned_numbers,
        "ivas_assigned_numbers": ivas_assigned_numbers,
        "pending_withdrawals": pending_withdrawals,
        "leaderboard": leaderboard_data
    }
    try:
        with _LOCAL_DB_LOCK:
            _tmp = DB_FILE + ".tmp"
            with open(_tmp, "w", encoding='utf-8') as f:
                json.dump(local_data, f, indent=4)
            os.replace(_tmp, DB_FILE)   # আধা-লেখা file এ data নষ্ট হবে না
    except Exception as e:
        print(f"⚠️ [Local DB] save failed (pending withdrawals ইত্যাদি file-এ যায়নি): {e}")

_local_save_busy = False
def save_local_db_async():
    """OTP আসার পথে বড় JSON লেখা (save_local_db) আর user-এর OTP আটকাবে না — background-এ হয়।"""
    global _local_save_busy
    if _local_save_busy:
        return
    _local_save_busy = True
    def _run():
        global _local_save_busy
        try:
            save_local_db()
        finally:
            _local_save_busy = False
    threading.Thread(target=_run, daemon=True).start()

def _sync_fs():
    if not db: return
    fs_data = {k: bot_settings[k] for k in FS_KEYS if k in bot_settings}
    try:
        db.collection('settings').document('bot_config').set(fs_data)
    except: pass

def save_db():
    save_local_db()
    # 🌟 Firestore Save Threading: মেইন বটকে স্লো না করার জন্য ব্যাকগ্রাউন্ডে সেভ হবে
    # daemon=True সরিয়ে দেওয়া হলো যাতে সার্ভার রিস্টার্টের সময়ও ফায়ারবেস সেভ প্রসেস সম্পূর্ণ হয়
    threading.Thread(target=_sync_fs).start()

# --- Pending withdrawal: local file ছাড়াও Firestore-এ রাখা হয় (restart/redeploy হলেও request হারাবে না) ---
def _fs_pending_save(req_id, req_data):
    if not db:
        return
    try:
        db.collection('pending_withdrawals').document(str(req_id)).set(req_data)
    except Exception as e:
        print(f"⚠️ [Withdraw] Firestore save failed for {req_id}: {e}")

def _fs_pending_delete(req_id):
    if not db:
        return
    try:
        db.collection('pending_withdrawals').document(str(req_id)).delete()
    except Exception as e:
        print(f"⚠️ [Withdraw] Firestore delete failed for {req_id}: {e}")

def sync_pending_from_fs():
    """Firestore-এ থাকা pending request গুলো (local-এ না থাকলে) list-এ যোগ করে।"""
    if not db:
        return
    try:
        added = 0
        for _doc in db.collection('pending_withdrawals').stream():
            if _doc.id not in pending_withdrawals:
                pending_withdrawals[_doc.id] = _doc.to_dict() or {}
                added += 1
        if added:
            print(f"✅ [Withdraw] {added} pending request Firestore থেকে ফিরিয়ে আনা হলো")
    except Exception as e:
        print(f"⚠️ [Withdraw] Firestore sync failed: {e}")

load_db()
sync_pending_from_fs()

def _db_autosave_loop(interval=60):
    """Traffic / Panel count বদলালে প্রতি ১ মিনিটে local DB (bot_data.json) এ আপনা-আপনি save করে (Firebase ছাড়া)।"""
    last_sig = None
    while True:
        time.sleep(interval)
        try:
            sig = json.dumps(
                [total_uploaded_stats, total_assigned_stats, list(recent_traffic)[-3000:],
                 bot_settings.get("source_stats", {}),
                 [(p.get("otp_total"), p.get("otp_today")) for p in bot_settings.get("panels", [])]],
                sort_keys=True, default=str)
            if sig != last_sig:
                if last_sig is not None:
                    save_local_db()   # শুধু local DB (bot_data.json) — Firebase এ যাবে না
                last_sig = sig
        except Exception as _e:
            print(f"⚠️ autosave error: {_e}")

threading.Thread(target=_db_autosave_loop, daemon=True).start()

# ==========================================
# 🆕 Built-in Premium Emoji seed (Apps + Flags)
# Applied once per EMOJI_SEED_VERSION (bump the number to re-apply after editing the data below).
# ==========================================
EMOJI_SEED_VERSION = 2
EMOJI_SEED_APPS = {"FACEBOOK": {"char": "📘", "id": "5429647060888495586", "name": "Facebook"}, "WHATSAPP": {"char": "💬", "id": "5429335048694311011", "name": "WhatsApp"}, "TELEGRAM": {"char": "✈️", "id": "5429178226553431131", "name": "Telegram"}, "WHATSAPP BUSINESSES": {"char": "💼", "id": "5429534532745337203", "name": "WhatsApp Businesses"}, "IMO": {"char": "💭", "id": "5431378937731129128", "name": "Imo"}, "INSTAGRAM": {"char": "📸", "id": "5431651633794690284", "name": "Instagram"}, "APPLE": {"char": "🍎", "id": "5429265925490647629", "name": "Apple"}, "GOOGLE": {"char": "🔍", "id": "5429558795015593080", "name": "Google"}, "MICROSOFT": {"char": "🪟", "id": "5979047775470358891", "name": "Microsoft"}, "OTHER": {"char": "📶", "id": "5429353834881261942", "name": "Other"}, "TEAMS": {"char": "🧑‍🤝‍🧑", "id": "5334590977837403844", "name": "Teams"}, "TIKTOK": {"char": "🎵", "id": "5429551390491977533", "name": "Tiktok"}, "BKASH": {"char": "🏦", "id": "5431552076452766597", "name": "Bkash"}, "ROCKET": {"char": "🚀", "id": "5429089836126482766", "name": "Rocket"}, "BYBIT": {"char": "📈", "id": "5431361212401098715", "name": "Bybit"}, "BINANCE": {"char": "💱", "id": "5429438106434575354", "name": "Binance"}, "MELBET": {"char": "🌟", "id": "5429331891893346811", "name": "Melbet"}, "SNAPCHAT": {"char": "👻", "id": "5429266878973386999", "name": "Snapchat"}, "UBER": {"char": "🚗", "id": "5298715455316303708", "name": "Uber"}, "PAYPAL": {"char": "💵", "id": "5776103539872896061", "name": "PayPal"}, "DISCORD": {"char": "🎬", "id": "5429439429284501846", "name": "Discord"}, "AMAZON": {"char": "🌟", "id": "5429619392709172872", "name": "Amazon"}, "VIBER": {"char": "💜", "id": "5429119175048079338", "name": "Viber"}, "LINKEDIN": {"char": "💼", "id": "5431464970221034831", "name": "Linkedin"}, "LINE": {"char": "🔒", "id": "5429143334239115731", "name": "Line"}, "WECHAT": {"char": "🌟", "id": "5782757599560602950", "name": "Wechat"}, "TWITTER": {"char": "🐦", "id": "5429293301612195302", "name": "Twitter"}, "REDDIT": {"char": "👽", "id": "4992421103847604984", "name": "Reddit"}, "PINTEREST": {"char": "📌", "id": "5346103513120258857", "name": "Pinterest"}, "TWITCH": {"char": "🎮", "id": "5233333563306301418", "name": "Twitch"}, "ZOOM": {"char": "📹", "id": "5881799193219043268", "name": "Zoom"}, "SIGNAL": {"char": "💬", "id": "5293998404404272267", "name": "Signal"}, "SLACK": {"char": "💻", "id": "4994972469040251302", "name": "Slack"}, "SKYPE": {"char": "☎️", "id": "4992613535562334989", "name": "Skype"}, "NETFLIX": {"char": "🎥", "id": "5429313913160244997", "name": "Netflix"}, "SPOTIFY": {"char": "🎵", "id": "5429618572370417995", "name": "Spotify"}, "AMAZON PRIME": {"char": "📺", "id": "6111801057061374810", "name": "Amazon Prime"}, "HOICHOI": {"char": "🍿", "id": "6104822598493801746", "name": "Hoichoi"}, "DARAZ": {"char": "📦", "id": "5336879280578138635", "name": "Daraz"}, "FOODPANDA": {"char": "🐼", "id": "5336879280578138635", "name": "Foodpanda"}, "PATHAO": {"char": "🛵", "id": "5336879280578138635", "name": "Pathao"}, "ALIEXPRESS": {"char": "🛒", "id": "5429513809528137281", "name": "AliExpress"}, "SHOPEE": {"char": "🛍️", "id": "5336879280578138635", "name": "Shopee"}, "PAYONEER": {"char": "💳", "id": "5336879280578138635", "name": "Payoneer"}, "WISE": {"char": "🦉", "id": "5336879280578138635", "name": "Wise"}, "CHATGPT": {"char": "🤖", "id": "5429503209548847635", "name": "ChatGPT"}, "NOTION": {"char": "📓", "id": "5336879280578138635", "name": "Notion"}, "GITHUB": {"char": "🐙", "id": "5417836094098007862", "name": "GitHub"}, "CANVA": {"char": "🖌️", "id": "5111661409008092227", "name": "Canva"}, "FIGMA": {"char": "🎨", "id": "5336879280578138635", "name": "Figma"}, "UPWORK": {"char": "💼", "id": "5336879280578138635", "name": "Upwork"}, "FIVERR": {"char": "🟢", "id": "5336879280578138635", "name": "Fiverr"}, "YAHOO": {"char": "🌐", "id": "5336879280578138635", "name": "Yahoo"}, "DROPBOX": {"char": "☁️", "id": "5336879280578138635", "name": "Dropbox"}, "COURSERA": {"char": "📚", "id": "5336879280578138635", "name": "Coursera"}, "DUOLINGO": {"char": "🗣️", "id": "5336879280578138635", "name": "Duolingo"}, "HSBC": {"char": "💄", "id": "5402185559688912571", "name": "Hsbc"}, "1XBET": {"char": "👌", "id": "6210530664295434942", "name": "1Xbet"}}
EMOJI_SEED_FLAGS = {"93": {"char": "🇦🇫", "iso": "AF", "name": "Afghanistan", "id": "5291937511591925566"}, "355": {"char": "🇦🇱", "iso": "AL", "name": "Albania", "id": "5294202819077756005"}, "213": {"char": "🇩🇿", "iso": "DZ", "name": "Algeria", "id": "5294048127240655242"}, "376": {"char": "🇦🇩", "iso": "AD", "name": "Andorra", "id": "5294215205763434181"}, "244": {"char": "🇦🇴", "iso": "AO", "name": "Angola", "id": "5294516785482062829"}, "54": {"char": "🇦🇷", "iso": "AR", "name": "Argentina", "id": "5292208210495689627"}, "374": {"char": "🇦🇲", "iso": "AM", "name": "Armenia", "id": "5291978717508164018"}, "297": {"char": "🇦🇼", "iso": "AW", "name": "Aruba", "id": "5294007002928798927"}, "61": {"char": "🇦🇺", "iso": "AU", "name": "Australia", "id": "5294444247779399477"}, "43": {"char": "🇦🇹", "iso": "AT", "name": "Austria", "id": "5291975174160145850"}, "994": {"char": "🇦🇿", "iso": "AZ", "name": "Azerbaijan", "id": "5294323533428579078"}, "973": {"char": "🇧🇭", "iso": "BH", "name": "Bahrain", "id": "5294108398516720753"}, "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5291824687096027834"}, "375": {"char": "🇧🇾", "iso": "BY", "name": "Belarus", "id": "5294134426018536120"}, "32": {"char": "🇧🇪", "iso": "BE", "name": "Belgium", "id": "5291774466043435275"}, "501": {"char": "🇧🇿", "iso": "BZ", "name": "Belize", "id": "5294171848068584842"}, "229": {"char": "🇧🇯", "iso": "BJ", "name": "Benin", "id": "5293984969746566866"}, "975": {"char": "🇧🇹", "iso": "BT", "name": "Bhutan", "id": "5294121983498277263"}, "591": {"char": "🇧🇴", "iso": "BO", "name": "Bolivia", "id": "5294201479047957700"}, "267": {"char": "🇧🇼", "iso": "BW", "name": "Botswana", "id": "5294026179957772585"}, "55": {"char": "🇧🇷", "iso": "BR", "name": "Brazil", "id": "5291892229751723900"}, "673": {"char": "🇧🇳", "iso": "BN", "name": "Brunei", "id": "5292098293692650297"}, "359": {"char": "🇧🇬", "iso": "BG", "name": "Bulgaria", "id": "5294308947719640437"}, "226": {"char": "🇧🇫", "iso": "BF", "name": "Burkina Faso", "id": "5294153164960848949"}, "257": {"char": "🇧🇮", "iso": "BI", "name": "Burundi", "id": "5294051631933967760"}, "855": {"char": "🇰🇭", "iso": "KH", "name": "Cambodia", "id": "5294225191562400452"}, "237": {"char": "🇨🇲", "iso": "CM", "name": "Cameroon", "id": "5291997306126626950"}, "238": {"char": "🇨🇻", "iso": "CV", "name": "Cape Verde", "id": "5292203503211535593"}, "236": {"char": "🇨🇫", "iso": "CF", "name": "Central African Republic", "id": "5294210571493724819"}, "235": {"char": "🇹🇩", "iso": "TD", "name": "Chad", "id": "5291780728105753403"}, "56": {"char": "🇨🇱", "iso": "CL", "name": "Chile", "id": "5294231037012888049"}, "86": {"char": "🇨🇳", "iso": "CN", "name": "China", "id": "5294068833277990704"}, "57": {"char": "🇨🇴", "iso": "CO", "name": "Colombia", "id": "5294010206974397371"}, "269": {"char": "🇰🇲", "iso": "KM", "name": "Comoros", "id": "5294351381996521508"}, "242": {"char": "🇨🇬", "iso": "CG", "name": "Congo", "id": "5294035229453865597"}, "682": {"char": "🇨🇰", "iso": "CK", "name": "Cook Islands", "id": "5292098684534675100"}, "506": {"char": "🇨🇷", "iso": "CR", "name": "Costa Rica", "id": "5292063805105263554"}, "385": {"char": "🇭🇷", "iso": "HR", "name": "Croatia", "id": "5291999676948569127"}, "53": {"char": "🇨🇺", "iso": "CU", "name": "Cuba", "id": "5291963947115631526"}, "357": {"char": "🇨🇾", "iso": "CY", "name": "Cyprus", "id": "5294062721539526918"}, "420": {"char": "🇨🇿", "iso": "CZ", "name": "Czechia", "id": "5294242852467923382"}, "225": {"char": "🇨🇮", "iso": "CI", "name": "Côte d'Ivoire (Ivory Coast)", "id": "5293991322003200135"}, "45": {"char": "🇩🇰", "iso": "DK", "name": "Denmark", "id": "5294531860817268837"}, "253": {"char": "🇩🇯", "iso": "DJ", "name": "Djibouti", "id": "5294127214768468283"}, "593": {"char": "🇪🇨", "iso": "EC", "name": "Ecuador", "id": "5292083733753517221"}, "20": {"char": "🇪🇬", "iso": "EG", "name": "Egypt", "id": "5293992082212409502"}, "503": {"char": "🇸🇻", "iso": "SV", "name": "El Salvador", "id": "5294337307388695687"}, "240": {"char": "🇬🇶", "iso": "GQ", "name": "Equatorial Guinea", "id": "5292170045416297012"}, "291": {"char": "🇪🇷", "iso": "ER", "name": "Eritrea", "id": "5291922054004625949"}, "372": {"char": "🇪🇪", "iso": "EE", "name": "Estonia", "id": "5291951143818123103"}, "268": {"char": "🇸🇿", "iso": "SZ", "name": "Eswatini (Swaziland)", "id": "5294312482477724867"}, "251": {"char": "🇪🇹", "iso": "ET", "name": "Ethiopia", "id": "5292245976143124155"}, "33": {"char": "🇫🇷", "iso": "FR", "name": "France", "id": "5291817660529533837"}, "241": {"char": "🇬🇦", "iso": "GA", "name": "Gabon", "id": "5294321325815389139"}, "220": {"char": "🇬🇲", "iso": "GM", "name": "Gambia", "id": "5294399820637688352"}, "995": {"char": "🇬🇪", "iso": "GE", "name": "Georgia", "id": "5294349389131697267"}, "49": {"char": "🇩🇪", "iso": "DE", "name": "Germany", "id": "5292013274815028523"}, "233": {"char": "🇬🇭", "iso": "GH", "name": "Ghana", "id": "5294347396266873249"}, "350": {"char": "🇬🇮", "iso": "GI", "name": "Gibraltar", "id": "5292055799286224027"}, "30": {"char": "🇬🇷", "iso": "GR", "name": "Greece", "id": "5291948395039054764"}, "299": {"char": "🇬🇱", "iso": "GL", "name": "Greenland", "id": "5292014752283774878"}, "502": {"char": "🇬🇹", "iso": "GT", "name": "Guatemala", "id": "5294336633078831209"}, "224": {"char": "🇬🇳", "iso": "GN", "name": "Guinea", "id": "5291892096607739008"}, "245": {"char": "🇬🇼", "iso": "GW", "name": "Guinea-Bissau", "id": "5294409819321550432"}, "592": {"char": "🇬🇾", "iso": "GY", "name": "Guyana", "id": "5292062692708736193"}, "509": {"char": "🇭🇹", "iso": "HT", "name": "Haiti", "id": "5292045130587462814"}, "504": {"char": "🇭🇳", "iso": "HN", "name": "Honduras", "id": "5291901034434682297"}, "852": {"char": "🇭🇰", "iso": "HK", "name": "Hong Kong", "id": "5292166459118606932"}, "36": {"char": "🇭🇺", "iso": "HU", "name": "Hungary", "id": "5294229581018975260"}, "354": {"char": "🇮🇸", "iso": "IS", "name": "Iceland", "id": "5294354358408859664"}, "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5291933173674957761"}, "62": {"char": "🇮🇩", "iso": "ID", "name": "Indonesia", "id": "5433884376838454074"}, "98": {"char": "🇮🇷", "iso": "IR", "name": "Iran, Islamic Republic Of", "id": "5294220170745630736"}, "964": {"char": "🇮🇶", "iso": "IQ", "name": "Iraq", "id": "5294325010897327367"}, "353": {"char": "🇮🇪", "iso": "IE", "name": "Ireland", "id": "5294471971793293647"}, "972": {"char": "🇮🇱", "iso": "IL", "name": "Israel", "id": "5294069056616289553"}, "39": {"char": "🇮🇹", "iso": "IT", "name": "Italy", "id": "5291826830284709120"}, "81": {"char": "🇯🇵", "iso": "JP", "name": "Japan", "id": "5291799063321139445"}, "962": {"char": "🇯🇴", "iso": "JO", "name": "Jordan", "id": "5291988613112814801"}, "254": {"char": "🇰🇪", "iso": "KE", "name": "Kenya", "id": "5292111852904416801"}, "686": {"char": "🇰🇮", "iso": "KI", "name": "Kiribati", "id": "5294538934628405146"}, "850": {"char": "🇰🇵", "iso": "KP", "name": "Korea, Democratic People's Republic of", "id": "5294193812531333564"}, "965": {"char": "🇰🇼", "iso": "KW", "name": "Kuwait", "id": "5292066437920218075"}, "996": {"char": "🇰🇬", "iso": "KG", "name": "Kyrgyzstan", "id": "5292091954320922577"}, "856": {"char": "🇱🇦", "iso": "LA", "name": "Lao People's Democratic Republic", "id": "5291981530711746037"}, "371": {"char": "🇱🇻", "iso": "LV", "name": "Latvia", "id": "5292236016113966127"}, "961": {"char": "🇱🇧", "iso": "LB", "name": "Lebanon", "id": "5294193108156699621"}, "266": {"char": "🇱🇸", "iso": "LS", "name": "Lesotho", "id": "5292040693886247604"}, "231": {"char": "🇱🇷", "iso": "LR", "name": "Liberia", "id": "5291793810576137439"}, "218": {"char": "🇱🇾", "iso": "LY", "name": "Libya", "id": "5291858711826946840"}, "423": {"char": "🇱🇮", "iso": "LI", "name": "Liechtenstein", "id": "5292048742654957785"}, "370": {"char": "🇱🇹", "iso": "LT", "name": "Lithuania", "id": "5294343084119708700"}, "352": {"char": "🇱🇺", "iso": "LU", "name": "Luxembourg", "id": "5294423709245787718"}, "261": {"char": "🇲🇬", "iso": "MG", "name": "Madagascar", "id": "5291991568050312348"}, "265": {"char": "🇲🇼", "iso": "MW", "name": "Malawi", "id": "5294241881805312589"}, "60": {"char": "🇲🇾", "iso": "MY", "name": "Malaysia", "id": "5291858351049696702"}, "960": {"char": "🇲🇻", "iso": "MV", "name": "Maldives", "id": "5292004203844097218"}, "223": {"char": "🇲🇱", "iso": "ML", "name": "Mali", "id": "5292086972158858331"}, "356": {"char": "🇲🇹", "iso": "MT", "name": "Malta", "id": "5294532213004588353"}, "692": {"char": "🇲🇭", "iso": "MH", "name": "Marshall Islands", "id": "5294180730060954484"}, "222": {"char": "🇲🇷", "iso": "MR", "name": "Mauritania", "id": "5294429743674840973"}, "230": {"char": "🇲🇺", "iso": "MU", "name": "Mauritius", "id": "5294127824653797277"}, "52": {"char": "🇲🇽", "iso": "MX", "name": "Mexico", "id": "5294535073452809778"}, "691": {"char": "🇫🇲", "iso": "FM", "name": "Micronesia, Federated States of", "id": "5291838156113470124"}, "373": {"char": "🇲🇩", "iso": "MD", "name": "Moldova, Republic of", "id": "5294158486425325375"}, "377": {"char": "🇲🇨", "iso": "MC", "name": "Monaco", "id": "5294378161117614233"}, "976": {"char": "🇲🇳", "iso": "MN", "name": "Mongolia", "id": "5294316532631883496"}, "212": {"char": "🇲🇦", "iso": "MA", "name": "Morocco", "id": "5292108962391414885"}, "258": {"char": "🇲🇿", "iso": "MZ", "name": "Mozambique", "id": "5294086708931874940"}, "95": {"char": "🇲🇲", "iso": "MM", "name": "Myanmar", "id": "5294254478944393569"}, "264": {"char": "🇳🇦", "iso": "NA", "name": "Namibia", "id": "5292021761670404922"}, "674": {"char": "🇳🇷", "iso": "NR", "name": "Nauru", "id": "5294463274484521342"}, "977": {"char": "🇳🇵", "iso": "NP", "name": "Nepal", "id": "5294458756178924088"}, "31": {"char": "🇳🇱", "iso": "NL", "name": "Netherlands", "id": "5291917797692042265"}, "64": {"char": "🇳🇿", "iso": "NZ", "name": "New Zealand", "id": "5294189019347833274"}, "505": {"char": "🇳🇮", "iso": "NI", "name": "Nicaragua", "id": "5294240825243358100"}, "227": {"char": "🇳🇪", "iso": "NE", "name": "Niger", "id": "5291809418487290691"}, "234": {"char": "🇳🇬", "iso": "NG", "name": "Nigeria", "id": "5294456308047563965"}, "683": {"char": "🇳🇺", "iso": "NU", "name": "Niue", "id": "5294471336138134209"}, "47": {"char": "🇳🇴", "iso": "NO", "name": "Norway", "id": "5291761718580502030"}, "968": {"char": "🇴🇲", "iso": "OM", "name": "Oman", "id": "5291813666209946812"}, "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5291825606219029010"}, "970": {"char": "🇵🇸", "iso": "PS", "name": "Palestinian Territory, Occupied", "id": "5294289826525238172"}, "507": {"char": "🇵🇦", "iso": "PA", "name": "Panama", "id": "5291959935616178405"}, "675": {"char": "🇵🇬", "iso": "PG", "name": "Papua New Guinea", "id": "5291917995260533077"}, "595": {"char": "🇵🇾", "iso": "PY", "name": "Paraguay", "id": "5294525611639852679"}, "51": {"char": "🇵🇪", "iso": "PE", "name": "Peru", "id": "5292099427564018941"}, "63": {"char": "🇵🇭", "iso": "PH", "name": "Philippines", "id": "5291798075478661634"}, "48": {"char": "🇵🇱", "iso": "PL", "name": "Poland", "id": "5292190970496963836"}, "351": {"char": "🇵🇹", "iso": "PT", "name": "Portugal", "id": "5294436555492973610"}, "974": {"char": "🇶🇦", "iso": "QA", "name": "Qatar", "id": "5292166360334357676"}, "389": {"char": "🇲🇰", "iso": "MK", "name": "Republic of North Macedonia", "id": "5294023611567332075"}, "40": {"char": "🇷🇴", "iso": "RO", "name": "Romania", "id": "5294107724206856227"}, "250": {"char": "🇷🇼", "iso": "RW", "name": "Rwanda", "id": "5294191265615729158"}, "378": {"char": "🇸🇲", "iso": "SM", "name": "San Marino", "id": "5292147350809106831"}, "239": {"char": "🇸🇹", "iso": "ST", "name": "Sao Tome and Principe", "id": "5292183188016222701"}, "966": {"char": "🇸🇦", "iso": "SA", "name": "Saudi Arabia", "id": "5294163983983463099"}, "221": {"char": "🇸🇳", "iso": "SN", "name": "Senegal", "id": "5292087023698466689"}, "381": {"char": "🇷🇸", "iso": "RS", "name": "Serbia", "id": "5294458584380230360"}, "248": {"char": "🇸🇨", "iso": "SC", "name": "Seychelles", "id": "5291891186074672309"}, "232": {"char": "🇸🇱", "iso": "SL", "name": "Sierra Leone", "id": "5294494314213167952"}, "65": {"char": "🇸🇬", "iso": "SG", "name": "Singapore", "id": "5294451304410663668"}, "421": {"char": "🇸🇰", "iso": "SK", "name": "Slovakia", "id": "5294538440707166931"}, "386": {"char": "🇸🇮", "iso": "SI", "name": "Slovenia", "id": "5294279359689938006"}, "677": {"char": "🇸🇧", "iso": "SB", "name": "Solomon Islands", "id": "5294283890880433237"}, "252": {"char": "🇸🇴", "iso": "SO", "name": "Somalia", "id": "5294058817414255960"}, "27": {"char": "🇿🇦", "iso": "ZA", "name": "South Africa", "id": "5294325281480266304"}, "82": {"char": "🇰🇷", "iso": "KR", "name": "South Korea", "id": "5294408281723262763"}, "211": {"char": "🇸🇸", "iso": "SS", "name": "South Sudan", "id": "5224618146949773268"}, "34": {"char": "🇪🇸", "iso": "ES", "name": "Spain", "id": "5294513087515216901"}, "94": {"char": "🇱🇰", "iso": "LK", "name": "Sri Lanka", "id": "5292102670264328257"}, "249": {"char": "🇸🇩", "iso": "SD", "name": "Sudan", "id": "5294177148058228060"}, "597": {"char": "🇸🇷", "iso": "SR", "name": "Suriname", "id": "5294396668131692138"}, "46": {"char": "🇸🇪", "iso": "SE", "name": "Sweden", "id": "5291737091238026321"}, "41": {"char": "🇨🇭", "iso": "CH", "name": "Switzerland", "id": "5291791748991835084"}, "963": {"char": "🇸🇾", "iso": "SY", "name": "Syrian Arab Republic", "id": "5294013428199869487"}, "886": {"char": "🇹🇼", "iso": "TW", "name": "Taiwan", "id": "5294095745543069603"}, "992": {"char": "🇹🇯", "iso": "TJ", "name": "Tajikistan", "id": "5294120269806328883"}, "255": {"char": "🇹🇿", "iso": "TZ", "name": "Tanzania, United Republic of", "id": "5292146096678658977"}, "66": {"char": "🇹🇭", "iso": "TH", "name": "Thailand", "id": "5293994384314882755"}, "228": {"char": "🇹🇬", "iso": "TG", "name": "Togo", "id": "5294097669688415562"}, "676": {"char": "🇹🇴", "iso": "TO", "name": "Tonga", "id": "5294283689016973348"}, "216": {"char": "🇹🇳", "iso": "TN", "name": "Tunisia", "id": "5294484680601521871"}, "90": {"char": "🇹🇷", "iso": "TR", "name": "Turkey", "id": "5293993400767367408"}, "993": {"char": "🇹🇲", "iso": "TM", "name": "Turkmenistan", "id": "5294098958178603764"}, "256": {"char": "🇺🇬", "iso": "UG", "name": "Uganda", "id": "5294192317882716626"}, "380": {"char": "🇺🇦", "iso": "UA", "name": "Ukraine", "id": "5294263837678131580"}, "971": {"char": "🇦🇪", "iso": "AE", "name": "United Arab Emirates", "id": "5294314831824835370"}, "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5294244076533600593"}, "598": {"char": "🇺🇾", "iso": "UY", "name": "Uruguay", "id": "5291928449210932974"}, "998": {"char": "🇺🇿", "iso": "UZ", "name": "Uzbekistan", "id": "5294217645304864345"}, "678": {"char": "🇻🇺", "iso": "VU", "name": "Vanuatu", "id": "5294448585696368047"}, "58": {"char": "🇻🇪", "iso": "VE", "name": "Venezuela", "id": "5294476442854247878"}, "84": {"char": "🇻🇳", "iso": "VN", "name": "Vietnam", "id": "5294235963340379688"}, "967": {"char": "🇾🇪", "iso": "YE", "name": "Yemen", "id": "5294058972033076492"}, "260": {"char": "🇿🇲", "iso": "ZM", "name": "Zambia", "id": "5294100109229838880"}, "263": {"char": "🇿🇼", "iso": "ZW", "name": "Zimbabwe", "id": "5294422158762592930"}, "7": {"char": "🇷🇺", "iso": "RU", "name": "Russian Federation", "id": "5294335323113807278"}, "76": {"char": "🇰🇿", "iso": "KZ", "name": "Kazakhstan", "id": "5294227175837290463"}, "77": {"char": "🇰🇿", "iso": "KZ", "name": "Kazakhstan", "id": "5294227175837290463"}, "358": {"char": "🇫🇮", "iso": "FI", "name": "Finland", "id": "5294049961191690629"}, "35818": {"char": "🇦🇽", "iso": "AX", "name": "Aland Islands", "id": "5294077418917616055"}, "1684": {"char": "🇦🇸", "iso": "AS", "name": "American Samoa", "id": "5291994273879709721"}, "1264": {"char": "🇦🇮", "iso": "AI", "name": "Anguilla", "id": "5292186323342350940"}, "1268": {"char": "🇦🇬", "iso": "AG", "name": "Antigua and Barbuda", "id": "5294005972136647964"}, "1242": {"char": "🇧🇸", "iso": "BS", "name": "Bahamas", "id": "5294031587321600012"}, "1246": {"char": "🇧🇧", "iso": "BB", "name": "Barbados", "id": "5294526187165471742"}, "1767": {"char": "🇩🇲", "iso": "DM", "name": "Dominica", "id": "5294485513825178032"}, "1809": {"char": "🇩🇴", "iso": "DO", "name": "Dominican Republic", "id": "5294522197140857947"}, "1829": {"char": "🇩🇴", "iso": "DO", "name": "Dominican Republic", "id": "5294522197140857947"}, "1849": {"char": "🇩🇴", "iso": "DO", "name": "Dominican Republic", "id": "5294522197140857947"}, "1876": {"char": "🇯🇲", "iso": "JM", "name": "Jamaica", "id": "5294505107465982830"}, "1787": {"char": "🇵🇷", "iso": "PR", "name": "Puerto Rico", "id": "5292121516580820347"}, "1939": {"char": "🇵🇷", "iso": "PR", "name": "Puerto Rico", "id": "5292121516580820347"}, "1868": {"char": "🇹🇹", "iso": "TT", "name": "Trinidad and Tobago", "id": "5294362935458548705"}, "1649": {"char": "🇹🇨", "iso": "TC", "name": "Turks and Caicos Islands", "id": "5294320866253884749"}, "1340": {"char": "🇻🇮", "iso": "VI", "name": "US Virgin Islands", "id": "5294228039125718124"}, "1204": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1226": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1236": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1249": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1250": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1263": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1289": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1306": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1343": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1354": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1365": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1367": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1368": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1382": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1403": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1416": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1418": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1431": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1437": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1438": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1450": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1468": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1474": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1506": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1514": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1519": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1548": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1579": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1581": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1584": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1587": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1604": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1613": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1639": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1647": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1672": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1683": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1705": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1709": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1742": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1778": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1780": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1782": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1807": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1819": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1825": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1867": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1873": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1902": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "1905": {"char": "🇨🇦", "iso": "CA", "name": "Canada", "id": "5292290347450259214"}, "441534": {"char": "🇯🇪", "iso": "JE", "name": "Jersey", "id": "5291950280529697493"}, "441624": {"char": "🇮🇲", "iso": "IM", "name": "Isle of Man", "id": "5294318478252070646"}}

# ==========================================
# Fixed service emojis (always win; txt upload updates every OTHER service)
# ==========================================
FIXED_APP_EMOJIS = {
    "TELEGRAM":  {"char": "✈️", "id": "5271801931814165886", "name": "Telegram"},
    "INSTAGRAM": {"char": "📸", "id": "5269682734820777950", "name": "Instagram"},
    "YOUTUBE":   {"char": "▶️", "id": "5269371036159203113", "name": "YouTube"},
    "FACEBOOK":  {"char": "📘", "id": "5269427536453984598", "name": "Facebook"},
    "TIKTOK":    {"char": "🎵", "id": "5271527792641595125", "name": "Tiktok"},
    "TWITTER":   {"char": "🐦", "id": "5269500885905468781", "name": "Twitter"},
    "WHATSAPP":  {"char": "💬", "id": "5271536803482981220", "name": "WhatsApp"},
}

def apply_fixed_app_emojis():
    try:
        apps = bot_settings.setdefault("premium_apps", {})
        for k, v in FIXED_APP_EMOJIS.items():
            apps[k] = dict(v)
    except Exception as e:
        print(f"fixed emoji error: {e}")

def apply_emoji_seed():
    try:
        if bot_settings.get("emoji_seed_version") == EMOJI_SEED_VERSION:
            return
        bot_settings.setdefault("premium_apps", {})
        bot_settings.setdefault("premium_flags", {})
        for _k, _v in EMOJI_SEED_APPS.items():
            bot_settings["premium_apps"].setdefault(_k, _v)   # keep admin-uploaded emojis
        bot_settings["premium_flags"].update(EMOJI_SEED_FLAGS)
        # fix old bad entries left by earlier uploads (Wales over UK, KZ over RU)
        uk = bot_settings["premium_flags"].get("44", {})
        if str(uk.get("name", "")).lower() == "wales":
            bot_settings["premium_flags"]["44"] = {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"}
        bot_settings["emoji_seed_version"] = EMOJI_SEED_VERSION
        save_local_db()
        print(f"✅ Emoji seed applied: {len(EMOJI_SEED_APPS)} apps, {len(EMOJI_SEED_FLAGS)} flags")
    except Exception as e:
        print(f"❌ Emoji seed error: {e}")

apply_emoji_seed()
apply_fixed_app_emojis()

user_states = {}
temp_data = {}
user_cooldowns = {}

# ==========================================
# Telegram API & Helpers
# ==========================================
tg_session = requests.Session() # 🌟 Keep-Alive Connection (Makes bot 10x faster)

def api_call(method, payload=None):
    url = f"{BASE_URL}/{method}"
    try:
        # 🌟 Added timeout to prevent hanging!
        res = tg_session.post(url, json=payload, timeout=15)
        return res.json()
    except Exception as e:
        return {}

def _button_cache_key(button_name):
    return str(button_name or "").strip().casefold()

def _button_config_doc_id(button_name):
    safe_name = re.sub(r"[^a-z0-9]+", "_", _button_cache_key(button_name)).strip("_")
    return safe_name or "unnamed_button"

BUTTON_LABEL_REVERSE = {}   # new label (casefold) -> original button text

def rebuild_button_label_map():
    BUTTON_LABEL_REVERSE.clear()
    for _cfg in BUTTON_CACHE.values():
        _label = str(_cfg.get("label") or "").strip()
        _orig = str(_cfg.get("btn_name") or "").strip()
        if _label and _orig:
            BUTTON_LABEL_REVERSE[_label.casefold()] = _orig

def load_button_cache():
    """Load saved button styles and custom emoji IDs from Firestore."""
    BUTTON_CACHE.clear()
    if not db:
        return
    try:
        for doc in db.collection("button_config").stream():
            config = doc.to_dict() or {}
            button_name = config.get("btn_name") or doc.id
            BUTTON_CACHE[_button_cache_key(button_name)] = {
                "btn_name": str(button_name),
                "style": config.get("style"),
                "icon_custom_emoji_id": config.get("icon_custom_emoji_id"),
                "layout": config.get("layout"),
                "label": config.get("label"),
            }
        rebuild_button_label_map()
        print(f"✅ Button config cache loaded: {len(BUTTON_CACHE)}")
    except Exception as e:
        print(f"⚠️ Button config cache error: {e}")

def save_button_config(button_name, style=None, icon_custom_emoji_id=None, layout=None, label=None):
    """Persist one button's style/emoji and update the in-memory cache."""
    clean_name = str(button_name or "").strip()
    if not clean_name:
        return False

    key = _button_cache_key(clean_name)
    current = BUTTON_CACHE.get(key, {}).copy()
    current["btn_name"] = clean_name
    if style is not None:
        current["style"] = style
    if icon_custom_emoji_id is not None:
        current["icon_custom_emoji_id"] = icon_custom_emoji_id
    if layout is not None:
        current["layout"] = layout
    if label is not None:
        current["label"] = str(label).strip()   # "" = back to the original name
    BUTTON_CACHE[key] = current
    rebuild_button_label_map()

    if db:
        try:
            db.collection("button_config").document(_button_config_doc_id(clean_name)).set(
                current,
                merge=True,
            )
        except Exception:
            return False
    return True

def get_kb_btn(button_name, **kwargs):
    """Build a button and apply any saved style/emoji configuration."""
    button = {"text": str(button_name)}
    button.update(kwargs)
    return _apply_button_config(button)

def _apply_button_config(button):
    if not isinstance(button, dict) or "text" not in button:
        return button

    config = BUTTON_CACHE.get(_button_cache_key(button.get("text")))
    if not config:
        return button

    style = config.get("style")
    if style == "normal":
        button.pop("style", None)
    elif style:
        button["style"] = style

    emoji_id = config.get("icon_custom_emoji_id")
    if emoji_id:
        button["icon_custom_emoji_id"] = str(emoji_id)
    return button

def apply_button_config_to_markup(reply_markup):
    """Apply button_config to every inline/reply keyboard button."""
    if not reply_markup:
        return reply_markup

    markup = copy.deepcopy(reply_markup)
    for keyboard_key in ("inline_keyboard", "keyboard"):
        rows = markup.get(keyboard_key) if isinstance(markup, dict) else None
        if not isinstance(rows, list):
            continue
        normalized_rows = []
        side_row = []
        for row in rows:
            if isinstance(row, list):
                for index, button in enumerate(row):
                    if isinstance(button, dict):
                        row[index] = _apply_button_config(button)

                configured_layouts = [
                    BUTTON_CACHE.get(_button_cache_key(button.get("text")), {}).get("layout")
                    for button in row
                    if isinstance(button, dict)
                ]
                if len(row) > 1 and any(configured_layouts):
                    row_group = []
                    for button in row:
                        config = BUTTON_CACHE.get(_button_cache_key(button.get("text")), {})
                        layout = config.get("layout")
                        if layout == "single":
                            if row_group:
                                normalized_rows.append(row_group)
                                row_group = []
                            normalized_rows.append([button])
                        elif layout == "side":
                            row_group.append(button)
                            if len(row_group) == 2:
                                normalized_rows.append(row_group)
                                row_group = []
                        else:
                            if row_group:
                                normalized_rows.append(row_group)
                                row_group = []
                            normalized_rows.append([button])
                    if row_group:
                        normalized_rows.append(row_group)
                    continue

                # Only reshape single-button rows that were explicitly
                # configured as Side. Existing unconfigured keyboards stay
                # exactly as they were.
                if len(row) == 1 and isinstance(row[0], dict):
                    config = BUTTON_CACHE.get(_button_cache_key(row[0].get("text")))
                    layout = config.get("layout") if config else None
                    if layout == "side":
                        side_row.append(row[0])
                        if len(side_row) == 2:
                            normalized_rows.append(side_row)
                            side_row = []
                        continue
                    if side_row:
                        normalized_rows.append(side_row)
                        side_row = []
                normalized_rows.append(row)
            else:
                if side_row:
                    normalized_rows.append(side_row)
                    side_row = []
                normalized_rows.append(row)
        if side_row:
            normalized_rows.append(side_row)
        markup[keyboard_key] = normalized_rows
    # Final pass: show the admin's custom button names
    if isinstance(markup, dict):
        for keyboard_key in ("inline_keyboard", "keyboard"):
            for row in (markup.get(keyboard_key) or []):
                if not isinstance(row, list):
                    continue
                for button in row:
                    if isinstance(button, dict) and button.get("text"):
                        label = BUTTON_CACHE.get(_button_cache_key(button["text"]), {}).get("label")
                        if label:
                            button["text"] = label
    return markup

load_button_cache()

def _heal_custom_emoji_call(method, payload):
    """Call Telegram; if it rejects a custom emoji (DOCUMENT_INVALID) strip only the bad ones and retry,
    then fall back to normal emoji. Keeps premium emoji whenever Telegram accepts them."""
    res = api_call(method, payload)
    if not isinstance(res, dict) or res.get("ok") or res.get("error_code") != 400:
        return res
    desc = str(res.get("description", ""))
    if "DOCUMENT_INVALID" not in desc and "custom emoji" not in desc.lower() and "EMOJI" not in desc.upper():
        return res
    text = str(payload.get("text", ""))
    markup = payload.get("reply_markup")
    rows = markup.get("inline_keyboard") if isinstance(markup, dict) else None
    ids = set(re.findall(r'emoji-id="(\d+)"', text))
    for row in rows or []:
        for btn in row:
            if isinstance(btn, dict) and btn.get("icon_custom_emoji_id"):
                ids.add(str(btn["icon_custom_emoji_id"]))
    if not ids:
        return res
    attempts = []
    try:
        bad = find_invalid_custom_emoji(ids)
    except Exception:
        bad = set()
    if bad:
        attempts.append(("invalid ids removed", _strip_custom_emoji_text(text, bad), _strip_kb_icons(rows, bad) if rows else None))
    attempts.append(("text emoji removed", _strip_custom_emoji_text(text), rows))
    attempts.append(("all custom emoji removed", _strip_custom_emoji_text(text), _strip_kb_icons(rows) if rows else None))
    for name, t, r_rows in attempts:
        p = dict(payload)
        p["text"] = t
        if rows is not None:
            p["reply_markup"] = {"inline_keyboard": r_rows}
        res2 = api_call(method, p)
        if isinstance(res2, dict) and res2.get("ok"):
            print(f"[EMOJI] {method} sent after fallback '{name}' (bad ids: {sorted(bad) or 'unknown'}; ids in message: {sorted(ids)})")
            return res2
    return res

def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = apply_button_config_to_markup(reply_markup)
    return _heal_custom_emoji_call("sendMessage", payload)

def get_admin_recipient_ids():
    """Return unique admin recipients for operational notifications."""
    recipients = []
    for admin_id in bot_settings.get("admins", []) + [OWNER_ID]:
        try:
            admin_id = int(admin_id)
            if admin_id not in recipients:
                recipients.append(admin_id)
        except (TypeError, ValueError):
            continue
    return recipients

def user_pending_withdrawal(user_id):
    """(req_id, req_data) of this user's withdrawal that is still waiting for admin Approve/Reject, else (None, None).
    A request leaves pending_withdrawals as soon as the admin approves or rejects it."""
    uid = str(user_id)
    for _rid, _rd in list(pending_withdrawals.items()):
        if isinstance(_rd, dict) and str(_rd.get("user_id")) == uid and str(_rd.get("status", "pending")).lower() == "pending":
            return _rid, _rd
    return None, None

def pending_withdrawal_block_text(req_id, req_data):
    return (f"{PEM['warn']} <b>You already have a pending withdrawal request.</b>\n\n"
            f"🆔 <b>Request:</b> <code>{req_id}</code>\n"
            f"💰 <b>Amount:</b> {req_data.get('amount', 0)} BDT\n"
            f"💳 <b>Method:</b> {html.escape(str(req_data.get('method', '')))}\n\n"
            "⏳ নতুন Withdrawal দিতে পারবেন Admin এই Request Approve বা Reject করার পর।")

def notify_admins_of_withdrawal(req_id, req_data):
    """Notify every configured admin, plus the optional withdrawal group."""
    user_id = req_data.get("user_id")
    full_name = html.escape(str(req_data.get("full_name", user_id)))
    amount = req_data.get("amount", 0)
    method = html.escape(str(req_data.get("method", "")))
    number = html.escape(str(req_data.get("number", "")))
    admin_msg = (
        "🔔 <b>NEW PENDING WITHDRAWAL</b>\n\n"
        f"👤 <b>USER:</b> <a href='tg://user?id={user_id}'>{full_name}</a>\n"
        f"🆔 <b>USER ID:</b> <code>{user_id}</code>\n"
        f"💳 <b>AMOUNT:</b> {amount} BDT\n"
        f"🏦 <b>METHOD:</b> {method}\n"
        f"📱 <b>ACCOUNT:</b> <code>{number}</code>\n\n"
        f"🧾 <b>REQ ID:</b> <code>{req_id}</code>\n"
        "⏳ <b>STATUS:</b> PENDING"
    )
    keyboard = {
        "inline_keyboard": [
            [
                {"text": "APPROVE", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"wapp_{req_id}", "style": "success"},
                {"text": "REJECT", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"wrej_{req_id}", "style": "danger"},
            ],
            [{"text": "OPEN PENDING LIST", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "pending_withdrawals", "style": "primary"}],
        ]
    }
    recipients = get_admin_recipient_ids()
    if bot_settings.get("w_group"):
        try:
            group_id = int(bot_settings["w_group"])
        except (TypeError, ValueError):
            group_id = bot_settings["w_group"]
        if group_id not in recipients:
            recipients.append(group_id)
    for recipient in recipients:
        try:
            result = send_message(recipient, render_body_text(admin_msg), reply_markup=keyboard)
            if not isinstance(result, dict) or not result.get("ok"):
                description = result.get("description", "no response") if isinstance(result, dict) else "no response"
                print(f"[WITHDRAW] notification delivery failed for recipient {recipient}: {description}")
        except Exception as e:
            print(f"[WITHDRAW] notification delivery failed for recipient {recipient}: {e}")

def copy_message(to_chat_id, from_chat_id, message_id, reply_markup=None):
    """Copy a user's message to an admin without exposing the bot token or file IDs."""
    payload = {
        "chat_id": to_chat_id,
        "from_chat_id": from_chat_id,
        "message_id": message_id,
    }
    if reply_markup:
        payload["reply_markup"] = apply_button_config_to_markup(reply_markup)
    return api_call("copyMessage", payload)

def send_photo(chat_id, photo_url_or_file_id, caption="", reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "photo": photo_url_or_file_id, "caption": caption, "parse_mode": parse_mode}
    if reply_markup: payload["reply_markup"] = apply_button_config_to_markup(reply_markup)
    return api_call("sendPhoto", payload)

def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = apply_button_config_to_markup(reply_markup)
    return _heal_custom_emoji_call("editMessageText", payload)

def delete_message(chat_id, message_id):
    return api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

def answer_callback(callback_id, text="", show_alert=False):
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text, "show_alert": show_alert})

def send_document(chat_id, filename, text_content):
    url = f"{BASE_URL}/sendDocument"
    files = {'document': (filename, text_content)}
    data = {'chat_id': chat_id}
    try: requests.post(url, data=data, files=files)
    except: pass

# 🌟 Local User List to completely remove Firebase Read Costs!
all_known_users = set()

def sync_users_list():
    global all_known_users
    try:
        if os.path.exists("users_list.json"):
            with open("users_list.json", "r") as f:
                all_known_users = set(json.load(f))
        if not all_known_users and db:
            for doc in db.collection('users').select([]).stream():
                all_known_users.add(doc.id)
            with open("users_list.json", "w") as f:
                json.dump(list(all_known_users), f)
    except: pass

threading.Thread(target=sync_users_list, daemon=True).start()

def _save_users_list():
    try:
        with open("users_list.json", "w") as f:
            json.dump(list(all_known_users), f)
    except: pass

def register_user_local(uid):
    uid_str = str(uid)
    if uid_str not in all_known_users:
        all_known_users.add(uid_str)
        # 🌟 Non-blocking background save (Prevents lag)
        threading.Thread(target=_save_users_list, daemon=True).start()

def broadcast_copymessage(from_chat_id, msg_id):
    success = 0
    failed = 0
    users = list(all_known_users)
    
    # 🌟 Dedicated Connection Pool for Broadcast (Fixes Port Exhaustion & Network Lag)
    b_session = requests.Session()
    url = f"{BASE_URL}/copyMessage"
    
    for user_id in users:
        payload = {"chat_id": user_id, "from_chat_id": from_chat_id, "message_id": msg_id}
        try:
            res = b_session.post(url, json=payload, timeout=5).json()
            if res.get("ok"): success += 1
            else: failed += 1
        except:
            failed += 1
        time.sleep(0.035) # Safe speed (28 msgs/sec) to prevent Telegram Ban
        
    send_message(from_chat_id, render_body_text(f"📢 <b>Broadcast Completed!</b>\n✅ Success: {success}\n❌ Failed: {failed}\n👥 Total Sent: {len(users)}"))

def render_body_text(text):
    if not text: return str(text)
    parts = re.split(r'(<tg-emoji.*?</tg-emoji>)', str(text))
    for i in range(len(parts)):
        if not parts[i].startswith('<tg-emoji'):
            for normal_emj, prem_id in GLOBAL_BODY_EMOJIS.items():
                if normal_emj in parts[i]:
                    parts[i] = parts[i].replace(normal_emj, f'<tg-emoji emoji-id="{prem_id}">{normal_emj}</tg-emoji>')
    return "".join(parts)

def normalize_phone_number(number):
    """Normalize phone values from panels/APIs before owner matching."""
    return re.sub(r"\D", "", str(number or ""))

def phone_numbers_match(left, right):
    """Match exact numbers or their common country-format suffix."""
    left_clean = normalize_phone_number(left)
    right_clean = normalize_phone_number(right)
    if not left_clean or not right_clean:
        return False
    if left_clean == right_clean:
        return True
    return (
        len(left_clean) >= 8
        and len(right_clean) >= 8
        and (left_clean.endswith(right_clean[-8:]) or right_clean.endswith(left_clean[-8:]))
    )

def find_otp_owners(number):
    """Resolve users for panel/API OTPs, including uploaded local stock."""
    owners = []

    def add_owner(owner_id):
        if owner_id is None or str(owner_id) == "":
            return
        if owner_id not in owners:
            owners.append(owner_id)

    # Active sessions are the primary source for currently displayed numbers.
    for uid, session_data in user_active_sessions.items():
        if any(phone_numbers_match(number, active_num) for active_num in session_data.get("nums", [])):
            add_owner(uid)

    # Uploaded numbers may still be present in local stock when sharing is enabled.
    for batch in number_batches.values():
        for number_data in batch.get("numbers", []):
            if phone_numbers_match(number, number_data.get("num")):
                for owner_id in number_data.get("used_by", []):
                    add_owner(owner_id)

    for assigned_numbers in (stex_assigned_numbers, voltx_assigned_numbers, zenex_assigned_numbers, ivas_assigned_numbers):
        for assigned_num, owner_id in assigned_numbers.items():
            if phone_numbers_match(number, assigned_num):
                add_owner(owner_id)

    return owners

# ==========================================
# Animated Custom Emoji Effects
# ==========================================
# These are sent as standalone Telegram messages so Telegram renders them
# as the large animated custom emoji effect, then removed after it plays.
NUMBER_ASSIGN_ANIMATION_ID = "5276032951342088188"
OTP_ANIMATION_ID = "5938418282498362888"
# Shown on the assigned number button after its first OTP is received.
OTP_RECEIVED_NUMBER_EMOJI_ID = "5936067938955039275"

def _animated_emoji_html(emoji_id, fallback="✨"):
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'

def build_otp_group_text(number, prem_app_html, lang_name):
    """OTP group forward format:
    <flag emoji> | <service emoji> <e1>1234<e2>5678<e3> | <chat emoji> <language>
    (used for user OTP forwards only - console forwards keep their own format)"""
    flag_html = get_flag_info_html(number)
    chat_emoji = '<tg-emoji emoji-id="5337302974806922068">💬</tg-emoji>'
    return render_body_text(f"{flag_html} | {prem_app_html} {mask_number(number)} | {chat_emoji} {lang_name}")

# ==========================================
# OTP Group Forward + User Inbox (premium article card design)
# ==========================================
SHOW_BALANCE_IN_INBOX = True   # False করলে ইনবক্সে ব্যালেন্স বাটন দেখাবে না
INBOX_OTP_ANIM_EMOJI_ID = "5800849960316440169"   # ইউজারের ইনবক্সে OTP আসলে অ্যানিমেশন
ANIM_AUTO_DELETE_SECONDS = 3                      # অ্যানিমেশন মেসেজ কত সেকেন্ড পর মুছে যাবে

# Premium custom emoji IDs for OTP article cards (Inbox + Groups).
OTP_ARTICLE_EMOJI = {
    "otp_rcv_left": "6032742198179532882",
    "otp_rcv_right": "5397879236499353888",
    "number": "5789697042645258272",
    "country": "6114021507908767611",
    "code": "5197288647275071607",
    "language": "5769403725898584391",
    "private_rcv": "5447508713181034519",
    "service": "6197006155877716783",
    "rate": "5348469219761626211",
    "batch": "5352721946054268944",
    "capacity": "5429184896637607413",
    "new_number": "5336944168944047463",
    "get_number": "5355208818017999139",
}

def _otp_article_emoji(key, fallback):
    # Admin Panel (System > OTP Template Emoji) থেকে সেট করা emoji আগে; না থাকলে ডিফল্ট
    override = str((bot_settings.get("otp_tpl_emoji", {}) or {}).get(key, "") or "").strip()
    if override.lower() == "none":
        return fallback   # custom emoji বাদ, সাধারণ emoji দেখাবে
    emoji_id = override if override.isdigit() else str(OTP_ARTICLE_EMOJI.get(key, "") or "").strip()
    return f'<tg-emoji emoji-id="{html.escape(emoji_id)}">{fallback}</tg-emoji>' if emoji_id.isdigit() else fallback

# OTP Group / Console / Inbox card-এর যে emoji গুলো admin বদলাতে পারবে: (key, label, fallback emoji)
OTP_TPL_EMOJI_SLOTS = [
    ("otp_rcv_left",  "RCV Left",        "✨"),
    ("otp_rcv_right", "RCV Right",       "✨"),
    ("number",        "NUMBER",          "☎️"),
    ("country",       "COUNTRY",         "🌐"),
    ("code",          "CODE",            "🔑"),
    ("language",      "LANGUAGE",        "🗣"),
    ("rate",          "OTP RATE",        "💰"),
    ("batch",         "UPLOAD",          "📁"),
    ("service",       "SERVICE (no icon)", "📱"),
    ("inbox_anim",    "Inbox Animation", "✨"),
]
OTP_TPL_EMOJI_INFO = {k: (label, fb) for k, label, fb in OTP_TPL_EMOJI_SLOTS}

def get_otp_tpl_emoji_id(key):
    """এই slot-এ এখন কোন emoji id চলছে (admin set করলে সেটা, না হলে default)। 'none' হলে ''।"""
    override = str((bot_settings.get("otp_tpl_emoji", {}) or {}).get(key, "") or "").strip()
    if override.lower() == "none":
        return ""
    if override.isdigit():
        return override
    if key == "inbox_anim":
        return str(INBOX_OTP_ANIM_EMOJI_ID)
    return str(OTP_ARTICLE_EMOJI.get(key, "") or "").strip()

def otp_anim_enabled():
    """Admin Panel > OTP Animation ON/OFF. Default ON."""
    return bool(bot_settings.get("otp_anim_on", True))

def get_inbox_anim_id():
    return get_otp_tpl_emoji_id("inbox_anim")

_LANG_NAMES = {
    "#EN": "English", "#AR": "Arabic", "#BN": "Bengali", "#HI": "Hindi",
    "#RU": "Russian", "#ZH": "Chinese", "#TR": "Turkish", "#ES": "Spanish",
    "#FR": "French", "#DE": "German", "#PT": "Portuguese", "#PA": "Punjabi",
    "#GU": "Gujarati", "#OR": "Odia", "#TA": "Tamil", "#TE": "Telugu",
    "#KN": "Kannada", "#ML": "Malayalam", "#MR": "Marathi", "#UR": "Urdu",
    "#FA": "Persian", "#TH": "Thai", "#JA": "Japanese", "#KO": "Korean",
    "#IT": "Italian", "#NL": "Dutch", "#PL": "Polish", "#VI": "Vietnamese",
    "#ID": "Indonesian", "#MS": "Malay", "#SI": "Sinhala", "#MY": "Burmese",
    "#KM": "Khmer", "#LO": "Lao", "#KA": "Georgian", "#AM": "Amharic",
    "#HE": "Hebrew", "#UK": "Ukrainian", "#VN": "Vietnamese", "#TL": "Filipino",
    "#SV": "Swedish", "#DA": "Danish", "#NO": "Norwegian", "#FI": "Finnish",
    "#CS": "Czech", "#SK": "Slovak", "#HU": "Hungarian", "#RO": "Romanian",
    "#HR": "Croatian", "#BG": "Bulgarian", "#SW": "Swahili", "#AF": "Afrikaans",
    "#EL": "Greek", "#HY": "Armenian", "#BO": "Tibetan",
}

_LANG_NAME_TO_CODE = {name.lower(): key.lstrip("#") for key, name in _LANG_NAMES.items()}
_LANG_NAME_TO_CODE.update({"english": "EN", "unknown": "EN", "filipino": "TL", "tagalog": "TL"})

def _language_short_code(lang):
    """Normalize detected language values to a compact ISO-like short label."""
    raw = str(lang or "EN").strip().lstrip("#").strip()
    if not raw:
        return "EN"
    upper = raw.upper()
    if len(upper) in (2, 3) and upper.isalpha():
        return upper
    return _LANG_NAME_TO_CODE.get(raw.lower(), "EN")

def mask_num_for_group(num):
    """OTP group-এ নম্বর: শুরুর অংশ + RM + শেষ ৪ digit। RM মাঝের ২টা digit-এর জায়গায় বসে।
    যেমন +8801712345678 (13 digit) -> +8801712RM5678  (প্রথম ৭ digit, RM, শেষ ৪ digit)"""
    clean = str(num or "").replace(" ", "")
    prefix = "+" if clean.startswith("+") else ""
    digits = clean[1:] if prefix else clean
    if len(digits) > 6:
        return f"{prefix}{digits[:-6]}RM{digits[-4:]}"
    return clean

def get_country_name(iso):
    """ISO code থেকে দেশের পূর্ণ নাম বের করে।"""
    if not iso:
        return "??"
    try:
        name = get_flag_info_html(str(iso).upper(), return_full_name=True)
        return str(name or str(iso).upper())
    except Exception:
        return str(iso).upper()

def _fmt_reward(amount, country=None):
    """Rate দেখানোর text, যেমন '0.5 Tk'."""
    return f"{fmt_bdt(amount)} Tk"

def apply_btn_cfg(btn, name):
    """Inline বাটন dict-এ admin-এর saved Label/Color/Emoji বসায় (OTP inbox/group card-এর জন্য)।
    কিছু সেট না থাকলে বাটনের নিজস্ব (হার্ডকোডেড) emoji/style-ই থাকে।"""
    try:
        cfg = BUTTON_CACHE.get(_button_cache_key(name)) or {}
        if cfg.get("label") and str(name) not in ("Group OTP", "Inbox OTP"):
            btn["text"] = cfg["label"]
        style = cfg.get("style")
        if style:
            if style == "normal":
                btn.pop("style", None)
            else:
                btn["style"] = style
        icon = cfg.get("icon_custom_emoji_id")
        if icon:
            if icon == "none":
                btn.pop("icon_custom_emoji_id", None)
            else:
                btn["icon_custom_emoji_id"] = icon
    except Exception:
        pass
    return btn

def _find_batch_for_number(display_num):
    """Uploaded batch (stock-এ থাকলে) বা assigned-number context খুঁজে দেয়।"""
    digits = normalize_phone_number(display_num)
    if len(digits) < 6:
        return None
    try:
        for batch in list(number_batches.values()):
            if not isinstance(batch, dict):
                continue
            for item in batch.get("numbers", []):
                if isinstance(item, dict) and normalize_phone_number(item.get("num")) == digits:
                    return batch
        for session in list(user_active_sessions.values()):
            if not isinstance(session, dict):
                continue
            contexts = session.get("number_rate_context", {})
            if isinstance(contexts, dict) and isinstance(contexts.get(digits), dict):
                return contexts[digits]
    except Exception:
        pass
    return None

def _batch_file_label(display_num):
    """OTP আসা number-এর upload ফাইল/দেশের লেবেল; না পেলে ''."""
    batch = _find_batch_for_number(display_num)
    if not batch:
        return ""
    label = str(batch.get("country_label") or batch.get("country") or batch.get("filename") or "").strip()
    if label.lower().endswith(".txt"):
        label = label[:-4]
    return label.strip()

def _batch_name_for_number(display_num):
    """OTP আসা number-এর upload নাম; না পেলে ''."""
    batch = _find_batch_for_number(display_num)
    if not batch:
        return ""
    name = str(batch.get("name") or batch.get("filename") or "").strip()
    if name.lower().endswith(".txt"):
        name = name[:-4]
    return name.strip()

def _flash_anim(chat_id, emoji_id, seconds=None):
    """শুধু অ্যানিমেটেড ইমোজি আলাদা মেসেজে নীরবে পাঠায় এবং কয়েক সেকেন্ড পর মুছে দেয়।"""
    try:
        res = api_call("sendMessage", {
            "chat_id": chat_id,
            "text": f'<tg-emoji emoji-id="{emoji_id}">✨</tg-emoji>',
            "parse_mode": "HTML",
            "disable_notification": True,
        })
        mid = (res or {}).get("result", {}).get("message_id") if isinstance(res, dict) else None
        if not mid:
            return
        def _del():
            try:
                api_call("deleteMessage", {"chat_id": chat_id, "message_id": mid})
            except Exception:
                pass
        t = threading.Timer(seconds or ANIM_AUTO_DELETE_SECONDS, _del)
        t.daemon = True
        t.start()
    except Exception as _fa_err:
        print(f"⚠️ animation flash failed for {chat_id}: {_fa_err}")

def _flash_anim_async(chat_id, emoji_id, seconds=None):
    """OTP দেরি না করার জন্য ব্যাকগ্রাউন্ড থ্রেডে।"""
    threading.Thread(target=_flash_anim, args=(chat_id, emoji_id, seconds), daemon=True).start()

def kb_min_value_width(rows):
    """নিচের বাটন row-গুলোর সবচেয়ে চওড়া row-এর জন্য table value কলাম কত অক্ষর হলে table ≥ বাটন হয়।
    Telegram বাটনকে message-এর পুরো প্রস্থে বসায়, আর লম্বা বাটন লেখা message-কে চওড়া করে; তাই table-কে
    সেই প্রস্থ পর্যন্ত বড় করা হয় (একটু বেশি ধরা হয়, যাতে বাটন কখনো table-এর চেয়ে বড় না দেখায়)।"""
    need = 0
    try:
        for row in rows or []:
            if not isinstance(row, list) or not row:
                continue
            weight = 0
            for b in row:
                weight += len(str(b.get("text", ""))) + 3          # লেখা + বাটনের ভেতরের ফাঁকা
                if b.get("icon_custom_emoji_id"):
                    weight += 3                                     # বাটনের emoji
            weight += max(0, len(row) - 1) * 2                      # পাশের বাটনের মাঝের ফাঁক
            need = max(need, weight - 10)                           # বাঁ কলাম (emoji + LABEL) প্রায় ১০ অক্ষর
    except Exception:
        return 0
    return max(0, min(40, need))

def get_otp_card_width():
    """Admin Panel (System > OTP Table Size) থেকে সেট করা table width; না থাকলে default।"""
    try:
        w = int(bot_settings.get("otp_card_width", OTP_CARD_VALUE_WIDTH))
    except Exception:
        w = OTP_CARD_VALUE_WIDTH
    return max(10, min(40, w))

OTP_CARD_VALUE_WIDTH = 18   # OTP card table-এর value কলামের fixed অক্ষর-সংখ্যা (সব card একই সাইজ)

def _otp_table_html(service_html, number, flag_html, country, otp, lang_code, rate, upload, min_width=0, only_number_code=False):
    """Group, console আর inbox — সব OTP card-এর একই table। ৬টা row সবসময় থাকে (না থাকলে '—'),
    তাই সব card-এর সাইজ এক।"""
    e_number = _otp_article_emoji("number", "☎️")
    e_country = _otp_article_emoji("country", "🌐")
    e_code = _otp_article_emoji("code", "🔑")
    e_language = _otp_article_emoji("language", "🗣")
    e_rcv_l = _otp_article_emoji("otp_rcv_left", "✨")
    e_rcv_r = _otp_article_emoji("otp_rcv_right", "✨")
    e_rate = _otp_article_emoji("rate", "💰")
    e_batch = _otp_article_emoji("batch", "📁")
    def v(x):
        return html.escape(str(x)) if str(x or "").strip() else "—"
    # সব card (Group / Console Voltx-Stex / Inbox, সব service) এর table প্রায় একই সাইজের রাখতে প্রতিটি value
    # Bold + fixed অক্ষর-সংখ্যা (NBSP দিয়ে pad, বেশি লম্বা হলে কেটে '…')।
    def cell(x):
        _w = min(40, max(get_otp_card_width(), int(min_width or 0)))
        t = str(x if x is not None else "").strip() or "—"
        if len(t) > _w:
            t = t[:_w - 1] + "…"
        t = t + "\u00a0" * (_w - len(t))
        return f"<b>{html.escape(bold_unicode(t))}</b>"   # সব value Bold (Unicode bold + <b>)
    def ccell(x):
        """NUMBER / CODE value: ট্যাপ করলে copy হয় (<code>), আগের মতো।"""
        _w = min(40, max(get_otp_card_width(), int(min_width or 0)))
        t = str(x if x is not None else "").strip() or "—"
        if t == "—":
            return cell(x)
        if len(t) > _w:
            t = t[:_w - 1] + "…"
        return f"<code>{html.escape(t)}</code>" + "\u00a0" * (_w - len(t))   # ট্যাপে copy
    rich = (
        f"<h2>{service_html} · OTP · {e_rcv_l} RCV {e_rcv_r}</h2>"
        "<table bordered compact>"
        f"<tr><td>{e_number} <b>{bold_unicode('NUMBER')}</b></td><td>{ccell(number)}</td></tr>"
        f"<tr><td>{e_country} <b>{bold_unicode('COUNTRY')}</b></td><td>{flag_html} {cell(country)}</td></tr>"
        f"<tr><td>{e_code} <b>{bold_unicode('CODE')}</b></td><td>{ccell(otp)}</td></tr>"
        f"<tr><td>{e_language} <b>{bold_unicode('LANGUAGE')}</b></td><td>{cell(lang_code)}</td></tr>"
        f"<tr><td>{e_rate} <b>{bold_unicode('OTP RATE')}</b></td><td>{cell(rate)}</td></tr>"
        f"<tr><td>{e_batch} <b>{bold_unicode('UPLOAD')}</b></td><td>{cell(upload)}</td></tr>"
        "</table>"
    )
    if only_number_code:
        # Inbox card: শুধু NUMBER আর CODE (Group/Console card আগের মতোই পুরো table)
        rich = (
            f"<h2>{service_html} · OTP · {e_rcv_l} RCV {e_rcv_r}</h2>"
            "<table bordered compact>"
            f"<tr><td>{e_number} <b>{bold_unicode('NUMBER')}</b></td><td>{ccell(number)}</td></tr>"
            f"<tr><td>{e_code} <b>{bold_unicode('CODE')}</b></td><td>{ccell(otp)}</td></tr>"
            "</table>"
        )
        plain = render_body_text(
            f"<b>{service_html} · OTP · {e_rcv_l} RCV {e_rcv_r}</b>\n"
            f"{e_number} <b>NUMBER</b>  <code>{v(number)}</code>\n"
            f"{e_code} <b>CODE</b>  <code>{v(otp)}</code>"
        )
        return rich, plain
    plain = render_body_text(
        f"<b>{service_html} · OTP · {e_rcv_l} RCV {e_rcv_r}</b>\n"
        f"{e_number} <b>NUMBER</b>  <code>{v(number)}</code>\n"
        f"{e_country} <b>COUNTRY</b>  {flag_html} <b>{v(country)}</b>\n"
        f"{e_code} <b>CODE</b>  <code>{v(otp)}</code>\n"
        f"{e_language} <b>LANGUAGE</b>  {v(lang_code)}\n"
        f"{e_rate} <b>OTP RATE</b>  {v(rate)}\n"
        f"{e_batch} <b>UPLOAD</b>  {v(upload)}"
    )
    return rich, plain

def _send_rich_otp(chat_id, rich_html, kb_rows, fallback_text, sender=None):
    """Table card পাঠায়। Telegram reject করলে আগে শুধু ভুল custom emoji বাদ দিয়ে আবার table card-ই
    পাঠায় (যাতে card ছোট text হয়ে না যায়); সবশেষে সাধারণ text। True = গেছে।"""
    def _try(html_text, rows):
        res = api_call("sendRichMessage", {
            "chat_id": chat_id,
            "rich_message": {"html": html_text},
            "reply_markup": {"inline_keyboard": rows},
        })
        return res if isinstance(res, dict) else {}

    res = _try(rich_html, kb_rows)
    if res.get("ok"):
        return True
    code = res.get("error_code")
    print(f"⚠️ [OTP card] table rejected for {chat_id}: {code} {res.get('description')}")
    if code != 404:   # 404 = method নেই, retry করে লাভ নেই
        for _ in range(2):   # flood wait
            if res.get("error_code") != 429:
                break
            try:
                wait = int(res.get("parameters", {}).get("retry_after", 3))
            except Exception:
                wait = 3
            time.sleep(min(wait, 20) + 0.3)
            res = _try(rich_html, kb_rows)
            if res.get("ok"):
                return True
        if res.get("error_code") == 400:
            try:
                ids = set(re.findall(r'emoji-id="(\d+)"', rich_html))
                for row in kb_rows:
                    for b in row:
                        if b.get("icon_custom_emoji_id"):
                            ids.add(str(b["icon_custom_emoji_id"]))
                bad = find_invalid_custom_emoji(ids)
                if bad:
                    res = _try(_strip_custom_emoji_text(rich_html, bad), _strip_kb_icons(kb_rows, bad))
                    if res.get("ok"):
                        return True
                if res.get("error_code") == 400:
                    res = _try(_strip_custom_emoji_text(rich_html), _strip_kb_icons(kb_rows))
                    if res.get("ok"):
                        return True
            except Exception as exc:
                print(f"⚠️ [OTP card] emoji retry error: {exc}")
    if sender:
        return bool(sender(chat_id, fallback_text, kb_rows))
    fb = send_message(chat_id, fallback_text, reply_markup={"inline_keyboard": kb_rows})
    return isinstance(fb, dict) and bool(fb.get("ok"))

def bold_unicode(text):
    """Button text-এ <b> চলে না; তাই 0-9 / A-Z / a-z কে Unicode Bold (𝟏𝟐𝟑 / 𝐀𝐁𝐂) বানায়।
    শুধু দেখানোর জন্য — copy_text আগের মতোই সাধারণ OTP থাকে।"""
    out = []
    for ch in str(text):
        o = ord(ch)
        if 48 <= o <= 57:
            out.append(chr(0x1D7CE + o - 48))
        elif 65 <= o <= 90:
            out.append(chr(0x1D400 + o - 65))
        elif 97 <= o <= 122:
            out.append(chr(0x1D41A + o - 97))
        else:
            out.append(ch)
    return "".join(out)

def _fw_send_otp(fw_list, app_full_name, prem_app_html, char, iso, display_num, lang, otp,
                 number_text=None, rows_for_group=None, sender=None):
    """Forward-group OTP card (premium bordered-table article) — normal ও console দুই জায়গায় একই।
    number_text   : দিলে mask না করে হুবহু এটাই NUMBER-এ দেখায় (console range-এর জন্য)।
    rows_for_group: fn(fw) -> বাটন rows; দিলে Channel/Panel/custom বাটনের বদলে এটা OTP বাটনের নিচে বসে।
    sender        : fn(chat_id, text, kb_rows) -> bool; table card ব্যর্থ হলে শেষ fallback।
    Returns কতগুলো group-এ গেছে।"""
    sent_count = 0
    try:
        iso_clean = str(iso or "XX").upper().strip()
        country_name = get_country_name(iso_clean)
        flag_html = get_flag_info_html(iso_clean) if iso_clean != "XX" else _otp_article_emoji("country", "🌐")
        if not str(flag_html).startswith("<tg-emoji"):
            flag_html = _otp_article_emoji("country", "🌐")

        service_name = str(app_full_name or "OTP Service").strip()
        service_html = prem_app_html or _otp_article_emoji("service", "📱")
        if "<tg-emoji" not in str(service_html):
            service_html = _otp_article_emoji("service", "📱")

        lang_code = _language_short_code(lang)
        masked_num = str(number_text) if number_text else mask_num_for_group(str(display_num or ""))

        rate_value = ""
        try:
            _g_rate = float(get_otp_reward(None, service_name, display_num) or 0)
            if _g_rate > 0:
                rate_value = _fmt_reward(_g_rate, iso_clean)
        except Exception:
            pass
        upload_label = ""
        try:
            upload_label = _batch_file_label(display_num) or ""
        except Exception:
            pass

        otp_text = str(otp or "—").strip() or "—"
        rich_group, grp_msg = _otp_table_html(service_html, masked_num, flag_html, country_name,
                                              otp_text, lang_code, rate_value, upload_label)

        link_row = []
        main_channel = str(bot_settings.get("main_channel") or "").strip()
        if main_channel.startswith(("https://", "http://", "tg://")):
            link_row.append(apply_btn_cfg({
                "text": "Channel", "url": main_channel,
                "icon_custom_emoji_id": "5197304993920616826"
            }, "Group Channel"))
        # "Panel" বাটন সরানো হয়েছে (OTP-র নিচে আর দেখাবে না)
        base_kb = [[apply_btn_cfg({
            "text": bold_unicode(otp_text),
            "copy_text": {"text": otp_text if otp_text != "—" else ""},
            "icon_custom_emoji_id": "5251227707026470504",
            "style": "success",   # default Green; Admin > Button Color > Group OTP থেকে বদলানো যায়
        }, "Group OTP")]]
        if link_row:
            base_kb.append(link_row)

        for fw in fw_list or []:
            if not isinstance(fw, dict):
                continue
            chat_id = fw.get("chat_id")
            if not chat_id:
                continue
            try:
                if rows_for_group:
                    kb_rows = [copy.deepcopy(base_kb[0])] + rows_for_group(fw)
                else:
                    kb_rows = copy.deepcopy(base_kb) + build_fw_button_rows(fw)
                # বাটন row যত চওড়া, table-ও অন্তত ততটা চওড়া → বাটন আর table একই মাপ
                rich_one, grp_one = _otp_table_html(service_html, masked_num, flag_html, country_name,
                                                    otp_text, lang_code, rate_value, upload_label,
                                                    min_width=kb_min_value_width(kb_rows))
                if _send_rich_otp(chat_id, rich_one, kb_rows, grp_one, sender=sender):
                    sent_count += 1
            except Exception as exc:
                print(f"⚠️ [OTP Forward] group {chat_id} failed: {exc}")
    except Exception as exc:
        # Never let a formatting/metadata problem break the OTP polling thread.
        print(f"⚠️ [OTP Forward] format error: {exc}")
    return sent_count

def _fw_send_otp_async(*args, **kwargs):
    """Group/forward card আলাদা thread-এ পাঠায় — Telegram ধীর/flood-wait হলেও
    user-এর inbox OTP আর আটকে থাকে না (আগে group send শেষ হওয়ার পর user পেত)।"""
    threading.Thread(target=_fw_send_otp, args=args, kwargs=kwargs, daemon=True).start()

def _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward=0, reward_on=False, lang=None, service=None):
    """OTP user-এর inbox-এ পাঠায়; সাথে Recent OTP list-এ (সবার উপরে) জমা রাখে,
    আর user-এর Recent OTP table খোলা থাকলে সেটাও নিজে থেকে আপডেট করে।"""
    try:
        record_recent_otp(owner_id, display_num, service, otp)
    except Exception as _re:
        print(f"⚠️ [Recent OTP] record failed: {_re}")
    try:
        _user_send_otp_core(owner_id, char, iso, prem_app_html, display_num, otp, reward, reward_on, lang)
    finally:
        try:
            refresh_recent_otp_view(owner_id)
        except Exception as _re:
            print(f"⚠️ [Recent OTP] view refresh failed: {_re}")

def _user_send_otp_core(owner_id, char, iso, prem_app_html, display_num, otp, reward=0, reward_on=False, lang=None):
    """Bot user-এর ইনবক্সে OTP card পাঠায় (reward আগেই credit হয়ে গেছে ধরে নেওয়া হয়)।
    Group/console card-এর মতোই একই table ও সাইজ।
    Rich number card থাকলে OTP আলাদা মেসেজ না হয়ে ওই card-এর table-এই দেখায়।"""
    try:
        _sess = user_active_sessions.get(owner_id)
        if _sess is None:
            try: _sess = user_active_sessions.get(int(owner_id))
            except Exception: _sess = None
        if isinstance(_sess, dict) and _sess.get("rich") and any(phone_numbers_match(display_num, _n) for _n in _sess.get("nums", [])):
            try:
                _bal = max(0.0, float(get_user(owner_id).get("balance", 0.0) or 0.0))
            except Exception:
                _bal = 0.0
            _key = normalize_phone_number(display_num)
            for _n in _sess.get("nums", []):
                if phone_numbers_match(display_num, _n):
                    _key = normalize_phone_number(_n)
                    break
            _prev = _sess.setdefault("otps", {}).get(_key) or {}
            _count = int(_prev.get("count") or (1 if _prev.get("otp") else 0)) + 1   # ei number-e koyta OTP elo
            _sess["otps"][_key] = {
                "otp": str(otp), "reward": float(reward or 0) if reward_on else 0.0,
                "bal": _bal, "t": time.time(), "count": _count}
            _sess.setdefault("received", set()).add(_key)
            if refresh_number_card(owner_id, _sess):
                _anim_id = get_inbox_anim_id() if otp_anim_enabled() else ""
                if _anim_id:
                    _flash_anim_async(owner_id, _anim_id)   # OTP animation (আগের মতো)
                return
        flag_html = get_flag_info_html(iso) if iso else _otp_article_emoji("country", "🌐")
        if not re.search(r"<tg-emoji\b", str(flag_html), re.I):
            flag_html = _otp_article_emoji("country", "🌐")
        country_code = str(iso or "XX").strip().upper()
        language = _language_short_code(lang)
        service_html = prem_app_html or _otp_article_emoji("service", "📱")
        if "<tg-emoji" not in str(service_html) and not str(prem_app_html or "").strip():
            service_html = _otp_article_emoji("service", "📱")
        country_full = get_country_name(iso) or country_code
        has_reward = bool(reward and reward > 0 and reward_on)
        rate_text = _fmt_reward(reward, iso) if has_reward else ""
        upload_label = ""
        try:
            upload_label = _batch_file_label(display_num) or ""
        except Exception:
            pass

        user_row = [apply_btn_cfg({"text": bold_unicode(otp), "icon_custom_emoji_id": "5353022963132174959",
                                   "copy_text": {"text": otp}, "style": "success"}, "Inbox OTP")]
        if has_reward:
            user_row.append(apply_btn_cfg({"text": f"+{rate_text}", "icon_custom_emoji_id": "5192879906295397710",
                                           "callback_data": "ignore", "style": "primary"}, "Inbox Reward"))
        user_kb = [user_row]
        if SHOW_BALANCE_IN_INBOX:
            try:
                _tot = max(0.0, float(get_user(owner_id).get("balance", 0.0) or 0.0))
                _tot_txt = f"{_tot:.2f}".rstrip("0").rstrip(".") or "0"
                user_kb.append([apply_btn_cfg({"text": f"Balance: {_tot_txt} Tk", "icon_custom_emoji_id": "5192879906295397710",
                                               "callback_data": "ignore", "style": "primary"}, "Inbox Balance")])
            except Exception as _be:
                print(f"[BAL] inbox balance show failed for {owner_id}: {_be}")

        rich_inbox, simple_msg = _otp_table_html(service_html, str(display_num or ""), flag_html, country_full,
                                                 str(otp or ""), language, rate_text, upload_label,
                                                 min_width=kb_min_value_width(user_kb),
                                                 only_number_code=True)
        _send_rich_otp(owner_id, rich_inbox, user_kb, simple_msg)
        _anim_id = get_inbox_anim_id() if otp_anim_enabled() else ""
        if _anim_id:
            _flash_anim_async(owner_id, _anim_id)   # ✨ OTP অ্যানিমেশন (কয়েক সেকেন্ড পর মুছে যাবে)
    except Exception as exc:
        print(f"⚠️ [Inbox OTP] send failed for {owner_id}: {exc}")

_user_today_lock = threading.Lock()

def _today_str():
    return datetime.now().strftime("%Y-%m-%d")

def get_user_today_otp(user_data):
    """User er aajker OTP count (din bodlale auto 0)."""
    if not isinstance(user_data, dict) or user_data.get("otp_day") != _today_str():
        return 0
    try:
        return int(user_data.get("otp_today", 0) or 0)
    except Exception:
        return 0

def bump_user_today_otp(uid):
    """User er today OTP count +1 (cache + Firestore)."""
    u = get_user(uid)
    today = _today_str()
    with _user_today_lock:
        if u.get("otp_day") != today:
            u["otp_day"] = today
            u["otp_today"] = 0
        u["otp_today"] = int(u.get("otp_today", 0) or 0) + 1
        cnt = u["otp_today"]
    if db:
        try:
            db.collection('users').document(str(uid)).update({"otp_day": today, "otp_today": cnt})
        except Exception:
            pass

def _post_otp_tasks(owner_id, app_name, number, reward=0):
    """User-কে OTP পাঠানোর পরের কাজ (button emoji, leaderboard, counters, Firestore) — background-এ।"""
    try:
        mark_number_as_otp_received(number, owner_id)
    except Exception:
        pass
    try:
        lb_add_otp(owner_id)
    except Exception:
        pass
    try:
        bump_user_today_otp(owner_id)
    except Exception:
        pass
    try:
        record_user_service_otp(owner_id, app_name)
    except Exception:
        pass
    try:
        record_user_service_revenue(owner_id, app_name, reward)
    except Exception:
        pass
    try:
        payout_record_service(owner_id, app_name, reward)
    except Exception:
        pass
    if db:
        try:
            db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
            if owner_id in user_cache:
                user_cache[owner_id]["total_otps"] = user_cache[owner_id].get("total_otps", 0) + 1
        except Exception:
            pass

def _post_otp_tasks_async(owner_id, app_name, number, reward=0):
    threading.Thread(target=_post_otp_tasks, args=(owner_id, app_name, number, reward), daemon=True).start()

# ==========================================
# Number assigned card -> Rich table (NUMBER / COUNTRY / SERVICE), OTP card-এর মতো
# Rich table না গেলে আগের সাধারণ card-ই যায় (fallback)।
# ==========================================
_rich_card_fail = {"n": 0, "until": 0.0}
_recent_number_anim = {}

def rich_card_markup(kb):
    """Rich card-এ number copy বাটন আর Remove/Add CC লাগে না (table-এই পুরো number আছে) — বাকি বাটন থাকে।"""
    rows = []
    for row in kb or []:
        r = [b for b in row if not (isinstance(b, dict) and "copy_text" in b)]
        if BOT_USERNAME and any(isinstance(b, dict) and b.get("callback_data") == "recent_otp" for b in r):
            continue   # table-এর ভেতরেই RECENT OTP row আছে, আলাদা বাটন লাগে না
        if r:
            rows.append(r)
    return rows

def _number_flag_html(num):
    """Number-এর পাশে বসার emoji — আগে বাটনে যে flag emoji বসত (admin-এর premium flag, না থাকলে default)।"""
    try:
        char_flag, iso = get_flag_and_code(num)
    except Exception:
        char_flag, iso = "🌐", "XX"
    for _k, fd in (bot_settings.get("premium_flags", {}) or {}).items():
        if isinstance(fd, dict) and iso == fd.get("iso") and fd.get("id"):
            return f'<tg-emoji emoji-id="{fd["id"]}">{fd.get("char") or char_flag}</tg-emoji>'
    return f'<tg-emoji emoji-id="5780471598922337683">{char_flag}</tg-emoji>'

# --- table size tuning (CC বদলালে/✔ বসলে table যেন ছোট-বড় না হয়) ---
CC_MONO_RATIO = 2.0   # <code> অক্ষর কতগুণ চওড়া, সাধারণ ফাঁকা অক্ষরের তুলনায়। CC সরালে table ছোট দেখালে বাড়ান, বড় দেখালে কমান
CC_TICK_PAD = 4       # ✔ emoji বসলে ফাঁকা কতটা কমবে। ✔ বসলে table বড় হলে বাড়ান

def build_number_card_html(country_emoji_html, nums, kb, service_name=None, received=None, cc_mode=True, otps=None):
    e_number = _otp_article_emoji("number", "☎️")
    e_country = _otp_article_emoji("country", "🌐")
    e_service = _otp_article_emoji("service", "📱")
    received = received or set()
    otps = otps or {}
    e_code = _otp_article_emoji("code", "🔑")
    e_reward = _otp_article_emoji("rate", "💰")
    e_balance = '<tg-emoji emoji-id="5192879906295397710">💰</tg-emoji>'
    def _kb_with(_cc):
        _out = []
        for _row in kb or []:
            _out.append([cc_button_row(_cc)[0] if (isinstance(_b, dict) and _b.get("callback_data") in ("cc_add", "cc_rm")) else _b for _b in _row])
        return _out
    # Add CC / Remove CC লেখার দৈর্ঘ্য আলাদা, তাই দুটোর মধ্যে বড়টা ধরে width ঠিক করা হয়: table সবসময় একই সাইজ
    _w = min(40, max(get_otp_card_width(), kb_min_value_width(_kb_with(True)), kb_min_value_width(_kb_with(False))))

    def _pad(n):
        return "\u00a0" * max(0, _w - n)

    def num_cell(x):
        _full = number_with_cc(x)
        t = _full if cc_mode else number_without_cc(x)
        tick = ""
        if normalize_phone_number(x) in received:
            tick = f' <tg-emoji emoji-id="{OTP_RECEIVED_NUMBER_EMOJI_ID}">✅</tg-emoji>'   # OTP এলে ✔ (আগে বাটনের emoji বদলাত)
        _extra = 0 if cc_mode else int(round((len(_full) - len(t)) * (CC_MONO_RATIO - 1)))
        _used = len(t) + (CC_TICK_PAD if tick else 0)
        return f"{_number_flag_html(x)} <code>{html.escape(t)}</code>{tick}" + "\u00a0" * max(0, _w - _used + _extra)

    def bold_cell(x):
        t = str(x or "").strip() or "—"
        if len(t) > _w:
            t = t[:_w - 1] + "…"
        return f"<b>{html.escape(bold_unicode(t + _pad(len(t))))}</b>"

    iso = "XX"
    try:
        _c, iso = get_flag_and_code(nums[0])
    except Exception:
        pass
    country_name = get_country_name(iso) if iso and iso != "XX" else ""
    rows = ""
    def code_cell(x):
        t = str(x).strip() or "—"
        if len(t) > _w:
            t = t[:_w - 1] + "…"
        return f"<code>{html.escape(t)}</code>" + _pad(len(t))   # tap = copy

    for n in nums:
        rows += f"<tr><td>{e_number} <b>{bold_unicode('NUMBER')}</b></td><td>{num_cell(n)}</td></tr>"
        _o = otps.get(normalize_phone_number(n))
        if _o and _o.get("otp"):
            _cnt = int(_o.get("count") or 1)
            rows += f"<tr><td>{e_code} <b>{bold_unicode('CODE ' + str(_cnt))}</b></td><td>{code_cell(_o['otp'])}</td></tr>"
    rows += f"<tr><td>{e_country} <b>{bold_unicode('COUNTRY')}</b></td><td>{country_emoji_html} {bold_cell(country_name)}</td></tr>"
    if service_name:
        rows += f"<tr><td>{e_service} <b>{bold_unicode('SERVICE')}</b></td><td>{bold_cell(str(service_name).upper())}</td></tr>"
    if otps:
        _last = max(otps.values(), key=lambda v: v.get("t", 0))
        rows += f"<tr><td>{e_reward} <b>{bold_unicode('ADD REWARD')}</b></td><td>{bold_cell('+' + fmt_bdt(_last.get('reward', 0)) + ' Tk')}</td></tr>"
        rows += f"<tr><td>{e_balance} <b>{bold_unicode('TOTAL BALANCE')}</b></td><td>{bold_cell(fmt_bdt(_last.get('bal', 0)) + ' Tk')}</td></tr>"
    if BOT_USERNAME:
        # Table-এর ভেতরের "RECENT OTP" row (সবার নিচে, TOTAL BALANCE-এর পরে) — ট্যাপ করলে Recent OTP table খোলে
        _ru = f"https://t.me/{str(BOT_USERNAME).lstrip('@')}?start=recent_otp"
        rows += (f"<tr><td>{e_code} <b>{bold_unicode('RECENT OTP')}</b></td>"
                 f"<td><a href=\"{_ru}\">{html.escape(bold_unicode('TAP HERE'))}</a>{_pad(8)}</td></tr>")
    return f"<h2>{country_emoji_html} · NEW NUMBER</h2><table bordered compact>{rows}</table>"

def _send_rich_card(chat_id, rich_html, markup, silent=False):
    """sendRichMessage; 400 হলে ভুল custom emoji বাদ দিয়ে একবার আবার। (message_id, response) ফেরত দেয়।"""
    def _go(h, m):
        payload = {"chat_id": chat_id, "rich_message": {"html": h}, "reply_markup": m}
        if silent:
            payload["disable_notification"] = True
        r = api_call("sendRichMessage", payload)
        return r if isinstance(r, dict) else {}
    res = _go(rich_html, markup)
    if not res.get("ok") and res.get("error_code") == 400:
        try:
            res = _go(_strip_custom_emoji_text(rich_html), {"inline_keyboard": _strip_kb_icons(copy.deepcopy(markup.get("inline_keyboard", [])))})
        except Exception:
            pass
    mid = (res.get("result") or {}).get("message_id") if res.get("ok") else None
    return mid, res

def try_rich_number_card(chat_id, old_msg_id, nums, country_emoji_html, kb, service_name=None, rate_ctx=None, text=""):
    """Number card-কে rich table হিসেবে পাঠায়। সফল হলে নতুন session dict ফেরত দেয় (পুরনো/wait message মুছে যায়),
    ব্যর্থ হলে None -> caller আগের সাধারণ card পাঠায়। বারবার ব্যর্থ হলে ১০ মিনিট rich চেষ্টা বন্ধ থাকে।"""
    try:
        if time.time() < _rich_card_fail["until"]:
            return None
        rows = rich_card_markup(kb)
        rich_html = build_number_card_html(country_emoji_html, nums, rows, service_name)
        play_number_animation(chat_id)
        _recent_number_anim[chat_id] = time.time()          # fallback হলে animation দ্বিতীয়বার চলবে না
        markup = apply_button_config_to_markup({"inline_keyboard": copy.deepcopy(rows)})
        mid, res = _send_rich_card(chat_id, rich_html, markup)
        if mid:
            _rich_card_fail["n"] = 0
            _recent_number_anim.pop(chat_id, None)
            if old_msg_id:
                delete_message(chat_id, old_msg_id)
            return {
                "msg_id": mid, "nums": nums, "number_rate_context": rate_ctx or {},
                "text": text, "reply_markup": {"inline_keyboard": copy.deepcopy(rows)},
                "rich": True, "country_emoji_html": country_emoji_html,
                "service_name": service_name, "received": set(), "otps": {},
            }
        _rich_card_fail["n"] += 1
        print(f"⚠️ [Number card] rich table rejected: {res.get('error_code')} {res.get('description')}")
        if res.get("error_code") == 404 or _rich_card_fail["n"] >= 3:
            _rich_card_fail["until"] = time.time() + 600
            _rich_card_fail["n"] = 0
    except Exception as exc:
        print(f"⚠️ [Number card] rich error: {exc}")
    return None

_rich_edit_ok = {"v": None}   # None = জানা নেই, False = Telegram-এ rich edit method নেই

def refresh_number_card(chat_id, sess):
    if sess.get("hidden"):
        return True      # Recent OTP table খোলা — card লুকানো, Close চাপলে এই অবস্থাতেই ফিরবে
    """OTP এলে table-এর number-এর পাশে ✔ বসায়। আগে rich message edit করার চেষ্টা; না হলে নতুন card
    (notification ছাড়া) পাঠিয়ে পুরনোটা মুছে দেয়।"""
    try:
        rows = sess["reply_markup"]["inline_keyboard"]
        rich_html = build_number_card_html(sess.get("country_emoji_html", ""), sess["nums"], rows,
                                           sess.get("service_name"), sess.get("received"),
                                           sess.get("cc_mode", True), sess.get("otps"))
        markup = apply_button_config_to_markup({"inline_keyboard": copy.deepcopy(rows)})
        old_id = sess["msg_id"]
        if time.time() >= _rich_edit_ok.get("until", 0):
            _cands = [_rich_edit_ok["m"]] if _rich_edit_ok.get("m") else ["editMessageRichMessage", "editRichMessage", "editMessageText"]
            for _m in _cands:
                res = api_call(_m, {
                    "chat_id": chat_id, "message_id": old_id,
                    "rich_message": {"html": rich_html}, "reply_markup": markup,
                })
                res = res if isinstance(res, dict) else {}
                if res.get("ok") or "not modified" in str(res.get("description", "")).lower():
                    _rich_edit_ok["m"] = _m
                    return True
                print(f"⚠️ [Number card] edit via {_m} failed: {res.get('error_code')} {res.get('description')}")
            if not _rich_edit_ok.get("m"):
                _rich_edit_ok["until"] = time.time() + 600   # কোনো edit method কাজ না করলে ১০ মিনিট আর চেষ্টা নয়
        mid, res = _send_rich_card(chat_id, rich_html, markup, silent=True)
        if mid:
            sess["msg_id"] = mid
            delete_message(chat_id, old_id)
            return True
        print(f"⚠️ [Number card] tick refresh failed: {res.get('error_code')} {res.get('description')}")
    except Exception as exc:
        print(f"⚠️ [Number card] refresh error: {exc}")
    return False

def edit_number_card(chat_id, msg_id, text, markup, rich=False):
    """Rich card-এর শুধু button বদলানো যায় (text নয়); সাধারণ card আগের মতো পুরো edit হয়।"""
    if rich:
        return _heal_custom_emoji_call("editMessageReplyMarkup", {
            "chat_id": chat_id, "message_id": msg_id,
            "reply_markup": apply_button_config_to_markup(markup),
        })
    return edit_message(chat_id, msg_id, text, reply_markup=markup)

def play_number_animation(chat_id, message_id=None):
    """Show the number-assigned animation briefly before the result message."""
    try:
        if time.time() - _recent_number_anim.pop(chat_id, 0) < 10:
            return   # rich card চেষ্টার সময় animation আগেই চলেছে
        result = send_message(chat_id, _animated_emoji_html(NUMBER_ASSIGN_ANIMATION_ID))
        animation_message_id = result.get("result", {}).get("message_id") if result else None
        if animation_message_id:
            time.sleep(1.2)
            delete_message(chat_id, animation_message_id)
    except Exception:
        pass

def play_otp_animation(chat_id):
    """Show the OTP-received animation briefly before delivering the OTP."""
    try:
        result = send_message(chat_id, _animated_emoji_html(OTP_ANIMATION_ID, "💬"))
        animation_message_id = result.get("result", {}).get("message_id") if result else None
        if animation_message_id:
            time.sleep(1.2)
            delete_message(chat_id, animation_message_id)
    except Exception:
        pass

# ==========================================
# Recent OTP table — Number card-এর "Recent OTP" বাটন
# বাটন চাপলে user-এর শেষ ১০টা OTP table-এ দেখায়: NUMBER | SERVICE | CODE
# নতুন OTP এলে সেটা সবসময় table-এর সবার উপরে বসে (পুরনোগুলো নিচে নামে, ১০টার বেশি থাকে না)।
# ==========================================
RECENT_OTP_LIMIT = 10
user_recent_otps = {}        # str(user_id) -> [{"number","service","otp","t"}, ...]  (নতুন আগে)
_recent_otp_views = {}       # str(user_id) -> {"msg_id": int, "rich": bool}  (এখন খোলা table)
_recent_otp_lock = threading.Lock()

def recent_otp_button_row():
    return [{"text": "Recent OTP", "icon_custom_emoji_id": "5353022963132174959",
             "callback_data": "recent_otp", "style": "primary"}]

def _recent_otp_close_row():
    return [{"text": "Close", "icon_custom_emoji_id": "5267490665117275176",
             "callback_data": "recent_otp_close", "style": "danger"}]

def record_recent_otp(owner_id, number, service, otp):
    """নতুন OTP list-এর শুরুতে (top-এ) বসায়; ১০টার বেশি রাখে না।"""
    entry = {
        "number": str(number or ""),
        "service": str(service or "").strip(),
        "otp": str(otp or ""),
        "t": time.time(),
    }
    with _recent_otp_lock:
        lst = user_recent_otps.setdefault(str(owner_id), [])
        lst.insert(0, entry)
        del lst[RECENT_OTP_LIMIT:]

def get_recent_otps(owner_id):
    with _recent_otp_lock:
        return list(user_recent_otps.get(str(owner_id), []))

def build_recent_otp_texts(owner_id):
    """(rich_html, plain_html) — rich = table, plain = rich না গেলে সাধারণ text।"""
    items = get_recent_otps(owner_id)
    e_number = _otp_article_emoji("number", "☎️")
    e_service = _otp_article_emoji("service", "📱")
    e_code = _otp_article_emoji("code", "🔑")
    head = (f"<tr><td>{e_number} <b>{bold_unicode('NUMBER')}</b></td>"
            f"<td>{e_service} <b>{bold_unicode('SERVICE')}</b></td>"
            f"<td>{e_code} <b>{bold_unicode('CODE')}</b></td></tr>")
    rows = ""
    plain_lines = []
    for i, it in enumerate(items, 1):
        num = it.get("number", "")
        svc = (it.get("service") or "—").upper()
        if len(svc) > 14:
            svc = svc[:13] + "…"
        otp = it.get("otp", "") or "—"
        try:
            flag = _number_flag_html(num)
        except Exception:
            flag = "🌐"
        rows += (f"<tr><td>{flag} <code>{html.escape(num)}</code></td>"
                 f"<td><b>{html.escape(bold_unicode(svc))}</b></td>"
                 f"<td><code>{html.escape(otp)}</code></td></tr>")
        plain_lines.append(f"{i}. {flag} <code>{html.escape(num)}</code> · <b>{html.escape(svc)}</b> · <code>{html.escape(otp)}</code>")
    rich = f"<h2>{e_code} · RECENT OTP</h2><table bordered compact>{head}{rows}</table>"
    plain = render_body_text(f"<b>{e_code} RECENT OTP</b>\n" + "\n".join(plain_lines))
    return rich, plain

def _edit_rich_inplace(chat_id, msg_id, rich_html, markup):
    """Rich message নিজের জায়গাতেই edit (refresh_number_card-এর মতো একই method cache)। True = হয়েছে।"""
    if time.time() < _rich_edit_ok.get("until", 0):
        return False
    cands = [_rich_edit_ok["m"]] if _rich_edit_ok.get("m") else ["editMessageRichMessage", "editRichMessage", "editMessageText"]
    for m in cands:
        res = api_call(m, {"chat_id": chat_id, "message_id": msg_id,
                           "rich_message": {"html": rich_html}, "reply_markup": markup})
        res = res if isinstance(res, dict) else {}
        if res.get("ok") or "not modified" in str(res.get("description", "")).lower():
            _rich_edit_ok["m"] = m
            return True
    if not _rich_edit_ok.get("m"):
        _rich_edit_ok["until"] = time.time() + 600
    return False

def send_recent_otp_view(chat_id):
    """Recent OTP table পাঠায় (আগের খোলা table থাকলে মুছে নতুনটা নিচে পাঠায়)।"""
    uid = str(chat_id)
    old = _recent_otp_views.pop(uid, None)
    if old:
        try:
            delete_message(chat_id, old["msg_id"])
        except Exception:
            pass
    rich_html, plain = build_recent_otp_texts(chat_id)
    markup = apply_button_config_to_markup({"inline_keyboard": [_recent_otp_close_row()]})
    mid, rich = None, False
    if time.time() >= _rich_card_fail["until"]:
        try:
            mid, _res = _send_rich_card(chat_id, rich_html, markup, silent=True)
            rich = bool(mid)
        except Exception as exc:
            print(f"⚠️ [Recent OTP] rich send error: {exc}")
    if not mid:
        r = send_message(chat_id, plain, reply_markup=markup)
        if isinstance(r, dict) and r.get("ok"):
            mid = (r.get("result") or {}).get("message_id")
    if mid:
        _recent_otp_views[uid] = {"msg_id": mid, "rich": rich}
    return mid

def remove_recent_otp_view(chat_id):
    """Recent OTP table খোলা থাকলে মুছে দেয় (নতুন number / Get Number / Change Number নিলে)।"""
    view = _recent_otp_views.pop(str(chat_id), None)
    if view:
        try:
            delete_message(chat_id, view["msg_id"])
        except Exception:
            pass

def open_recent_otp_table(chat_id):
    """Recent OTP table খোলে। Assign হওয়া number-এর card সাময়িক সরে যায় (number নিজে assign-ই থাকে),
    table-এ Close চাপলে সেই card আবার ফিরে আসে। কোনো OTP না থাকলে কিছু বদলায় না, False ফেরত দেয়।"""
    if not get_recent_otps(chat_id):
        return False
    sess = user_active_sessions.get(chat_id)
    snap = None
    if isinstance(sess, dict):
        if not sess.get("hidden"):
            try:
                delete_message(chat_id, sess["msg_id"])
            except Exception:
                pass
            sess["hidden"] = True
        snap = sess                      # একই object — table খোলা থাকতে আসা OTP/✔ এতেই জমা হয়
    send_recent_otp_view(chat_id)
    view = _recent_otp_views.get(str(chat_id))
    if view is not None:
        view["snap"] = snap
    print(f"🔎 [Recent OTP] opened for {chat_id}; number card hidden = {bool(snap)}")
    return True

def restore_number_card(chat_id, snap=None):
    """Recent OTP table বন্ধ হলে আগের number card (একই number, একই ✔/OTP অবস্থা) আবার পাঠায়।"""
    sess = user_active_sessions.get(chat_id)
    if not isinstance(sess, dict):
        if not isinstance(snap, dict):
            print(f"🔎 [Recent OTP] restore: {chat_id}-এর কোনো number session পাওয়া যায়নি")
            return False
        sess = snap                          # session কোনোভাবে হারিয়ে গেলেও table খোলার সময়ের কপি থেকে ফেরানো হয়
        user_active_sessions[chat_id] = sess
    sess["hidden"] = False
    rows = sess.get("reply_markup", {}).get("inline_keyboard", [])
    if sess.get("rich"):
        try:
            rich_html = build_number_card_html(sess.get("country_emoji_html", ""), sess["nums"], rows,
                                               sess.get("service_name"), sess.get("received"),
                                               sess.get("cc_mode", True), sess.get("otps"))
            markup = apply_button_config_to_markup({"inline_keyboard": copy.deepcopy(rows)})
            mid, _res = _send_rich_card(chat_id, rich_html, markup, silent=True)
            if mid:
                sess["msg_id"] = mid
                print(f"🔎 [Recent OTP] number card restored (rich) for {chat_id}")
                return True
            print(f"⚠️ [Recent OTP] rich restore rejected: {_res.get('error_code')} {_res.get('description')}")
        except Exception as exc:
            import traceback
            traceback.print_exc()
            print(f"⚠️ [Recent OTP] card restore (rich) failed: {exc}")
    r = send_message(chat_id, sess.get("text") or "NEW NUMBER\n", reply_markup=sess.get("reply_markup"))
    if isinstance(r, dict) and r.get("ok"):
        sess["msg_id"] = r["result"]["message_id"]
        sess["rich"] = False
        print(f"🔎 [Recent OTP] number card restored (plain) for {chat_id}")
        return True
    print(f"⚠️ [Recent OTP] card restore failed completely for {chat_id}: {r}")
    return False

def refresh_recent_otp_view(owner_id):
    """নতুন OTP এলে user-এর খোলা Recent OTP table আপডেট করে (নতুনটা সবার উপরে)। table খোলা না থাকলে কিছু করে না।"""
    view = _recent_otp_views.get(str(owner_id))
    if not view:
        return
    try:
        chat_id = int(owner_id)
    except Exception:
        chat_id = owner_id
    rich_html, plain = build_recent_otp_texts(owner_id)
    markup = apply_button_config_to_markup({"inline_keyboard": [_recent_otp_close_row()]})
    if view.get("rich"):
        if _edit_rich_inplace(chat_id, view["msg_id"], rich_html, markup):
            return
        send_recent_otp_view(chat_id)      # edit না গেলে নতুন table নিচে পাঠায়, পুরনোটা মুছে যায়
    else:
        edit_message(chat_id, view["msg_id"], plain, reply_markup=markup)

def mark_number_as_otp_received(number, owner_id=None):
    """Update the assigned-number button when an OTP arrives for it."""
    target_number = normalize_phone_number(number)
    if not target_number:
        return

    for chat_id, session_data in list(user_active_sessions.items()):
        if owner_id is not None and str(chat_id) != str(owner_id):
            continue
        if not any(
            phone_numbers_match(number, active_number)
            for active_number in session_data.get("nums", [])
        ):
            continue

        if session_data.get("rich"):
            _rcv = session_data.setdefault("received", set())
            _added = False
            for _n in session_data.get("nums", []):
                if phone_numbers_match(number, _n) and normalize_phone_number(_n) not in _rcv:
                    _rcv.add(normalize_phone_number(_n))
                    _added = True
            if _added:
                refresh_number_card(chat_id, session_data)
            continue

        reply_markup = copy.deepcopy(session_data.get("reply_markup", {}))
        changed = False
        for row in reply_markup.get("inline_keyboard", []):
            for button in row:
                if not isinstance(button, dict):
                    continue
                button_number = button.get("copy_text", {}).get("text")
                if button_number and phone_numbers_match(number, button_number):
                    if button.get("icon_custom_emoji_id") != OTP_RECEIVED_NUMBER_EMOJI_ID:
                        button["icon_custom_emoji_id"] = OTP_RECEIVED_NUMBER_EMOJI_ID
                        changed = True

        if not changed:
            continue

        session_data["reply_markup"] = reply_markup
        if session_data.get("hidden"):
            continue
        try:
            edit_number_card(
                chat_id,
                session_data["msg_id"],
                session_data.get("text", "NEW NUMBER\n"),
                reply_markup,
                rich=bool(session_data.get("rich")),
            )
        except Exception:
            pass

def extract_premium_html(msg):
    text = msg.get("text", msg.get("caption", ""))
    entities = msg.get("entities", msg.get("caption_entities", []))
    if not entities: return text
    try:
        b_text = text.encode('utf-16-le')
        c_entities = [e for e in entities if e.get("type") == "custom_emoji"]
        c_entities.sort(key=lambda x: x["offset"], reverse=True)
        for ent in c_entities:
            offset = ent["offset"] * 2
            length = ent["length"] * 2
            eid = ent["custom_emoji_id"]
            emoji_char = b_text[offset:offset+length].decode('utf-16-le')
            html_tag = f'<tg-emoji emoji-id="{eid}">{emoji_char}</tg-emoji>'
            replacement = html_tag.encode('utf-16-le')
            b_text = b_text[:offset] + replacement + b_text[offset+length:]
        return b_text.decode('utf-16-le')
    except Exception as e:
        return text 

def _flag_sources():
    """Flag databases in priority order: built-in list from Flag_Emojis.txt first, then bot_settings."""
    return (EMOJI_SEED_FLAGS, bot_settings.get("premium_flags", {}))

def get_flag_info_from_num(num):
    clean = str(num).replace("+", "").replace(" ", "")
    for source in _flag_sources():
        for code in sorted(source.keys(), key=len, reverse=True):
            if clean.startswith(code):
                data = source[code]
                return data["char"], data.get("iso", "XX"), data.get("id")
    return "🌍", "XX", None

def get_flag_and_code(num):
    char, iso, _ = get_flag_info_from_num(num)
    return char, iso

# ==========================================
# Add CC / Remove CC (number assign keyboard)
# ==========================================
def get_dial_code(num):
    """Return the country dial code of a number (longest match), or '' if unknown."""
    clean = re.sub(r"\D", "", str(num))
    # +1 (USA/Canada/Caribbean): flag list stores area codes (1416, 1809...), real dial code is just "1"
    if clean.startswith("1") and len(clean) >= 10:
        return "1"
    for source in _flag_sources():
        for code in sorted(source.keys(), key=len, reverse=True):
            if clean.startswith(code):
                return code
    # codes missing from the flag list
    for code in ("44", "7"):
        if clean.startswith(code):
            return code
    return ""

def number_without_cc(num):
    clean = re.sub(r"\D", "", str(num))
    cc = get_dial_code(clean)
    return clean[len(cc):] if cc and len(clean) > len(cc) else clean

def number_with_cc(num):
    return "+" + re.sub(r"\D", "", str(num))

def cc_button_row(with_cc=True):
    """ONE toggle button under the number: shows 'Remove CC' while the number has its
    country code, and 'Add CC' after it was removed."""
    if with_cc:
        return [{"text": "Remove CC", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "cc_rm", "style": "danger"}]
    return [{"text": "Add CC", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "cc_add", "style": "success"}]

def apply_cc_mode(chat_id, msg_id, with_cc):
    """Rewrite the number button(s) of the user's active session with / without country code."""
    sess = user_active_sessions.get(chat_id)
    if not sess or sess.get("msg_id") != msg_id:
        return False
    if sess.get("rich"):
        markup = copy.deepcopy(sess.get("reply_markup", {}))
        swapped = False
        for r, row in enumerate(markup.get("inline_keyboard", [])):
            if any(isinstance(b, dict) and b.get("callback_data") in ("cc_add", "cc_rm") for b in row):
                markup["inline_keyboard"][r] = cc_button_row(with_cc)
                swapped = True
                break
        if not swapped:
            return False
        sess["reply_markup"] = markup
        sess["cc_mode"] = bool(with_cc)
        return bool(refresh_number_card(chat_id, sess))
    nums = sess.get("nums", [])
    markup = copy.deepcopy(sess.get("reply_markup", {}))
    idx = 0
    for row in markup.get("inline_keyboard", []):
        for button in row:
            if isinstance(button, dict) and "copy_text" in button and idx < len(nums):
                new_num = number_with_cc(nums[idx]) if with_cc else number_without_cc(nums[idx])
                button["text"] = new_num
                button["copy_text"] = {"text": new_num}
                idx += 1
    if idx == 0:
        return False
    # swap the toggle button (Remove CC <-> Add CC)
    for r, row in enumerate(markup.get("inline_keyboard", [])):
        if any(isinstance(b, dict) and b.get("callback_data") in ("cc_add", "cc_rm") for b in row):
            markup["inline_keyboard"][r] = cc_button_row(with_cc)
            break
    sess["reply_markup"] = markup
    sess["cc_mode"] = bool(with_cc)
    edit_number_card(chat_id, msg_id, sess.get("text", "NEW NUMBER\n"), markup, rich=bool(sess.get("rich")))
    return True

def get_flag_info_html(num_or_iso, return_full_name=False):
    if len(num_or_iso) == 2:
        for source in _flag_sources():
            for code, data in source.items():
                if data.get("iso") == num_or_iso:
                    eid = data.get("id")
                    char = data.get("char")
                    name = data.get("name", num_or_iso)
                    if return_full_name: return name
                    if eid: return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
                    return char
        if return_full_name: return num_or_iso
        return "🌍"

    char, _, eid = get_flag_info_from_num(num_or_iso)
    if return_full_name:
        clean = num_or_iso.replace("+", "").replace(" ", "")
        for source in _flag_sources():
            for code in sorted(source.keys(), key=len, reverse=True):
                if clean.startswith(code): return source[code].get("name", num_or_iso)
        return num_or_iso

    if eid:
        return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
    return char

# Custom emojis used in OTP-group number masking.
# The middle of the number stays hidden; RM is replaced by these Telegram
# custom emojis so the raw masking label is not shown to users.
OTP_MASK_EMOJI_IDS = (
    "5215556805337296157",
    "5220079633533250496",
    "6161366173658126965",
)

def otp_mask_emojis():
    fallback_chars = ("🔹", "🔸", "🔻")
    return "".join(
        f'<tg-emoji emoji-id="{emoji_id}">{fallback_chars[index]}</tg-emoji>'
        for index, emoji_id in enumerate(OTP_MASK_EMOJI_IDS)
    )

def mask_number(num):
    clean = num.replace("+", "").replace(" ", "")
    emoji_one = f'<tg-emoji emoji-id="{OTP_MASK_EMOJI_IDS[0]}">🔹</tg-emoji>'
    emoji_two = f'<tg-emoji emoji-id="{OTP_MASK_EMOJI_IDS[1]}">🔸</tg-emoji>'
    emoji_three = f'<tg-emoji emoji-id="{OTP_MASK_EMOJI_IDS[2]}">🔻</tg-emoji>'
    if len(clean) >= 8:
        return f"{emoji_one}{clean[:4]}{emoji_two}{clean[-4:]}{emoji_three}"
    elif clean:
        return f"{emoji_one}{clean}{emoji_two}{emoji_three}"
    return clean

LANG_MAP = {
    "#EN": "English", "#BN": "Bengali", "#AR": "Arabic", "#HI": "Hindi", 
    "#PA": "Punjabi", "#GU": "Gujarati", "#OR": "Odia", "#TA": "Tamil", 
    "#TE": "Telugu", "#KN": "Kannada", "#ML": "Malayalam", "#SI": "Sinhala", 
    "#TH": "Thai", "#LO": "Lao", "#BO": "Tibetan", "#MY": "Burmese", 
    "#AM": "Amharic", "#KM": "Khmer", "#KA": "Georgian", "#HY": "Armenian", 
    "#HE": "Hebrew", "#EL": "Greek", "#RU": "Russian", "#ZH": "Chinese", 
    "#JA": "Japanese", "#KO": "Korean", "#ID": "Indonesian", "#MS": "Malay", 
    "#VN": "Vietnamese", "#TL": "Filipino", "#ES": "Spanish", "#PT": "Portuguese", 
    "#FR": "French", "#DE": "German", "#IT": "Italian", "#PL": "Polish", 
    "#TR": "Turkish", "#NL": "Dutch", "#SV": "Swedish", "#DA": "Danish", 
    "#NO": "Norwegian", "#FI": "Finnish", "#CS": "Czech", "#SK": "Slovak", 
    "#HU": "Hungarian", "#RO": "Romanian", "#HR": "Croatian", "#BG": "Bulgarian", 
    "#UK": "Ukrainian", "#SW": "Swahili", "#AF": "Afrikaans"
}

# ==========================================
# 🌟 ADVANCED SERVICE & LANGUAGE DETECTION
# ==========================================

SERVICE_SMS_KEYWORDS = {
    # 🆕 Specific services first (so "WhatsApp Business" / "Amazon Prime" are not swallowed by generic ones)
    "whatsapp businesses": ["whatsapp business", "whatsapp businesses", "whatsapp biz", "wa business"],
    "amazon prime": ["amazon prime", "prime video", "primevideo"],
    "teams": ["microsoft teams", "ms teams"],
    "hoichoi": ["hoichoi"],
    "shopee": ["shopee"],
    "payoneer": ["payoneer"],
    "chatgpt": ["chatgpt", "openai", "chat gpt"],
    "notion": ["notion"],
    "github": ["github"],
    "canva": ["canva"],
    "figma": ["figma"],
    "upwork": ["upwork"],
    "fiverr": ["fiverr"],
    "dropbox": ["dropbox"],
    "coursera": ["coursera"],
    "duolingo": ["duolingo"],
    "hsbc": ["hsbc"],
    "zoom": ["zoom"],
    "slack": ["slack"],
    "skype": ["skype"],
    "reddit": ["reddit"],
    "pinterest": ["pinterest"],
    "twitch": ["twitch"],
    # 🟢 Social Media & Chat (Added Arabic Keywords)
    "whatsapp": ["whatsapp", "whatsa", "whatsap", "whats", "whatsapp business", "whatsapp me", "whatsapp code", "whatsap", "واتساب", "واتساپ", "واٹس ایپ", "व्हाट्सएप", "वाट्सएप", "वॉट्सऐप", "व्हाट्सप्प", "হোয়াটসঅ্যাপ", "হোটসঅ্যাপ", "ватсап", "уотсап", "вотсап", "ватс апп", "వాట్సాప్", "വാട്‌സ്ആപ്പ്", "வாட்ஸ்அப்", "ವಾಟ್ಸಾಪ್", "વોટ્સએપ", "ਵਟਸਐਪ", "ହ୍ଵାଟସ୍ ଆପ୍", "වට්ස්ඇප්", "วอตส์แอปป์", "วอทส์แอพ", "ဝက်စ်အက်ပ်", "វ៉តសាប់", "ວອດແອັບ", "ワッツアップ", "왓츠앱", "whatsapp的", "whatsapp验证码", "וואטסאפ", "γουάτσαπ", "ዋትስአፕ", "ვოთსאფი", "վոթսափ"],
    "facebook": ["facebook", "fb", "meta", "fbook", "fb code", "facebook code", "فيسبوك", "فيس بوك"],
    "instagram": ["instagram", "insta", "ig", "ig code", "instagram code", "انستغرام", "انستقرام"],
    "telegram": ["telegram", "tg", "tele", "telegram code", "tg code", "t.me", "تيليجرام", "تليجرام"],
    "tiktok": ["tiktok", "tik tok", "tikvideo", "tiktok code", "tik code", "تيك توك"],
    "snapchat": ["snapchat", "snap", "snap code", "سناب شات"],
    "twitter": ["twitter", "x.com", "x code", "twitter code", "تويتر"],
    "discord": ["discord", "discord code", "ديسكورد"],
    "viber": ["viber", "viber code", "فايبر"],
    "line": ["line", "line code", "line verification", "لاين"],
    "wechat": ["wechat", "we chat", "wechat code", "وي تشات"],
    "signal": ["signal", "signal code", "سيجنال"],
    "linkedin": ["linkedin", "linked in", "لينكد إن"],
    "imo": ["imo", "imo code", "imo verification", "ايمو"],
    "kakaotalk": ["kakao", "kakaotalk", "كاكاو"],
    "qq": ["qq", "tencent qq"],
    "vk": ["vk", "vkontakte"],

    # 🔵 Tech & Mail
    "google": ["google", "gmail", "youtube", "g-", "google voice", "جوجل", "غوغل"],
    "microsoft": ["microsoft", "ms", "outlook", "live.com", "hotmail"],
    "apple": ["apple", "icloud", "itunes", "apple id"],
    "yahoo": ["yahoo", "yahoo code", "ymail"],
    "protonmail": ["proton", "protonmail"],
    
    # 💰 Crypto & Trading
    "binance": ["binance", "bnb", "binances"],
    "coinbase": ["coinbase"],
    "okx": ["okx", "okex"],
    "kucoin": ["kucoin"],
    "bybit": ["bybit"],
    "huobi": ["huobi", "htx"],
    "mexc": ["mexc"],
    "trustwallet": ["trust wallet", "trustwallet"],

    # 💳 Finance & Wallets
    "bkash": ["bkash", "b-kash", "bkash code"],
    "nagad": ["nagad", "nagad code"],
    "rocket": ["rocket", "dutch bangla"],
    "upay": ["upay", "upay code"],
    "paypal": ["paypal", "pay pal"],
    "paytm": ["paytm"],
    "cashapp": ["cash app", "cashapp"],
    "wise": ["wise", "transferwise"],

    # 🛒 E-commerce & Delivery
    "amazon": ["amazon", "amzn", "amazon code"],
    "ebay": ["ebay"],
    "aliexpress": ["aliexpress", "ali express"],
    "alibaba": ["alibaba"],
    "daraz": ["daraz", "daraz code"],
    "foodpanda": ["foodpanda", "food panda"],
    "uber": ["uber", "uber code", "uber verification", "uber eats"],
    "pathao": ["pathao", "pathao ride"],

    # 🎮 Gaming & Entertainment
    "netflix": ["netflix", "netflix code"],
    "spotify": ["spotify", "spotify code"],
    "steam": ["steam", "steam guard"],
    "epicgames": ["epic games", "epicgames"],
    "roblox": ["roblox", "roblox code"],
    "riotgames": ["riot", "riot games", "valorant", "league of legends"],
    "garena": ["garena", "free fire", "freefire"],
    "playstation": ["playstation", "psn"],

    # 🎲 Betting & Casino
    "1xbet": ["1xbet", "1x bet"],
    "melbet": ["melbet", "melbet code"],
    "linebet": ["linebet"],
    "bet365": ["bet365"],
    "megapari": ["megapari"],

    # ❤️ Dating
    "tinder": ["tinder", "tinder code"],
    "bumble": ["bumble"],
    "badoo": ["badoo"]
}

def _kw_in_text(kw, text):
    """Whole-word match for latin keywords (so 'ig' does not match 'verification'); substring for other scripts."""
    kw = str(kw).lower()
    if not kw:
        return False
    if kw.isascii():
        pattern = ""
        if kw[0].isalnum(): pattern += r"(?<![a-z0-9])"
        pattern += re.escape(kw)
        if kw[-1].isalnum(): pattern += r"(?![a-z0-9])"
        return re.search(pattern, text) is not None
    return kw in text

def match_service_key(text):
    """Return canonical service key (UPPER) found in text, else None."""
    t = str(text or "").lower().strip()
    if not t:
        return None
    for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
        for kw in keywords:
            if _kw_in_text(kw, t):
                return service_key.upper()
    return None

def msg_hash(text):
    """Short stable hash of an SMS text (used so 2 different SMS with the same code are NOT treated as duplicates)."""
    import hashlib
    return hashlib.md5(re.sub(r"\s+", " ", str(text or "")).strip().encode("utf-8", "ignore")).hexdigest()[:12]

def match_uploaded_service(text):
    """Find a service from the admin-uploaded App emoji list (txt upload / APP emoji) inside the SMS text.
    Returns the premium_apps key (UPPER) or None. Longest whole-word match wins."""
    t = _norm_svc(text)
    if not t:
        return None
    best, best_len = None, 0
    try:
        for key, data in list(bot_settings.get("premium_apps", {}).items()):
            for cand in (key, data.get("name", "")):
                c = _norm_svc(cand)
                if len(c) < 3:
                    continue
                if re.search(r'(?<![a-z0-9])' + re.escape(c) + r'(?![a-z0-9])', t) and len(c) > best_len:
                    best, best_len = str(key).upper(), len(c)
    except Exception:
        return None
    return best

def detect_service(text):
    text_lower = str(text).lower()
    return match_service_key(text_lower) or match_uploaded_service(text_lower)

def _norm_svc(s):
    return re.sub(r'[^a-z0-9]+', ' ', str(s or '').lower()).strip()

def find_premium_app(detected):
    """Exact name match first; otherwise the LONGEST whole-word match (no loose substring bugs)."""
    apps = bot_settings.get("premium_apps", {})
    d = _norm_svc(detected)
    if not d:
        return None
    best, best_len = None, -1
    for key, data in apps.items():
        for cand in (key, data.get("name", "")):
            c = _norm_svc(cand)
            if not c:
                continue
            if c == d or c.replace(" ", "") == d.replace(" ", ""):
                return data
            if re.search(r'(?<![a-z0-9])' + re.escape(c) + r'(?![a-z0-9])', d) and len(c) > best_len:
                best, best_len = data, len(c)
    return best

OTHER_SERVICE_EMOJI_ID = "6064153875290530306"

def get_service_info_html(service_text, msg_text="", otp_template=False):
    s = str(service_text).upper().strip()
    m = str(msg_text).lower().strip()

    detected_service = s
    # The service name/sid itself is more reliable than words inside the SMS body
    sid_key = match_service_key(s)
    if sid_key:
        detected_service = sid_key
    elif m:
        msg_key = match_service_key(m) or match_uploaded_service(m)
        if msg_key:
            detected_service = msg_key

    # admin-uploaded App emojis (txt upload) FIRST, then the built-in App Circle seed
    data = find_premium_app(detected_service)
    if not data:
        data = EMOJI_SEED_APPS.get(str(detected_service).upper().strip())
    if otp_template and not data:
        # OTP template: service name not in the list -> show the fallback emoji in the service's place
        shown = detected_service.title() if len(detected_service) <= 20 else "Message"
        return shown, f'<tg-emoji emoji-id="{OTHER_SERVICE_EMOJI_ID}">📱</tg-emoji>'
    if data:
        full_name = data.get("name") or detected_service.title()
        char = data.get("char", "📱")
        eid = data.get("id")
        if eid: return full_name, f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
        return full_name, char

    if len(detected_service) > 20:
        return "Message", "💬"

    # Unknown service -> use the "Other" emoji if it exists
    other = bot_settings.get("premium_apps", {}).get("OTHER")
    if other and other.get("id"):
        return detected_service.title(), f'<tg-emoji emoji-id="{other["id"]}">{other.get("char","📶")}</tg-emoji>'
    return detected_service.title(), "📱"

def detect_language(text):
    if not text: return "#EN"
    text_str = str(text)

    # ১. Unicode Block দিয়ে নিখুঁত বর্ণমালা শনাক্তকরণ (100% Accurate for scripts)
    if any('\u0600' <= c <= '\u06ff' for c in text_str): return "#AR" # Arabic / Persian / Urdu
    if any('\u0980' <= c <= '\u09ff' for c in text_str): return "#BN" # Bengali
    if any('\u0900' <= c <= '\u097f' for c in text_str): return "#HI" # Hindi / Marathi / Nepali
    if any('\u0a00' <= c <= '\u0a7f' for c in text_str): return "#PA" # Punjabi (Gurmukhi)
    if any('\u0a80' <= c <= '\u0aff' for c in text_str): return "#GU" # Gujarati
    if any('\u0b00' <= c <= '\u0b7f' for c in text_str): return "#OR" # Odia
    if any('\u0b80' <= c <= '\u0bff' for c in text_str): return "#TA" # Tamil
    if any('\u0c00' <= c <= '\u0c7f' for c in text_str): return "#TE" # Telugu
    if any('\u0c80' <= c <= '\u0cff' for c in text_str): return "#KN" # Kannada
    if any('\u0d00' <= c <= '\u0d7f' for c in text_str): return "#ML" # Malayalam
    if any('\u0d80' <= c <= '\u0dff' for c in text_str): return "#SI" # Sinhala
    if any('\u0e00' <= c <= '\u0e7f' for c in text_str): return "#TH" # Thai
    if any('\u0e80' <= c <= '\u0eff' for c in text_str): return "#LO" # Lao
    if any('\u0f00' <= c <= '\u0fff' for c in text_str): return "#BO" # Tibetan
    if any('\u1000' <= c <= '\u109f' for c in text_str): return "#MY" # Burmese (Myanmar)
    if any('\u1200' <= c <= '\u137f' for c in text_str): return "#AM" # Amharic (Ethiopic)
    if any('\u1780' <= c <= '\u17ff' for c in text_str): return "#KM" # Khmer
    if any('\u10a0' <= c <= '\u10ff' for c in text_str): return "#KA" # Georgian
    if any('\u0530' <= c <= '\u058f' for c in text_str): return "#HY" # Armenian
    if any('\u0590' <= c <= '\u05ff' for c in text_str): return "#HE" # Hebrew
    if any('\u0370' <= c <= '\u03ff' for c in text_str): return "#EL" # Greek
    if any('\u0400' <= c <= '\u04ff' for c in text_str): return "#RU" # Russian / Ukrainian (Cyrillic)
    if any('\u4e00' <= c <= '\u9fff' for c in text_str): return "#ZH" # Chinese
    if any('\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff' for c in text_str): return "#JA" # Japanese
    if any('\uac00' <= c <= '\ud7af' for c in text_str): return "#KO" # Korean

    # ২. OTP Keyword দিয়ে ভাষা শনাক্তকরণ (Latin script languages)
    text_lower = text_str.lower()
    
    # Asian / Pacific
    if any(w in text_lower for w in ["kode verifikasi", "jangan bagikan", "rahasia"]): return "#ID" # Indonesian
    if any(w in text_lower for w in ["kod pengesahan", "jangan kongsi"]): return "#MS" # Malay
    if any(w in text_lower for w in ["mã của bạn", "không chia sẻ", "mã xác minh"]): return "#VN" # Vietnamese
    if any(w in text_lower for w in ["ang iyong code", "huwag ibahagi"]): return "#TL" # Tagalog / Filipino
    
    # European / Americas
    if any(w in text_lower for w in ["código", "tu código", "verificación", "no compartas"]): return "#ES" # Spanish
    if any(w in text_lower for w in ["seu código", "código de verificação", "não compartilhe"]): return "#PT" # Portuguese
    if any(w in text_lower for w in ["code secret", "ne partagez pas", "votre code"]): return "#FR" # French
    if any(w in text_lower for w in ["dein code", "bestätigungscode", "nicht teilen"]): return "#DE" # German
    if any(w in text_lower for w in ["il tuo codice", "codice di verifica", "non condividere"]): return "#IT" # Italian
    if any(w in text_lower for w in ["twój kod", "nie udostępniaj", "kod weryfikacyjny"]): return "#PL" # Polish
    if any(w in text_lower for w in ["doğrulama kodu", "paylaşmayın", "onay kodu"]): return "#TR" # Turkish
    if any(w in text_lower for w in ["jouw code", "verificatiecode", "niet delen"]): return "#NL" # Dutch
    if any(w in text_lower for w in ["din kod", "verifieringskod", "dela inte"]): return "#SV" # Swedish
    if any(w in text_lower for w in ["bekræftelseskode", "del ikke"]): return "#DA" # Danish
    if any(w in text_lower for w in ["bekreftelseskode", "ikke del"]): return "#NO" # Norwegian
    if any(w in text_lower for w in ["vahvistuskoodi", "älä jaa"]): return "#FI" # Finnish
    if any(w in text_lower for w in ["váš kód", "ověřovací kód", "nesdílejte"]): return "#CS" # Czech
    if any(w in text_lower for w in ["overovací kód", "nezdieľajte"]): return "#SK" # Slovak
    if any(w in text_lower for w in ["ellenőrző kód", "ne oszd meg"]): return "#HU" # Hungarian
    if any(w in text_lower for w in ["codul tău", "codul de verificare", "nu partaja"]): return "#RO" # Romanian
    if any(w in text_lower for w in ["kontrolni kod", "kod za potvrdu", "ne delite"]): return "#HR" # Croatian/Serbian
    if any(w in text_lower for w in ["код за потвърждение", "не споделяйте"]): return "#BG" # Bulgarian
    if any(w in text_lower for w in ["ваш код", "код підтвердження"]): return "#UK" # Ukrainian
    
    # African
    if any(w in text_lower for w in ["msimbo wako", "usishiriki"]): return "#SW" # Swahili
    if any(w in text_lower for w in ["verifikasiekode", "moenie deel nie"]): return "#AF" # Afrikaans
    
    # ৩. উপরের কোনোটি না মিললে ডিফল্ট
    return "#EN"

def parse_chat_id(text):
    text = text.strip()
    if text.startswith("-100") or (text.startswith("-") and text[1:].isdigit()):
        return text
    if "t.me/" in text:
        parts = text.split("/")
        username = parts[-1]
        if username: return "@" + username if not username.startswith("@") else username
    if text.startswith("@"):
        return text
    return "@" + text

def is_admin(user_id):
    return user_id in bot_settings["admins"] or user_id == OWNER_ID

_BOT_ID = {"v": None}
_fj_url_cache = {}
_fj_warned = {}

def get_bot_id():
    if _BOT_ID["v"]:
        return _BOT_ID["v"]
    res = api_call("getMe")
    if isinstance(res, dict) and res.get("ok"):
        _BOT_ID["v"] = res["result"].get("id")
    return _BOT_ID["v"]

def _fj_member_status(ch, user_id):
    """'joined' / 'left' / 'error:<কারণ>' — network ফাঁক হলে একবার আবার চেষ্টা করে।"""
    res = {}
    for _ in range(2):
        res = api_call("getChatMember", {"chat_id": ch, "user_id": user_id})
        if isinstance(res, dict) and res:
            break
        time.sleep(0.3)
    if not isinstance(res, dict):
        res = {}
    if res.get("ok"):
        r = res.get("result") or {}
        st = r.get("status")
        if st in ("left", "kicked"):
            return "left"
        if st == "restricted" and not r.get("is_member", True):
            return "left"
        return "joined"
    desc = str(res.get("description", "no response")).lower()
    if "user not found" in desc or "participant_id_invalid" in desc:
        return "left"
    return "error:" + desc

def _fj_warn_admins(ch, desc):
    """Bot channel চেক করতে না পারলে admin-কে জানায় (প্রতি channel-এ ৩০ মিনিটে একবার)।"""
    if time.time() - _fj_warned.get(ch, 0) < 1800:
        return
    _fj_warned[ch] = time.time()
    print(f"⚠️ [Force Join] {ch} চেক করা যাচ্ছে না: {desc}")
    for rid in get_admin_recipient_ids():
        try:
            send_message(rid, render_body_text(
                f"⚠️ <b>FORCE JOIN WARNING</b>\n\nChannel <code>{html.escape(str(ch))}</code> চেক করা যাচ্ছে না।\n"
                f"কারণ: <code>{html.escape(desc[:150])}</code>\n\n"
                "Bot-কে ওই channel-এর <b>Admin</b> বানান। ততক্ষণ এই channel-এর জন্য user-দের আটকানো হচ্ছে না।"))
        except Exception:
            pass

# ---- Join alert + 7 din er join report ----
_fj_stat_lock = threading.Lock()
_BD_TZ = timezone(timedelta(hours=6))   # Bangladesh time (UTC+6)

def _bd_today():
    return datetime.now(_BD_TZ).strftime("%Y-%m-%d")

def fj_alert_enabled():
    return bool(bot_settings.get("fj_alert_on", True))

def fj_report_data(days=7):
    """[(date_str, count)] aajker din theke pichone `days` din."""
    daily = bot_settings.get("fj_daily", {}) or {}
    out = []
    now = datetime.now(_BD_TZ)
    for i in range(days):
        d = (now - timedelta(days=i)).strftime("%Y-%m-%d")
        out.append((d, int(daily.get(d, 0) or 0)))
    return out

def fj_record_join(user_id, first_name="", username=""):
    """User force join paas korle: 1 ta unique join count + (on thakle) shudhu admin ke alert.
    Ekoi user dobar count hoy na. Admin der count/alert hoy na."""
    try:
        if is_admin(user_id):
            return
        u = get_user(user_id)
        if u.get("fj_joined"):
            return
        today = _bd_today()
        u["fj_joined"] = today
        if db:
            try:
                db.collection('users').document(str(user_id)).update({"fj_joined": today})
            except Exception:
                pass
        with _fj_stat_lock:
            daily = bot_settings.setdefault("fj_daily", {})
            daily[today] = int(daily.get(today, 0) or 0) + 1
            for old in sorted(daily.keys())[:-31]:   # 31 din er beshi purono data muche feli
                daily.pop(old, None)
            today_cnt = daily[today]
        save_db()
        if fj_alert_enabled():
            week = sum(c for _, c in fj_report_data(7))
            uname = f"@{html.escape(username)}" if username else "—"
            msg = (
                f"{PEM['link']} <b>NEW JOIN ALERT</b>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"{PEM['user']} <b>User:</b> {html.escape(first_name or 'Unknown')}\n"
                f"🔗 <b>Username:</b> {uname}\n"
                f"🆔 <b>ID:</b> <code>{user_id}</code>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"📅 <b>Today Joined:</b> {today_cnt}\n"
                f"📊 <b>Last 7 Days:</b> {week}"
            )
            for rid in get_admin_recipient_ids():
                try:
                    send_message(rid, render_body_text(msg))
                except Exception:
                    pass
    except Exception as e:
        print(f"⚠️ [FJ join record] failed: {e}")

def build_fj_report_card():
    """Last 7 din er join report. (rich_html, plain_text, markup)"""
    data = fj_report_data(7)
    total = sum(c for _, c in data)
    today_cnt = data[0][1]
    markup = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "primary"}]]}
    w = _2fa_width(markup)
    lines = ["━━━━━━━━━━━━━━━", f"《 {PEM['link']} <b>JOIN REPORT · 7 DAYS</b> 》", "━━━━━━━━━━━━━━━"]
    rows = ""
    for i, (d, c) in enumerate(data):
        label = d[5:] + (" · TODAY" if i == 0 else "")
        rows += _2fa_row("📅", label, str(c), w)
        lines.append(f"📅 <b>{label}:</b> {c}")
    rows += _2fa_row(PEM['ok'], "TOTAL 7D", str(total), w)
    rows += _2fa_row(PEM['link'], "AVG / DAY", f"{total / 7:.1f}", w)
    lines += ["━━━━━━━━━━━━━━━", f"{PEM['ok']} <b>Total (7 days):</b> {total}", f"📊 <b>Avg / day:</b> {total / 7:.1f}"]
    rich = f"<h2>{PEM['link']} · {bold_unicode('JOIN REPORT')}</h2><table bordered compact>{rows}</table>"
    return rich, render_body_text("\n".join(lines)), markup

def check_force_join(user_id):
    if not bot_settings["fj_on"] or not bot_settings["fj_channels"]: return True
    if is_admin(user_id): return True
    for ch in bot_settings["fj_channels"]:
        st = _fj_member_status(ch, user_id)
        if st == "joined":
            continue
        if st == "left":
            return False
        # error: bot channel-এ admin না / ID ভুল / network — সবাইকে আটকে না দিয়ে admin-কে জানানো হয়
        _fj_warn_admins(ch, st[6:])
    return True

def fj_join_url(ch):
    """Join বাটনের সঠিক URL। @username হলে t.me লিংক; -100 ID হলে saved link / public username / invite link।"""
    ch = str(ch)
    link = (bot_settings.get("fj_links") or {}).get(ch)
    if link:
        return link
    if ch.startswith("@"):
        return f"https://t.me/{ch[1:]}"
    if ch in _fj_url_cache:
        return _fj_url_cache[ch]
    url = ""
    res = api_call("getChat", {"chat_id": ch})
    r = res.get("result") if isinstance(res, dict) and res.get("ok") else {}
    if r.get("username"):
        url = f"https://t.me/{r['username']}"
    elif r.get("invite_link"):
        url = r["invite_link"]
    else:
        res = api_call("exportChatInviteLink", {"chat_id": ch})
        if isinstance(res, dict) and res.get("ok") and isinstance(res.get("result"), str):
            url = res["result"]
    if url.startswith(("http://", "https://")):
        _fj_url_cache[ch] = url
        return url
    return ""

def build_force_join_msg():
    """Force join message -> table card (STEP 1 / STEP 2 / ACCESS) + niche Join / Check Joined button.
    Return (rich_html, plain_text, markup). Table na gele plain_text + markup ager moto jay."""
    kb = []
    for ch in bot_settings["fj_channels"]:
        url = fj_join_url(ch)
        if url:
            kb.append([{"text": "Join Channel", "icon_custom_emoji_id": "5789428375261023681", "url": url, "style": "primary"}])
    kb.append([{"text": "Check Joined", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "check_fj", "style": "success"}])
    markup = {"inline_keyboard": kb}
    plain = render_body_text(
        f"━━━━━━━━━━━━━━━\n《 {PEM['warn']} <b>JOIN REQUIRED</b> 》\n━━━━━━━━━━━━━━━\n"
        f"{PEM['link']} <b>Step 1:</b> Join our channels\n"
        f"{PEM['ok']} <b>Step 2:</b> Tap Check Joined\n━━━━━━━━━━━━━━━\n"
        "<i>Please join our channels to use the bot!</i>")
    w = _2fa_width(markup)
    rows = (
        _2fa_row(PEM['link'], "STEP 1", "JOIN CHANNELS", w)
        + _2fa_row(PEM['ok'], "STEP 2", "CHECK JOINED", w)
        + _2fa_row(PEM['warn'], "ACCESS", "LOCKED", w)
    )
    rich = f"<h2>{PEM['warn']} · {bold_unicode('JOIN REQUIRED')}</h2><table bordered compact>{rows}</table>"
    return rich, plain, markup

def send_force_join_msg(chat_id):
    rich, plain, markup = build_force_join_msg()
    rows = apply_button_config_to_markup(markup).get("inline_keyboard", [])
    _send_rich_otp(chat_id, rich, rows, plain)   # table na gele nijei plain text + button pathay

def _fj_check_with_loading(chat_id, msg_id):
    """'Check Joined' chaple: loading animation (▰▱▱▱▱ -> ▰▰▰▱▱ -> ▰▰▰▰▰ 100%) cholte cholte
    join check hoy. Return (joined, message_id). Join na korle ager join message ta ferot ashe."""
    res = {}
    def _chk():
        try:
            res["ok"] = bool(check_force_join(chat_id))
        except Exception as e:
            print(f"⚠️ [FJ check] failed: {e}")
            res["ok"] = False
    t = threading.Thread(target=_chk, daemon=True)
    t.start()
    mid = msg_id
    for bar, pct in _2FA_LOADING_FRAMES:
        try:
            rich_l, plain_l, markup_l = _build_loading_card_generic("🔗", "🔗", "CHECKING JOIN", bar, pct)
            mid = _2fa_show(chat_id, mid, rich_l, plain_l, markup_l) or mid
        except Exception as e:
            print(f"⚠️ [FJ anim] frame failed: {e}")
            break
        time.sleep(_2FA_FRAME_DELAY)
    t.join(timeout=15)
    joined = res.get("ok", False)
    if not joined:
        try:
            rich, plain, markup = build_force_join_msg()
            if not edit_rich_card(chat_id, mid, rich, markup):
                edit_message(chat_id, mid, plain, reply_markup=markup)
        except Exception as e:
            print(f"⚠️ [FJ anim] restore failed: {e}")
    return joined, mid

def is_user_banned(user_id):
    if is_admin(user_id): return False
    if user_id in user_banned_cache and time.time() - user_banned_cache[user_id]['time'] < 60:
        return user_banned_cache[user_id]['banned']
    banned = False
    if db:
        try:
            doc = db.collection('users').document(str(user_id)).get()
            banned = doc.exists and doc.to_dict().get("banned", False)
        except: pass
    user_banned_cache[user_id] = {'banned': banned, 'time': time.time()}
    return banned

# ==========================================
# Captcha Auto Login & Parsing Core
# ==========================================
def extract_otp_code(text):
    clean_text = re.sub(r'[\u200B-\u200D\uFEFF]', '', str(text))

    # 1. Multi-part OTPs (e.g. 123-456 or 809-761)
    multi_part = re.search(r'(\d{3}[-\s]+\d{3})|(\d{2}[-\s]+\d{2}[-\s]+\d{2})', clean_text)
    if multi_part:
        # হাইফেন (-) থাকলে সেটা রেখে দিবে, কিন্তু স্পেস থাকলে মুছে একসাথে করে দিবে
        return multi_part.group(0).replace(" ", "")

    # 2. Keyword-based extraction
    otp_keywords = ['code', 'is', 'otp', 'pin', 'verification', 'auth', 'কোড', 'رمز', 'your code']
    keywords_pattern = '|'.join(otp_keywords)
    keyword_match = re.search(rf'(?:{keywords_pattern})\s*(?:is|:|-|=)?\s*([a-z0-9]{{4,10}})', clean_text, re.I)
    if keyword_match and keyword_match.group(1).isdigit():
        return keyword_match.group(1)
        
    keyword_match_rev = re.search(rf'([a-z0-9]{{4,10}})\s*(?:is your|is the|কোড)', clean_text, re.I)
    if keyword_match_rev and keyword_match_rev.group(1).isdigit():
        return keyword_match_rev.group(1)

    # 3. Google OTP
    g_match = re.search(r'G-(\d{6})', clean_text, re.IGNORECASE)
    if g_match: return g_match.group(1)

    # 4. Digit sequences fallback
    digit_matches = re.findall(r'(?<!\d)\d{4,8}(?!\d)', clean_text)
    if digit_matches: return digit_matches[0]

    return None

def parse_panel_response(response_text, p_config=None):
    results = []
    p_type = p_config.get("type", "API Panel") if p_config else "API Panel"
    
    n_col_name = p_config.get("num_col_name", "number").lower() if p_config else "number"
    m_col_name = p_config.get("msg_col_name", "message").lower() if p_config else "message"
    n_idx = int(p_config.get("num_col_idx", 1)) - 1 if p_config and p_config.get("num_col_idx") else 1
    m_idx = int(p_config.get("msg_col_idx", 2)) - 1 if p_config and p_config.get("msg_col_idx") else 2

    if p_type == "Auto Captcha Panel":
        try:
            soup = BeautifulSoup(response_text, 'html.parser')
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                if not rows: continue
                
                # 🌟 Option 1 + Smart HTML Detection: কলামের নাম ও ব্যবহারকারীর দেওয়া সিরিয়াল দিয়ে সঠিক পজিশন বের করা
                final_n_idx = n_idx
                final_m_idx = m_idx
                
                # প্রথম রো (Header) চেক করে কলামের আসল সিরিয়াল মিলিয়ে নেওয়া
                header_cells = rows[0].find_all(['th', 'td'])
                for i, cell in enumerate(header_cells):
                    c_text = cell.get_text(strip=True).lower()
                    if n_col_name in c_text: final_n_idx = i
                    if m_col_name in c_text: final_m_idx = i

                for row in rows:
                    cols = row.find_all(['td', 'th'])
                    
                    # হেডার রো (যেখানে সব th থাকে) সেগুলো থেকে ডাটা নিবে না
                    if all(c.name == 'th' for c in cols): continue
                    
                    if len(cols) > max(final_n_idx, final_m_idx):
                        # HTML টেবিল থেকে টেক্সট বের করা
                        num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                        msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)
                        
                        clean_num = re.sub(r'\D', '', num_text)
                        
                        # নাম্বারটা আসলেই ৫-১৮ ডিজিটের কিনা তা নিশ্চিত করা (যাতে উল্টাপাল্টা টেক্সট না আসে)
                        if clean_num and 5 <= len(clean_num) <= 18:
                            otp = extract_otp_code(msg_text)
                            if otp and len(msg_text) > 4:
                                results.append({"number": clean_num, "message": msg_text, "otp": otp})
        except Exception as e:
            pass
    else:
        try:
            data = json.loads(response_text)
            temp_results = []
            
            def process_item(item):
                pot_nums_list = []
                pot_msg = None
                values = []
                
                if isinstance(item, dict):
                    # ১. প্রথমে পরিচিত JSON Key (যেমন: num, phone, sms) দিয়ে খোঁজার চেষ্টা
                    lower_keys = {str(k).lower(): v for k, v in item.items()}
                    for k in ["number", "num", "phone", "msisdn", "sender"]:
                        if k in lower_keys:
                            clean_val = re.sub(r'\D', '', str(lower_keys[k]))
                            if 5 <= len(clean_val) <= 18:
                                if clean_val not in pot_nums_list: pot_nums_list.append(clean_val)
                    for k in ["message", "msg", "sms", "content", "text"]:
                        if k in lower_keys:
                            val = str(lower_keys[k])
                            if len(val) > 4:
                                pot_msg = val
                                break
                    values = list(item.values())
                elif isinstance(item, list):
                    values = item

                # ২. যদি Key দিয়ে না পাওয়া যায়, তবে Smart Blind Scan (সব ভ্যালু চেক করবে)
                for v in values:
                    if isinstance(v, (dict, list)) or v is None: continue
                    v_str = str(v).strip()
                    
                    # Number Detection: 7 থেকে 18 ডিজিট
                    clean_v = re.sub(r'\D', '', v_str)
                    if 7 <= len(clean_v) <= 18 and not re.search(r'[a-zA-Z]', v_str):
                        # Date/Time/IP এড়ানোর লজিক
                        if not re.search(r'\d{4}[-/]\d{2}[-/]\d{2}', v_str) and not re.search(r'\d{2}:\d{2}:\d{2}', v_str) and "." not in v_str:
                            if clean_v not in pot_nums_list:
                                pot_nums_list.append(clean_v)
                    
                    # Message Detection: 5 অক্ষরের বেশি এবং শুধু সংখ্যা নয়
                    if len(v_str) > 4 and not v_str.isdigit():
                        if extract_otp_code(v_str):
                            if pot_msg is None or len(v_str) > len(pot_msg):
                                pot_msg = v_str
                                
                # 🌟 ৩. Multiple Numbers Logic (User Priority > Second Number > First Number)
                pot_num = None
                if pot_nums_list:
                    matched_user_num = None
                    for n in pot_nums_list:
                        # চেক করবে ইউজারের অ্যাসাইন করা নাম্বারের তালিকায় এই নাম্বারটি আছে কি না
                        if n in stex_assigned_numbers or any(n in str(key) for key in stex_assigned_numbers.keys()):
                            matched_user_num = n
                            break
                    
                    if matched_user_num:
                        pot_num = matched_user_num
                    elif len(pot_nums_list) >= 2:
                        pot_num = pot_nums_list[1] # ইউজারের কাছে না থাকলে সরাসরি দ্বিতীয় নাম্বারটি নেবে
                    else:
                        pot_num = pot_nums_list[0]
                            
                if pot_num and pot_msg:
                    otp = extract_otp_code(pot_msg)
                    if otp:
                        temp_results.append({"number": pot_num, "message": pot_msg, "otp": otp})
                        
            def traverse_json(node):
                if isinstance(node, list):
                    if len(node) > 0 and not isinstance(node[0], (dict, list)):
                        # It's a flat list representing one record
                        process_item(node)
                    for child in node:
                        if isinstance(child, (dict, list)):
                            traverse_json(child)
                elif isinstance(node, dict):
                    process_item(node)
                    for val in node.values():
                        if isinstance(val, (dict, list)):
                            traverse_json(val)

            traverse_json(data)
            
            # Remove duplicates
            seen = set()
            for r in temp_results:
                uid = f"{r['number']}_{r['otp']}_{msg_hash(r['message'])}"
                if uid not in seen:
                    seen.add(uid)
                    results.append(r)
        except: pass
        
    return results

# 🌟 Advanced Automated Background Captcha Solver 🌟
def attempt_auto_login(p, idx):
    login_url = p.get("login_url", "").strip()
    if not login_url.startswith("http"):
        login_url = "http://" + login_url
        
    if not login_url.lower().endswith('/login') and not login_url.lower().endswith('.php'):
        login_url = f"{login_url.rstrip('/')}/login"
        
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    })
    
    try:
        res = session.get(login_url, timeout=15)
        soup = BeautifulSoup(res.text, 'html.parser')
        all_text = res.text
        
        # 1. SOLVE CAPTCHA (Exact bot 3.py logic)
        captcha_match = re.search(r'(\d+\s*[\+\-\*]\s*\d+)\s*[=\?:]', all_text)
        if not captcha_match:
            captcha_match = re.search(r'what is\s*(\d+\s*[\+\-\*]\s*\d+)', all_text, re.I)
        if not captcha_match:
            elements = soup.find_all(["label", "div", "span", "p", "strong"])
            for el in elements:
                txt = el.get_text(separator=" ", strip=True)
                if any(op in txt for op in ["+", "-", "*"]):
                    m = re.search(r'(\d+\s*[\+\-\*]\s*\d+)', txt)
                    if m:
                        captcha_match = m
                        break
                        
        captcha_text = captcha_match.group(1) if captcha_match else "0 + 0"
        answer = "0"
        m2 = re.search(r'(\d+)\s*([\+\-\*])\s*(\d+)', captcha_text)
        if m2:
            a, op, b = int(m2.group(1)), m2.group(2), int(m2.group(3))
            if op == '+': answer = str(a + b)
            elif op == '-': answer = str(a - b)
            elif op == '*': answer = str(a * b)

        # 2. FIND FORM
        form = soup.find("form")
        if not form:
            p["login_status"] = "❌ No login form found"
            return False
            
        action = form.get("action")
        from urllib.parse import urljoin
        post_url = urljoin(login_url, action) if action else login_url

        form_data = {}
        for hidden in form.find_all("input", type="hidden"):
            name = hidden.get("name")
            if name: form_data[name] = hidden.get("value") or ""
        
        user_input = form.find("input", {"name": re.compile(r"user|email|id", re.I)}) or \
                     form.find("input", {"type": "text", "placeholder": re.compile(r"user|email", re.I)}) or \
                     form.find("input", {"type": "text"})
                     
        pass_input = form.find("input", {"name": re.compile(r"pass", re.I)}) or \
                     form.find("input", {"type": "password"})
                     
        captcha_input = form.find("input", {"placeholder": re.compile(r"answer|ans|code|verification|value|captcha", re.I)}) or \
                        form.find("input", {"name": re.compile(r"ans|captcha|ver|code", re.I)})
        
        user_field = user_input.get("name") if user_input else "username"
        pass_field = pass_input.get("name") if pass_input else "password"
        captcha_field = captcha_input.get("name") if captcha_input else "answer"

        form_data[user_field] = p.get("username", "")
        form_data[pass_field] = p.get("password", "")
        if captcha_field:
            form_data[captcha_field] = answer

        # 3. SUBMIT
        # Some panels reject non-browser login requests with 403 Forbidden.
        # Send the same navigation context a browser would send.
        session.headers.update({
            "Referer": login_url,
            "Origin": "/".join(login_url.split("/")[:3]),
        })
        login_req = session.post(
            post_url,
            data=form_data,
            allow_redirects=True,
            timeout=15,
        )
        
        # 4. VERIFY (Exact bot 3.py check logic)
        msg_link = p.get("msg_link", "").strip()
        if not msg_link.startswith("http") and msg_link != "":
            msg_link = "http://" + msg_link
            
        check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"
        
        check_res = session.get(check_url, timeout=10)
        
        if 'logout' in login_req.text.lower() or 'logout' in check_res.text.lower() or 'sms reports' in check_res.text.lower() or 'dashboard' in check_res.text.lower() or 'cdrs' in check_res.text.lower():
            panel_sessions[idx] = session
            p["login_status"] = "✅ Active & Fetching"
            return True
        else:
            # এখানে ফেইল হলে অংক কী পেয়েছিল তা দেখা যাবে
            p["login_status"] = f"❌ Login Failed (Math: {captcha_text} = {answer})"
            return False
            
    except Exception as e:
        p["login_status"] = f"❌ Error: {str(e)[:20]}"
        
    return False

def count_panel_otp(p):
    """Count one received OTP for a panel (lifetime total + today)."""
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        if p.get("otp_day") != today:
            p["otp_day"] = today
            p["otp_today"] = 0
        p["otp_total"] = int(p.get("otp_total", 0) or 0) + 1
        p["otp_today"] = int(p.get("otp_today", 0) or 0) + 1
    except Exception:
        pass

def count_source_otp(source):
    """Count one received OTP for the Stex / Voltx API (lifetime total + today)."""
    try:
        stats = bot_settings.setdefault("source_stats", {})
        st = stats.setdefault(source, {})
        today = datetime.now().strftime("%Y-%m-%d")
        if st.get("otp_day") != today:
            st["otp_day"] = today
            st["otp_today"] = 0
        st["otp_total"] = int(st.get("otp_total", 0) or 0) + 1
        st["otp_today"] = int(st.get("otp_today", 0) or 0) + 1
    except Exception:
        pass

def _active_panel_reset_items():
    """Reset করার মতো সব Active panel / API: [(kind, ref, name)]"""
    items = []
    for i, p in enumerate(bot_settings.get("panels", [])):
        if p.get("status") == "ON":
            items.append(("p", i, str(p.get("name", "Panel"))))
    for label, keys_name in (("Stex", "stex_keys"), ("Voltx", "voltx_keys"), ("Zenex", "zenex_keys"), ("Ivas", "ivas_keys"), ("Universal", "univ_keys")):
        if bot_settings.get(keys_name):
            items.append(("s", label, label))
    return items

def _zero_panel_counts(p):
    p["otp_total"] = 0
    p["otp_today"] = 0
    p["otp_day"] = datetime.now().strftime("%Y-%m-%d")

def reset_active_panel_counts(kind="all", ref=None):
    """Active Panels-এর OTP count (Total + Today) 0 করে এবং DB-তে save করে।"""
    if kind == "all":
        for p in bot_settings.get("panels", []):
            _zero_panel_counts(p)
        bot_settings["source_stats"] = {}
    elif kind == "p":
        panels = bot_settings.get("panels", [])
        if isinstance(ref, int) and 0 <= ref < len(panels):
            _zero_panel_counts(panels[ref])
    elif kind == "s":
        bot_settings.setdefault("source_stats", {})[str(ref)] = {
            "otp_total": 0, "otp_today": 0, "otp_day": datetime.now().strftime("%Y-%m-%d")}
    save_db()

def build_active_panels_ui():
    """Admin view: every panel / API that is ON (agent panels + Stex + Voltx), with OTPs received from each."""
    today = datetime.now().strftime("%Y-%m-%d")
    panels = bot_settings.get("panels", [])
    active = [p for p in panels if p.get("status") == "ON"]
    off_count = len(panels) - len(active)

    rows = []   # (total, today, name, has_problem)
    for p in active:
        total = int(p.get("otp_total", 0) or 0)
        today_cnt = int(p.get("otp_today", 0) or 0) if p.get("otp_day") == today else 0
        bad = str(p.get("login_status", "")).startswith("❌")
        rows.append((total, today_cnt, str(p.get("name", "Panel")), bad))

    # Stex / Voltx APIs: active when at least one key is added (Voltx also needs its ON switch)
    src_stats = bot_settings.get("source_stats", {})
    for label, keys_name, is_on in (
        ("Stex", "stex_keys", True),
        ("Voltx", "voltx_keys", bool(bot_settings.get("voltx_on", True))),
        ("Zenex", "zenex_keys", True),
        ("Ivas", "ivas_keys", True),
        ("Universal", "univ_keys", True),
    ):
        has_keys = bool(bot_settings.get(keys_name))
        if has_keys and is_on:
            st = src_stats.get(label, {})
            total = int(st.get("otp_total", 0) or 0)
            today_cnt = int(st.get("otp_today", 0) or 0) if st.get("otp_day") == today else 0
            rows.append((total, today_cnt, label, False))
        elif has_keys and not is_on:
            off_count += 1
    rows.sort(key=lambda r: (-r[0], r[2].lower()))

    lines = [f"📡 <b>ACTIVE PANELS ({len(rows)})</b>", "━━━━━━━━━━━━━━━━━━"]
    if not rows:
        lines.append("<i>No active panel found.</i>")
    else:
        for total, today_cnt, name, bad in rows:
            icon = "🔴" if bad else "🟢"
            lines.append(f"{icon} <b>{html.escape(name)}</b> - {total}  <i>(Today {today_cnt})</i>")
        lines.append("━━━━━━━━━━━━━━━━━━")
        lines.append(f"📊 Total OTP: <b>{sum(r[0] for r in rows)}</b>")
    if off_count:
        lines.append(f"⚪ OFF panels: {off_count}")
    if any(r[3] for r in rows):
        lines.append("🔴 = login/session problem")

    kb = {"inline_keyboard": [
        [{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "active_panels", "style": "success"},
         {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}],
        [{"text": "Reset All", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "apr_ask", "style": "danger"},
         {"text": "Reset One", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "apr_menu", "style": "primary"}]
    ]}
    return render_body_text("\n".join(lines)), kb

def _panel_baseline_key(p):
    """Stable identity of a panel (NOT its list index - indexes get reused after delete/add)."""
    ident = p.get("full_api_url") or p.get("api_url") or p.get("msg_link") or p.get("login_url") or ""
    return "panel_" + msg_hash(f"{p.get('name','')}|{ident}|{p.get('type','')}")

def panel_monitor_thread():
    global processed_otps, recent_traffic, panel_sessions
    while True:
        try:
            for idx, p in enumerate(bot_settings.get("panels", [])):
                # 🌟 Panel OFF -> forget its baseline, so when it is turned ON again the OTPs that arrived
                # meanwhile are treated as OLD (marked as seen, never forwarded)
                if p.get("status") != "ON":
                    _otp_baseline_done.discard(_panel_baseline_key(p))
                if p.get("status") == "ON":
                    
                    if p.get("type") == "Auto Captcha Panel":
                        sess = panel_sessions.get(idx)
                        
                        if not sess:
                            now = time.time()
                            if now - p.get("last_login_attempt", 0) < 30: 
                                continue 
                            p["last_login_attempt"] = now
                            
                            success = attempt_auto_login(p, idx)
                            save_db() # Save login status text to show in settings
                            if not success:
                                continue 
                            sess = panel_sessions.get(idx)
                            
                        try:
                            # 🌟 auto sessions with sAjaxSource and Fallback HTML Parser
                            parsed_data, res_text = fetch_cpt_panel_cdrs(p, sess, p["msg_link"])
                            p["login_status"] = "✅ Active & Fetching"
                        except Exception as e:
                            p["login_status"] = "❌ Session Expired (Retrying...)"
                            del panel_sessions[idx]
                            save_db()
                            continue

                    elif p.get("api_url") or p.get("full_api_url"): 
                        full_url = p.get("full_api_url", "").strip()
                        url = p.get("api_url", "").strip()
                        token = p.get("token", "").strip()
                        if not full_url and not url: continue
                        
                        urls_to_try = []
                        if full_url:
                            urls_to_try.append(full_url)
                        else:
                            if "{token}" in url or "{key}" in url:
                                urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                            elif "token=" in url or "key=" in url:
                                urls_to_try.append(url)
                            else:
                                sep = '&' if '?' in url else '?'
                                urls_to_try.append(f"{url}{sep}token={token}")
                                urls_to_try.append(f"{url}{sep}key={token}&start=0")
                                urls_to_try.append(f"{url}{sep}key={token}")
                            
                        parsed_data = []
                        # 🌟 Browser Bypass (403 Forbidden Fix)
                        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                        for try_url in urls_to_try:
                            try:
                                res = requests.get(try_url, headers=headers, timeout=10)
                                parsed_data = parse_panel_response(res.text, p)
                                if parsed_data:
                                    if not full_url and try_url != url and token:
                                        p["api_url"] = try_url.replace(token, "{token}")
                                        save_db()
                                    break
                            except: continue
                        if not parsed_data: continue
                    else:
                        continue
                    
                    if p.get("type") != "Auto Captcha Panel":
                        limit = p.get("records", 0)
                        if limit > 0: parsed_data = parsed_data[:limit]
                        
                    _bk = _panel_baseline_key(p)
                    _first_pass = _bk not in _otp_baseline_done   # first fetch after bot start = OLD otps -> do not forward
                    _otp_baseline_done.add(_bk)
                    _seen_in_batch = Counter()
                    for item in parsed_data:
                        num = item["number"]
                        otp = item["otp"]
                        msg_text = item["message"]
                        _base_id = f"{num}_{otp}_{msg_hash(msg_text)}"
                        unique_id = f"{_base_id}_{_seen_in_batch[_base_id]}"
                        _seen_in_batch[_base_id] += 1
                        
                        if unique_id not in processed_otps:
                            processed_otps.add(unique_id)
                            if len(processed_otps) > 20000:
                                processed_otps.clear(); _otp_baseline_done.clear(); _first_pass = True
                            if _first_pass:
                                continue
                                 
                            char, iso = get_flag_and_code(num)
                            app_name = detect_service(msg_text) or p.get("name", "Panel")
                            app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, otp_template=True)
                            current_time = time.time()
                            
                            recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": num,
                                "time": current_time
                            })
                            count_panel_otp(p)
                            # 🌟 শুধু লোকাল ফাইলে সেভ করবে, Firestore এ অহেতুক Write করবে না!
                            save_local_db_async()
                                 
                            display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                            masked = mask_number(display_num)
                            lang = detect_language(msg_text)
                            
                            _fw_send_otp_async(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num, lang, otp)
                            
                            owners = find_otp_owners(num)
                            for owner_id in owners:
                                reward = get_otp_reward_limited(owner_id, app_name, num)
                                if reward > 0:
                                    credit_otp_reward_fast(owner_id, reward)
                                _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward if reward > 0 else 0, reward > 0, lang=lang, service=app_full_name)
                                _post_otp_tasks_async(owner_id, app_name, num, reward if reward > 0 else 0)
        except Exception as e:
            pass
        time.sleep(5) 


# ==========================================
# Console SMS -> OTP Group Forward (Stex / Voltx)
# ==========================================
console_fw_queue = queue.Queue(maxsize=500)
console_getnum_errors = {}

def note_getnum_result(chat_id, source, query, resp_data):
    try:
        if resp_data.get("meta", {}).get("code") != 200 or not resp_data.get("data"):
            reason = str(resp_data.get("meta", {}).get("message") or resp_data.get("message") or resp_data)[:150]
            console_getnum_errors[chat_id] = reason
            print(f"[GETNUM] {source} range={query} FAILED -> {resp_data}")
    except Exception as e:
        print(f"[GETNUM] log error {e}")


def build_fw_button_rows(fw):
    rows = []
    temp_row = []
    styles = ["danger", "success", "primary"]
    for i, btn in enumerate(fw.get("buttons", [])):
        b_obj = {"text": btn["text"], "url": btn["url"], "style": styles[i % 3]}
        if "icon_custom_emoji_id" in btn: b_obj["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
        temp_row.append(b_obj)
        if len(temp_row) == 2:
            rows.append(temp_row)
            temp_row = []
    if temp_row: rows.append(temp_row)
    return rows

# ------------------------------------------
# Console forward: premium flag / service emoji (IDs from Flag_Emojis.txt + App_Circle.txt,
# stored in EMOJI_SEED_FLAGS / EMOJI_SEED_APPS). These are used FIRST for the console OTP
# message, so the flag + service always show as premium custom emoji.
# ------------------------------------------
def console_flag_html(range_str):
    """Returns (flag_html, iso) for a console range, longest country-code prefix first."""
    clean = re.sub(r"\D", "", str(range_str or ""))
    for source in (EMOJI_SEED_FLAGS, bot_settings.get("premium_flags", {})):
        for code in sorted(source.keys(), key=len, reverse=True):
            if clean.startswith(code):
                data = source[code]
                eid = data.get("id")
                char = data.get("char", "🌍")
                iso = data.get("iso", "XX")
                if eid:
                    return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>', iso
                return char, iso
    return "🌍", "XX"

def console_service_info(sid):
    """Returns (service_name, service_emoji_html) using the App Circle premium emoji first."""
    key = str(sid or "").upper().strip()
    canon = match_service_key(key)
    # admin-uploaded custom service emoji FIRST (normal OTP path-এর মতোই), তারপর built-in App Circle
    custom = find_premium_app(canon or key)
    if custom and custom.get("id"):
        return custom.get("name") or key.title(), f'<tg-emoji emoji-id="{custom["id"]}">{custom.get("char", "📱")}</tg-emoji>'
    data = EMOJI_SEED_APPS.get(key)
    if not data and canon:
        data = EMOJI_SEED_APPS.get(canon.upper())
    if not data:
        norm = _norm_svc(key)
        for k, d in EMOJI_SEED_APPS.items():
            if _norm_svc(k) == norm or _norm_svc(d.get("name", "")) == norm:
                data = d
                break
    if data and data.get("id"):
        return data.get("name") or key.title(), f'<tg-emoji emoji-id="{data["id"]}">{data.get("char", "📱")}</tg-emoji>'
    # unknown service: normal lookup, and if that gives no premium emoji use the "Other" circle
    name, emoji_html = get_service_info_html(sid)
    if "<tg-emoji" not in str(emoji_html):
        other = EMOJI_SEED_APPS.get("OTHER")
        if other and other.get("id"):
            emoji_html = f'<tg-emoji emoji-id="{other["id"]}">{other.get("char", "📶")}</tg-emoji>'
    return name, emoji_html

# ==========================================
# Console "New Number" button -> admin editable (Name / Color / Emoji)
# Admin: System > Console OTP Forward > New Number Button
# ==========================================
CONSOLE_BTN_DEFAULTS = {
    "new": {"name": "New Number", "style": "primary", "emoji": "5337132498965010628"},
}
CONSOLE_COLOR_NAMES = {"success": "Green", "danger": "Red", "primary": "Blue", "normal": "Normal"}

def get_console_btn(key="new"):
    cfg = dict(CONSOLE_BTN_DEFAULTS[key])
    cfg.update((bot_settings.get("console_btn", {}) or {}).get(key, {}))
    return cfg

def apply_console_btn_style(key, btn):
    """Put the admin-chosen name / emoji / color on a console button dict."""
    cfg = get_console_btn(key)
    name = str(cfg.get("name") or "").strip()
    if name:
        btn["text"] = name
    emo = str(cfg.get("emoji") or "")
    if emo.isdigit():
        btn["icon_custom_emoji_id"] = emo
    else:
        btn.pop("icon_custom_emoji_id", None)
    if cfg.get("style") and cfg["style"] != "normal":
        btn["style"] = cfg["style"]
    else:
        btn.pop("style", None)
    return btn

def console_btn_text():
    cfg = get_console_btn("new")
    emo = str(cfg.get("emoji") or "")
    emo_txt = f'<tg-emoji emoji-id="{emo}">⭐</tg-emoji>' if emo.isdigit() else "None"
    return render_body_text(
        "🔘 <b>New Number Button</b>\n\n"
        "Console OTP মেসেজের নিচে যে <b>New Number</b> বাটনটি যায়, তার নাম / emoji / রং এখান থেকে বদলান।\n"
        "নতুন সেটিং পরের console OTP মেসেজ থেকে কাজ করবে।\n\n"
        f"✏️ Name: <b>{html.escape(str(cfg.get('name')))}</b>\n"
        f"🎨 Color: <b>{CONSOLE_COLOR_NAMES.get(cfg.get('style'), 'Normal')}</b>\n"
        f"✨ Emoji: {emo_txt}"
    )

def console_btn_keyboard():
    return {"inline_keyboard": [
        [{"text": "Green", "callback_data": "cbtn_col_success", "style": "success"},
         {"text": "Red", "callback_data": "cbtn_col_danger", "style": "danger"}],
        [{"text": "Blue", "callback_data": "cbtn_col_primary", "style": "primary"},
         {"text": "Normal", "callback_data": "cbtn_col_normal"}],
        [{"text": "Set Name", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "cbtn_name", "style": "primary"}],
        [{"text": "Set Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "cbtn_emo", "style": "primary"},
         {"text": "Remove Emoji", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "cbtn_noemo", "style": "danger"}],
        [{"text": "Preview", "icon_custom_emoji_id": "5463352748751753567", "callback_data": "cbtn_preview", "style": "success"},
         {"text": "Reset", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "cbtn_reset", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "console_fw_menu", "style": "danger"}],
    ]}

def _is_number_bot_btn(btn):
    """True for the admin-added 'Number / Number Bot' button (removed from console OTP messages,
    because the 'New Number' button already opens the bot and gets a number)."""
    txt = str(btn.get("text", "")).lower()
    url = str(btn.get("url", "")).lower()
    bot = str(BOT_USERNAME or "").lstrip("@").lower()
    if bot and re.search(r"t\.me/" + re.escape(bot) + r"(?:[/?#]|$)", url):
        return True
    if re.search(r"number|নম্বর|নাম্বার", txt) and "channel" not in txt:
        return True
    return False

def build_console_button_rows(fw, new_number_btn):
    """Console OTP buttons (under the OTP-copy button): [Main Channel] [New Number].
    Any other admin buttons (except the removed number-bot one) are kept below."""
    styles = ["danger", "success", "primary"]
    kept = [b for b in fw.get("buttons", []) if b.get("text") and b.get("url") and not _is_number_bot_btn(b)]
    # Main Channel first (stable sort keeps the admin's order otherwise)
    kept.sort(key=lambda b: 0 if re.search(r"main|channel|চ্যানেল", str(b["text"]).lower()) else 1)
    objs = []
    for i, btn in enumerate(kept):
        o = {"text": btn["text"], "url": btn["url"], "style": styles[i % 3]}
        if "icon_custom_emoji_id" in btn: o["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
        objs.append(o)
    rows = []
    first_row = []
    if objs: first_row.append(objs.pop(0))
    if new_number_btn: first_row.append(copy.deepcopy(new_number_btn))
    if first_row: rows.append(first_row)
    for i in range(0, len(objs), 2):
        rows.append(objs[i:i + 2])
    return rows

# Short names shown in the console OTP message in place of the service emoji.
# Add / change entries here (key = SERVICE NAME in UPPER case).
SERVICE_SHORT_NAMES = {
    "FACEBOOK": "FB", "WHATSAPP": "WA", "TELEGRAM": "TG", "WHATSAPP BUSINESSES": "WAB",
    "IMO": "IMO", "INSTAGRAM": "IG", "APPLE": "APL", "GOOGLE": "GG", "MICROSOFT": "MS",
    "TEAMS": "MST", "TIKTOK": "TT", "BKASH": "BK", "ROCKET": "RKT", "BYBIT": "BB",
    "BINANCE": "BNB", "MELBET": "MB", "SNAPCHAT": "SC", "UBER": "UBR", "PAYPAL": "PP",
    "DISCORD": "DC", "AMAZON": "AMZ", "VIBER": "VB", "LINKEDIN": "LI", "LINE": "LINE",
    "WECHAT": "WC", "TWITTER": "TW", "REDDIT": "RD", "PINTEREST": "PIN", "TWITCH": "TWH",
    "ZOOM": "ZM", "SIGNAL": "SIG", "SLACK": "SL", "SKYPE": "SKP", "NETFLIX": "NF",
    "SPOTIFY": "SPT", "AMAZON PRIME": "APV", "HOICHOI": "HC", "DARAZ": "DRZ",
    "FOODPANDA": "FP", "PATHAO": "PTH", "ALIEXPRESS": "ALI", "SHOPEE": "SHP",
    "PAYONEER": "PYR", "WISE": "WISE", "CHATGPT": "GPT", "NOTION": "NTN", "GITHUB": "GH",
    "CANVA": "CNV", "FIGMA": "FGM", "UPWORK": "UW", "FIVERR": "FVR", "YAHOO": "YH",
    "DROPBOX": "DBX", "COURSERA": "CRS", "DUOLINGO": "DUO", "HSBC": "HSBC", "1XBET": "1X",
}

def console_service_short(sid, full_name=""):
    """Short service name (e.g. FB, WA, IG) for the console OTP message."""
    for cand in (sid, full_name):
        key = str(cand or "").upper().strip()
        if key in SERVICE_SHORT_NAMES:
            return SERVICE_SHORT_NAMES[key]
        canon = match_service_key(key)
        if canon and canon.upper() in SERVICE_SHORT_NAMES:
            return SERVICE_SHORT_NAMES[canon.upper()]
    words = re.sub(r"[^A-Za-z0-9 ]", " ", str(full_name or sid or "")).split()
    if not words:
        return "SMS"
    if len(words) > 1:
        return "".join(w[0] for w in words[:3]).upper()
    return words[0][:3].upper()

def build_console_forward(source, range_str, sid, msg):
    otp = extract_otp_code(msg)
    if not otp:
        return None
    flag_html, iso = console_flag_html(range_str)
    app_full_name, service_html = console_service_info(sid)
    lang = detect_language(msg)
    display_range = f"+{range_str}XXX"
    new_number_btn = None
    if BOT_USERNAME:
        _rng, _srv_key, _panel = find_service_range(app_full_name, range_str)
        use_rng = (_rng or range_str)[:9]
        srv_token = re.sub(r"[^A-Za-z0-9]", "", str(_srv_key or app_full_name))[:30] or "ANY"
        tag = {"v": "VTX", "z": "ZNX"}.get(source, "STXR")
        link = f"https://t.me/{str(BOT_USERNAME).lstrip('@')}?start=getnum_{tag}_{srv_token}_{use_rng}"
        new_number_btn = apply_console_btn_style("new", {"text": "New Number", "url": link})
    return {"app_full_name": app_full_name, "service_html": service_html, "flag_html": flag_html, "iso": iso,
            "display_range": display_range, "lang": lang, "otp": otp, "new_number_btn": new_number_btn}

console_fw_recent = {}

def get_console_fw_services():
    svcs = bot_settings.get("console_fw_services")
    if not isinstance(svcs, dict) or not svcs:
        svcs = {"FACEBOOK": True, "INSTAGRAM": True, "WHATSAPP": True, "TELEGRAM": True}
        bot_settings["console_fw_services"] = svcs
    return svcs

def resolve_console_service(sid, msg):
    """Canonical service (UPPER) of a console hit. The API's sid wins over words in the SMS body."""
    key = match_service_key(sid)
    if key:
        return key
    sid_l = str(sid or "").lower()
    for name in get_console_fw_services():
        if _kw_in_text(name.lower(), sid_l):
            return name
    return match_service_key(msg)

CONSOLE_SOURCE_NAMES = {"s": "Stex", "v": "Voltx", "z": "Zenex"}

def console_source_on(source):
    """Per-panel console forward switch (s=Stex, v=Voltx, z=Zenex). Default ON."""
    d = bot_settings.get("console_fw_sources")
    if not isinstance(d, dict):
        return True
    return bool(d.get(source, True))

def enqueue_console_forward(source, range_str, sid, msg):
    if not bot_settings.get("console_fw_on", True):
        return
    if not console_source_on(source):
        return   # this panel's console forward is switched OFF
    svc = resolve_console_service(sid, msg)
    if not svc or not get_console_fw_services().get(svc, False):
        return  # only enabled services (default: Facebook, Instagram, WhatsApp, Telegram)
    sid = svc
    if not bot_settings.get("fw_groups"):
        print("[CONSOLE-FW] no OTP group (fw_groups) configured - nothing to forward to")
        return
    # skip exact duplicates (same range + service + message) seen in the last 5 minutes
    now = time.time()
    dedupe_key = f"{source}|{range_str}|{sid}|{msg}"
    for k in [k for k, t in console_fw_recent.items() if now - t > 300]:
        console_fw_recent.pop(k, None)
    if dedupe_key in console_fw_recent:
        return
    console_fw_recent[dedupe_key] = now
    try:
        console_fw_queue.put_nowait((now, source, range_str, sid, msg))
    except queue.Full:
        pass

def _strip_custom_emoji_text(text, only_ids=None):
    """Replace <tg-emoji> tags with their plain fallback character (all, or only the given ids)."""
    def repl(m):
        if only_ids is not None and m.group(1) not in only_ids:
            return m.group(0)
        return m.group(2)
    return re.sub(r'<tg-emoji emoji-id="(\d+)">(.*?)</tg-emoji>', repl, str(text), flags=re.S)

def _strip_kb_icons(kb, only_ids=None):
    clean = copy.deepcopy(kb)
    for row in clean:
        for btn in row:
            if only_ids is None or str(btn.get("icon_custom_emoji_id")) in only_ids:
                btn.pop("icon_custom_emoji_id", None)
    return clean

emoji_valid_cache = {}

def find_invalid_custom_emoji(ids):
    """Ask Telegram which custom emoji ids really exist; returns the set of ids that do NOT."""
    ids = {str(i) for i in ids if i}
    unknown = [i for i in ids if i not in emoji_valid_cache]
    for start in range(0, len(unknown), 200):
        chunk = unknown[start:start + 200]
        try:
            res = api_call("getCustomEmojiStickers", {"custom_emoji_ids": chunk})
        except Exception:
            res = {}
        if isinstance(res, dict) and res.get("ok"):
            found = {str(st.get("custom_emoji_id")) for st in res.get("result", [])}
            for i in chunk:
                emoji_valid_cache[i] = i in found
                if i not in found:
                    print(f"[EMOJI] invalid custom emoji id {i} (fix it in Premium Emoji settings)")
        else:
            # the whole batch was rejected -> test every id on its own to find the bad one(s)
            for i in chunk:
                try:
                    r = api_call("getCustomEmojiStickers", {"custom_emoji_ids": [i]})
                except Exception:
                    continue
                if isinstance(r, dict) and r.get("ok"):
                    ok_id = any(str(st.get("custom_emoji_id")) == i for st in r.get("result", []))
                    emoji_valid_cache[i] = ok_id
                    if not ok_id:
                        print(f"[EMOJI] invalid custom emoji id {i} (fix it in Premium Emoji settings)")
                elif isinstance(r, dict) and r.get("error_code") == 400:
                    emoji_valid_cache[i] = False
                    print(f"[EMOJI] invalid custom emoji id {i}: {r.get('description')}")
    return {i for i in ids if emoji_valid_cache.get(i) is False}

def sanitize_custom_emoji(text, kb):
    """Drop only the invalid custom emoji (text + button icons) so the rest still shows."""
    ids = set(re.findall(r'emoji-id="(\d+)"', str(text)))
    for row in kb:
        for btn in row:
            if btn.get("icon_custom_emoji_id"):
                ids.add(str(btn["icon_custom_emoji_id"]))
    bad = find_invalid_custom_emoji(ids)
    if not bad:
        return text, kb
    return _strip_custom_emoji_text(text, bad), _strip_kb_icons(kb, bad)

def safe_edit_message(chat_id, msg_id, text, kb):
    """Edit a message with an inline keyboard; if Telegram rejects it (bad emoji id / bad url) retry with
    fewer extras, and as a last resort replace the message. Returns the final message_id (or None)."""
    kb = copy.deepcopy(kb) if kb else []
    def _no_bad_urls(rows):
        clean = []
        for row in rows:
            r = [b for b in row if not ("url" in b and not re.match(r"^(https?://|tg://)", str(b.get("url", ""))))]
            if r: clean.append(r)
        return clean
    try:
        _s_text, _s_kb = sanitize_custom_emoji(text, kb)
    except Exception as e:
        print(f"[EDIT] emoji check error: {e}")
        _s_text, _s_kb = text, kb
    variants = [
        (text, kb),
        (_s_text, _no_bad_urls(_s_kb)),
        (text, _no_bad_urls(kb)),
        (_strip_custom_emoji_text(text), _no_bad_urls(kb)),
        (_strip_custom_emoji_text(text), _strip_kb_icons(_no_bad_urls(kb))),
    ]
    for level, (t, k) in enumerate(variants):
        res = edit_message(chat_id, msg_id, t, reply_markup={"inline_keyboard": k})
        if isinstance(res, dict) and res.get("ok"):
            return msg_id
        desc = str((res or {}).get("description", "")) if isinstance(res, dict) else ""
        if "not modified" in desc.lower():
            return msg_id
        print(f"[EDIT] level {level} failed: {desc}")
    # last resort: replace the stuck message with a fresh one
    try: delete_message(chat_id, msg_id)
    except Exception: pass
    t, k = variants[-1]
    res = send_message(chat_id, t, reply_markup={"inline_keyboard": k})
    try: return res["result"]["message_id"]
    except Exception: return None

def send_console_message(chat_id, text, kb):
    """Send to the OTP group. Premium emoji are tried FIRST exactly like the normal OTP path;
    only if Telegram rejects the message do we strip things step by step (and log why)."""
    orig_text, orig_kb = text, kb
    variants = [("as is", orig_text, orig_kb)]
    try:
        s_text, s_kb = sanitize_custom_emoji(orig_text, orig_kb)   # strips only ids Telegram says do not exist
        if (s_text, s_kb) != (orig_text, orig_kb):
            variants.append(("invalid ids removed", s_text, s_kb))
    except Exception as e:
        print(f"[CONSOLE-FW] emoji check error: {e}")
    variants += [
        ("button icons removed", orig_text, _strip_kb_icons(orig_kb)),
        ("text emoji removed", _strip_custom_emoji_text(orig_text), orig_kb),
        ("all custom emoji removed", _strip_custom_emoji_text(orig_text), _strip_kb_icons(orig_kb)),
    ]
    level = 0
    flood_retries = 0
    while level < len(variants):
        name, cur_text, cur_kb = variants[level]
        res = send_message(chat_id, cur_text, reply_markup={"inline_keyboard": cur_kb})
        if isinstance(res, dict) and res.get("ok"):
            if level:
                print(f"[CONSOLE-FW] sent after fallback: {name}")
            return True
        code = res.get("error_code") if isinstance(res, dict) else None
        if code == 429 and flood_retries < 3:
            flood_retries += 1
            wait = int(res.get("parameters", {}).get("retry_after", 5)) + 1
            print(f"[CONSOLE-FW] flood wait {wait}s")
            time.sleep(min(wait, 60))
            continue  # same payload again
        if code == 400 and level < len(variants) - 1:
            print(f"[CONSOLE-FW] 400 on '{name}': {res.get('description')} -> next fallback")
            level += 1
            continue
        print(f"[CONSOLE-FW] send FAILED group={chat_id} -> {res}")
        return False
    return False

def console_forward_worker():
    """Sends console hits to every OTP group, paced to stay under Telegram's ~20 msgs/min per group."""
    while True:
        item = console_fw_queue.get()
        try:
            ts, source, range_str, sid, msg = item
            if time.time() - ts > 120:
                continue  # too old to be useful
            payload = build_console_forward(source, range_str, sid, msg)
            if not payload:
                print(f"[CONSOLE-FW] skipped (no OTP in message) range={range_str} sid={sid} msg={str(msg)[:60]!r}")
                continue
            new_number_btn = payload["new_number_btn"]
            n_sent = _fw_send_otp(
                bot_settings.get("fw_groups", []), payload["app_full_name"], payload["service_html"],
                payload["flag_html"], payload["iso"], payload["display_range"], payload["lang"], payload["otp"],
                number_text=payload["display_range"],
                rows_for_group=lambda fw: build_console_button_rows(fw, new_number_btn),
                sender=send_console_message,
            )
            print(f"[CONSOLE-FW] sent {source} range={range_str} sid={sid} -> {n_sent} group(s)")
            time.sleep(3.5)
        except Exception as e:
            print(f"[CONSOLE-FW] worker error: {e}")

def find_service_range(service_name, range_str):
    """Match a console hit to a configured stex/voltx service+range (same logic as the new bot).
    Returns (range_str, service_key, panel) or (None, None, None)."""
    panels = [(bot_settings.get("stex_services", {}), "stex"), (bot_settings.get("voltx_services", {}), "voltx"), (bot_settings.get("zenex_services", {}), "zenex")]
    srv_norm = re.sub(r"[^a-z0-9]+", "", str(service_name or "").lower())
    incoming = re.sub(r"[xX]+$", "", str(range_str or "").replace("+", "").replace(" ", "").strip())
    if not srv_norm or not incoming:
        return None, None, None
    for services_dict, panel in panels:
        for srv_key, countries in services_dict.items():
            saved = re.sub(r"[^a-z0-9]+", "", str(srv_key or "").lower())
            if saved and (saved == srv_norm or srv_norm in saved or saved in srv_norm):
                for country, ranges in countries.items():
                    for saved_range in ranges:
                        sr = re.sub(r"[xX]+$", "", str(saved_range or "").replace("+", "").replace(" ", "").strip())
                        if sr and (incoming == sr or incoming.startswith(sr) or sr.startswith(incoming)):
                            return incoming, srv_key, panel
    return None, None, None

def resolve_service_key(srv_token):
    token = str(srv_token or "").upper()
    for src in ("stex_services", "voltx_services", "zenex_services", "ivas_services"):
        for key in bot_settings.get(src, {}):
            if re.sub(r"[^A-Za-z0-9]", "", str(key)).upper() == token:
                return key
    return srv_token

def handle_console_number_request(chat_id, is_voltx, range_str, srv_token, source=None):
    """User tapped 'New Number' under a console SMS in the OTP group."""
    get_user(chat_id)
    now = time.time()
    cooldown = bot_settings.get("cooldown", 10)
    last = user_cooldowns.get(chat_id, 0)
    if now - last < cooldown:
        send_message(chat_id, render_body_text(f"⌛ Please wait {int(cooldown - (now - last))}s and tap the button again."), reply_markup=main_menu(chat_id))
        return
    service = resolve_service_key(srv_token)
    res = send_message(chat_id, render_body_text(f"⌛ <i>Getting number for {html.escape(str(service))} • {range_str}...</i>"))
    try:
        wait_id = res["result"]["message_id"]
    except Exception:
        return
    data = f"c_n_s_{range_str}_{service}" + ("_zen" if source == "z" else ("_vtx" if is_voltx else "_stx"))
    console_getnum_errors.pop(chat_id, None)
    try:
        handle_callback({
            "message": {"chat": {"id": chat_id, "type": "private"}, "message_id": wait_id},
            "data": data, "id": "0", "from": {"id": chat_id}, "console_btn": True,
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        send_message(chat_id, render_body_text("❌ Something went wrong while getting the number. Please try again."))
        return
    sess = user_active_sessions.get(chat_id)
    if not sess:
        try: delete_message(chat_id, wait_id)   # never leave the "Processing..." message hanging
        except Exception: pass
        reason = console_getnum_errors.pop(chat_id, "")
        extra = f"\n<i>{html.escape(reason)}</i>" if reason else ""
        send_message(chat_id, render_body_text(f"❌ No number available for this range right now. Please try again later.{extra}"))

# ==========================================
# Firebase User Management
# ==========================================
# 🌟 Local User Cache: বারবার Firestore থেকে Read করা বন্ধ করবে!
user_cache = {}

def get_user(user_id):
    if user_id in user_cache: return user_cache[user_id]
    if not db: return {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0}
    
    doc_ref = db.collection('users').document(str(user_id))
    doc = doc_ref.get()
    if doc.exists: 
        data = doc.to_dict()
        if "total_otps" not in data: data["total_otps"] = 0
        if "banned" not in data: data["banned"] = False
        if "verified" not in data: data["verified"] = False
        try:
            _loaded_bal = float(data.get("balance", 0.0) or 0.0)
        except (TypeError, ValueError):
            _loaded_bal = 0.0
        if _loaded_bal < 0:                       # old negative balance -> starts from 0
            data["balance"] = 0.0
            try: doc_ref.set({"balance": 0.0}, merge=True)
            except Exception: pass
        user_cache[user_id] = data
        return data
    else:
        new_user = {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0, "banned": False, "verified": False}
        doc_ref.set(new_user)
        user_cache[user_id] = new_user
        return new_user

_bal_lock = threading.Lock()

def _clamped_balance(current, amount):
    """current + amount, but a DEDUCTION never takes the balance below 0.
    (A balance that is already negative counts as 0.)"""
    base = max(current, 0.0)                      # a negative balance counts as 0
    new = base + amount
    if amount < 0:
        new = max(new, 0.0)
    if abs(new) < 1e-9:
        new = 0.0
    return new

def update_balance(user_id, amount):
    """Add (amount > 0) or remove (amount < 0) balance.
    Removing can never push the balance below 0.
    Returns the amount that was really applied (smaller than |amount| if a deduction was limited by 0)."""
    amount = float(amount)
    current = user_cache.get(user_id)
    if current is None:
        current = get_user(user_id)
        user_cache[user_id] = current

    if amount >= 0:
        user_cache[user_id]["balance"] = float(user_cache[user_id].get("balance", 0.0) or 0.0) + amount
        if not db: return amount
        try:
            doc_ref = db.collection('users').document(str(user_id))
            # 🌟 No more .get() before update! Saves 1 Read Cost instantly!
            doc_ref.set({"user_id": user_id, "balance": firestore.Increment(amount)}, merge=True)
        except: pass
        return amount

    # ---- deduction: read the REAL balance and write max(balance - amount, 0) ----
    with _bal_lock:
        cached_bal = float(user_cache[user_id].get("balance", 0.0) or 0.0)
        before = cached_bal
        new_bal = None
        if db:
            try:
                before, new_bal = _deduct_in_firestore(user_id, amount)
            except Exception as e:
                print(f"[BAL] Firestore deduction failed for {user_id}: {e} -> using cached balance")
                new_bal = None
        if new_bal is None:                       # no Firestore / it failed -> cache based (still never below 0)
            before = cached_bal
            new_bal = _clamped_balance(cached_bal, amount)
            if db:
                try:
                    db.collection('users').document(str(user_id)).set({"user_id": user_id, "balance": new_bal}, merge=True)
                except Exception as e:
                    print(f"[BAL] could not save balance for {user_id}: {e}")
        user_cache[user_id]["balance"] = new_bal
        print(f"[BAL] uid={user_id} change={amount:g} before={before:g} after={new_bal:g}")
        return new_bal - before

def _deduct_in_firestore(user_id, amount):
    """Atomic read-modify-write on the user's document. Returns (balance_before, balance_after), after >= 0."""
    doc_ref = db.collection('users').document(str(user_id))
    try:
        @firestore.transactional
        def _txn(transaction):
            snap = doc_ref.get(transaction=transaction)
            server_bal = float((snap.to_dict() or {}).get("balance", 0.0) or 0.0) if snap.exists else 0.0
            new_bal = _clamped_balance(server_bal, amount)
            transaction.set(doc_ref, {"user_id": user_id, "balance": new_bal}, merge=True)
            return server_bal, new_bal
        before, after = _txn(db.transaction())
    except Exception as e:
        print(f"[BAL] transaction not available ({e}) -> plain read/write")
        snap = doc_ref.get()
        before = float((snap.to_dict() or {}).get("balance", 0.0) or 0.0) if snap.exists else 0.0
        after = _clamped_balance(before, amount)
        doc_ref.set({"user_id": user_id, "balance": after}, merge=True)
    # safety: whatever happened above, the saved balance must not be negative
    snap = doc_ref.get()
    saved = float((snap.to_dict() or {}).get("balance", 0.0) or 0.0) if snap.exists else 0.0
    if saved < 0:
        doc_ref.set({"user_id": user_id, "balance": 0.0}, merge=True)
        after = 0.0
    return before, after

print("[BAL] balance floor active (v3): a balance can never go below 0")

def try_deduct_balance(user_id, amount):
    """Take exactly `amount` from the balance. Returns True if the user had enough,
    False (and nothing is taken) if the balance is lower than `amount`."""
    amount = abs(float(amount))
    cur = float(get_user(user_id).get("balance", 0.0) or 0.0)
    if cur + 1e-9 < amount:
        return False
    applied = update_balance(user_id, -amount)           # negative number
    if abs(applied + amount) > 1e-6:                      # balance changed meanwhile -> give back what was taken
        if applied < 0:
            update_balance(user_id, -applied)
        return False
    return True

def _otp_service_count_key(service):
    """Return a stable Firestore-safe service key for per-user OTP counts."""
    try:
        service_name = match_service_key(service) or match_uploaded_service(service) or service
    except Exception:
        service_name = service
    key = re.sub(r"[^A-Z0-9_-]+", "_", str(service_name or "").strip().upper()).strip("_")
    return key[:64] or "UNKNOWN"

def record_user_service_otp(user_id, service):
    """Increment this user's service-wise OTP counter in cache and Firestore."""
    service_key = _otp_service_count_key(service)
    try:
        user_data = user_cache.get(user_id)
        if not isinstance(user_data, dict):
            user_data = get_user(user_id)
        if not isinstance(user_data, dict):
            user_data = {}
        user_cache[user_id] = user_data
        counts = user_data.setdefault("otp_service_counts", {})
        if not isinstance(counts, dict):
            counts = {}
            user_data["otp_service_counts"] = counts
        counts[service_key] = int(counts.get(service_key, 0) or 0) + 1
    except Exception:
        pass

    if db:
        doc_ref = db.collection("users").document(str(user_id))
        try:
            doc_ref.update({f"otp_service_counts.{service_key}": firestore.Increment(1)})
        except Exception:
            try:
                doc_ref.set(
                    {"otp_service_counts": {service_key: firestore.Increment(1)}},
                    merge=True,
                )
            except Exception:
                pass

def record_user_service_revenue(user_id, service, amount):
    """এই user-এর কোন service থেকে কত BDT income হলো তার হিসাব (OTP reward) — cache + Firestore।"""
    try:
        amount = float(amount or 0)
    except (TypeError, ValueError):
        return
    if amount <= 0:
        return
    service_key = _otp_service_count_key(service)
    try:
        user_data = user_cache.get(user_id)
        if not isinstance(user_data, dict):
            user_data = get_user(user_id)
        if not isinstance(user_data, dict):
            user_data = {}
        user_cache[user_id] = user_data
        earn = user_data.setdefault("otp_service_earnings", {})
        if not isinstance(earn, dict):
            earn = {}
            user_data["otp_service_earnings"] = earn
        earn[service_key] = float(earn.get(service_key, 0) or 0) + amount
    except Exception:
        pass
    if db:
        doc_ref = db.collection("users").document(str(user_id))
        try:
            doc_ref.update({f"otp_service_earnings.{service_key}": firestore.Increment(amount)})
        except Exception:
            try:
                doc_ref.set({"otp_service_earnings": {service_key: firestore.Increment(amount)}}, merge=True)
            except Exception:
                pass

def build_user_otp_report(target_uid, data):
    """Admin-এর OTP Report table: SERVICE | OTP | BDT। (rich_html, plain_html)"""
    counts = data.get("otp_service_counts", {}) if isinstance(data, dict) else {}
    earns = data.get("otp_service_earnings", {}) if isinstance(data, dict) else {}
    counts = counts if isinstance(counts, dict) else {}
    earns = earns if isinstance(earns, dict) else {}
    keys = set(counts) | set(earns)
    entries = []
    for k in keys:
        try:
            c = int(counts.get(k, 0) or 0)
        except (TypeError, ValueError):
            c = 0
        try:
            e = float(earns.get(k, 0) or 0)
        except (TypeError, ValueError):
            e = 0.0
        if c > 0 or e > 0:
            entries.append((c, e, str(k)))
    entries.sort(key=lambda x: (-x[0], -x[1], x[2].casefold()))
    tot_c = sum(x[0] for x in entries)
    tot_e = sum(x[1] for x in entries)
    e_bal = '<tg-emoji emoji-id="5192879906295397710">💰</tg-emoji>'
    e_code = _otp_article_emoji("code", "🔑")
    e_service = _otp_article_emoji("service", "📱")
    e_user = _otp_article_emoji("number", "☎️")
    try:
        bal_txt = f"{max(0.0, float(data.get('balance', 0) or 0)):.2f} BDT"
    except (TypeError, ValueError):
        bal_txt = "0.00 BDT"
    tot_otp_txt = str(data.get("total_otps", 0))
    info = (
        f"<tr><td>{e_user} <b>{bold_unicode('USER ID')}</b></td><td><code>{target_uid}</code></td></tr>"
        f"<tr><td>{e_bal} <b>{bold_unicode('BALANCE')}</b></td><td><b>{html.escape(bold_unicode(bal_txt))}</b></td></tr>"
        f"<tr><td>{e_code} <b>{bold_unicode('TOTAL OTP')}</b></td><td><b>{html.escape(bold_unicode(tot_otp_txt))}</b></td></tr>"
    )
    head = (f"<tr><td>{e_service} <b>{bold_unicode('SERVICE')}</b></td>"
            f"<td><b>{bold_unicode('OTP')}</b></td><td>{e_bal} <b>{bold_unicode('BDT')}</b></td></tr>")
    rows = ""
    plain = [f"<b>{e_code} OTP REPORT</b>", f"🆔 <code>{target_uid}</code>"]
    for c, e, k in entries[:25]:
        try:
            _n, _html = get_service_info_html(k.replace("_", " "))
            _prem = _html if "<tg-emoji" in str(_html) else e_service
        except Exception:
            _prem = e_service
        name = k.replace("_", " ")
        if len(name) > 16:
            name = name[:15] + "…"
        rows += (f"<tr><td>{_prem} <b>{html.escape(bold_unicode(name))}</b></td>"
                 f"<td><b>{c}</b></td><td><b>{e:.2f}</b></td></tr>")
        plain.append(f"• {html.escape(name)}: <b>{c}</b> OTP · <b>{e:.2f}</b> BDT")
    if not entries:
        rows = "<tr><td>No service data yet</td><td>—</td><td>—</td></tr>"
        plain.append("<i>No service-wise data yet.</i>")
    else:
        rows += (f"<tr><td><b>{bold_unicode('TOTAL')}</b></td><td><b>{tot_c}</b></td><td><b>{tot_e:.2f}</b></td></tr>")
        plain.append(f"<b>TOTAL:</b> {tot_c} OTP · {tot_e:.2f} BDT")
    if len(entries) > 25:
        plain.append(f"<i>+ {len(entries) - 25} more services</i>")
    note = "<blockquote>BDT হিসাব এই update-এর পর থেকে জমা হচ্ছে।</blockquote>"
    rich = (f"<h2>{e_code} · {bold_unicode('OTP REPORT')}</h2>"
            f"<table bordered compact>{info}</table><table bordered compact>{head}{rows}</table>{note}")
    return rich, render_body_text("\n".join(plain) + "\n<i>BDT হিসাব এই update-এর পর থেকে জমা হচ্ছে।</i>")

def format_user_service_otp_counts(user_data, limit=12):
    """Format service-wise counts for the admin's user profile view."""
    counts = user_data.get("otp_service_counts", {}) if isinstance(user_data, dict) else {}
    entries = []
    if isinstance(counts, dict):
        for service, count in counts.items():
            try:
                count = int(count or 0)
            except (TypeError, ValueError):
                continue
            if count > 0:
                entries.append((count, str(service)))
    if not entries:
        return "<i>No service-wise counts yet. Tracking starts after this update.</i>"
    entries.sort(key=lambda item: (-item[0], item[1].casefold()))
    lines = [
        f"• {html.escape(service)}: <b>{count}</b>"
        for count, service in entries[:limit]
    ]
    if len(entries) > limit:
        lines.append(f"<i>+ {len(entries) - limit} more services</i>")
    return "\n".join(lines)


# ==========================================
# PAYOUT SYSTEM  (service-wise income + user withdraw/payout check)
# Firestore: payout_services/{SERVICE}            -> {otps, earned}  (total)
#            payout_services/{SERVICE}/users/{uid} -> {otps, earned}  (per user)
#            withdraw_log/{REQ_ID}                 -> every withdraw request + status
# ==========================================
def payout_services_list():
    lst = bot_settings.setdefault("payout_services", [])
    if not isinstance(lst, list):
        lst = []
        bot_settings["payout_services"] = lst
    return lst

def payout_record_service(user_id, service, reward):
    """শুধু Payout-এ add করা service হলে: ওই service-এর total + user-wise OTP ও BDT (rate অনুযায়ী reward) জমা হয়।"""
    try:
        key = _otp_service_count_key(service)
        if key not in payout_services_list() or not db:
            return
        try:
            amt = float(reward or 0)
        except (TypeError, ValueError):
            amt = 0.0
        root = db.collection("payout_services").document(key)
        root.set({"name": key, "otps": firestore.Increment(1), "earned": firestore.Increment(amt)}, merge=True)
        root.collection("users").document(str(user_id)).set(
            {"user_id": str(user_id), "otps": firestore.Increment(1), "earned": firestore.Increment(amt)}, merge=True)
    except Exception as e:
        print(f"⚠️ [Payout] record failed: {e}")

def payout_log_withdraw(req_id, req_data, status="pending", admin_id=None):
    """প্রতিটা withdraw request-এর স্থায়ী log (pending / paid / rejected)।"""
    if not db:
        return
    try:
        doc = {
            "req_id": str(req_id),
            "user_id": str(req_data.get("user_id", "")),
            "amount": float(req_data.get("amount", 0) or 0),
            "method": str(req_data.get("method", "")),
            "number": str(req_data.get("number", "")),
            "status": status,
        }
        if status == "pending":
            doc["created_at"] = req_data.get("created_at") or datetime.now().isoformat()
        else:
            doc["processed_at"] = datetime.now().isoformat()
            doc["processed_by"] = str(admin_id or "")
        db.collection("withdraw_log").document(str(req_id)).set(doc, merge=True)
    except Exception as e:
        print(f"⚠️ [Payout] withdraw log failed: {e}")

def payout_log_withdraw_async(*args, **kwargs):
    threading.Thread(target=payout_log_withdraw, args=args, kwargs=kwargs, daemon=True).start()

def payout_get_withdraws(uid):
    """এই user-এর সব withdraw: withdraw_log + (পুরনো হলে) local w_history থেকে।"""
    rows, seen = [], set()
    if db:
        try:
            for d in db.collection("withdraw_log").where("user_id", "==", str(uid)).stream():
                r = d.to_dict() or {}
                rows.append({"req_id": r.get("req_id", d.id), "amount": float(r.get("amount", 0) or 0),
                             "method": r.get("method", ""), "status": r.get("status", "pending"),
                             "time": r.get("processed_at") or r.get("created_at") or ""})
                seen.add(str(r.get("req_id", d.id)))
        except Exception as e:
            print(f"⚠️ [Payout] read withdraws failed: {e}")
    try:
        for rec in leaderboard_data.get("w_history", []):
            if str(rec.get("user_id")) == str(uid) and str(rec.get("req_id")) not in seen:
                st = {"approved": "paid"}.get(rec.get("status"), rec.get("status", "pending"))
                t = rec.get("time")
                rows.append({"req_id": rec.get("req_id", ""), "amount": float(rec.get("amount", 0) or 0),
                             "method": rec.get("method", ""), "status": st,
                             "time": datetime.fromtimestamp(t).isoformat() if t else ""})
    except Exception:
        pass
    rows.sort(key=lambda r: str(r.get("time", "")), reverse=True)
    return rows

def build_payout_user_report(uid, data):
    """User ID দিলে: কোন service থেকে কত income, কত withdraw, admin কত payout করেছে।"""
    data = data if isinstance(data, dict) else {}
    counts = data.get("otp_service_counts", {}) if isinstance(data.get("otp_service_counts"), dict) else {}
    earns = data.get("otp_service_earnings", {}) if isinstance(data.get("otp_service_earnings"), dict) else {}
    entries = []
    for k in set(counts) | set(earns):
        try: c = int(counts.get(k, 0) or 0)
        except (TypeError, ValueError): c = 0
        try: e = float(earns.get(k, 0) or 0)
        except (TypeError, ValueError): e = 0.0
        if c > 0 or e > 0:
            entries.append((e, c, str(k)))
    entries.sort(key=lambda x: (-x[0], -x[1], x[2]))
    tot_e = sum(x[0] for x in entries)
    tot_c = sum(x[1] for x in entries)

    w = payout_get_withdraws(uid)
    paid = sum(r["amount"] for r in w if r["status"] == "paid")
    pend = sum(r["amount"] for r in w if r["status"] == "pending")
    rej = sum(r["amount"] for r in w if r["status"] == "rejected")
    asked = paid + pend + rej
    try: bal = max(0.0, float(data.get("balance", 0) or 0))
    except (TypeError, ValueError): bal = 0.0
    name = f"{data.get('first_name', '')} {data.get('last_name', '')}".strip() or "Unknown"
    uname = f" (@{data['username']})" if data.get("username") else ""

    L = [f"💳 <b>PAYOUT REPORT</b>", "━━━━━━━━━━━━━━━━━━",
         f"👤 <b>{html.escape(name)}</b>{html.escape(uname)}", f"🆔 <code>{uid}</code>",
         "━━━━━━━━━━━━━━━━━━", "📊 <b>SERVICE-WISE INCOME</b>"]
    if entries:
        for e, c, k in entries[:30]:
            L.append(f"• <b>{html.escape(k.replace('_', ' '))}</b>: {c} OTP → <b>{e:.2f} BDT</b>")
        L.append(f"<b>TOTAL:</b> {tot_c} OTP → <b>{tot_e:.2f} BDT</b>")
        if len(entries) > 30:
            L.append(f"<i>+ {len(entries) - 30} more services</i>")
    else:
        L.append("<i>No service income recorded yet.</i>")
    L += ["━━━━━━━━━━━━━━━━━━", "💸 <b>WITHDRAW / PAYOUT</b>",
          f"📤 Total Withdraw Request: <b>{asked:.2f} BDT</b>",
          f"✅ Admin Paid: <b>{paid:.2f} BDT</b>",
          f"⌛ Pending: <b>{pend:.2f} BDT</b>",
          f"❌ Rejected (refunded): <b>{rej:.2f} BDT</b>",
          f"💰 Current Balance: <b>{bal:.2f} BDT</b>"]
    if w:
        L += ["━━━━━━━━━━━━━━━━━━", "🧾 <b>RECENT WITHDRAWALS</b>"]
        icon = {"paid": "✅ PAID", "pending": "⌛ PENDING", "rejected": "❌ REJECTED"}
        for r in w[:8]:
            L.append(f"• <code>{html.escape(str(r['req_id']))}</code> | {r['amount']:.2f} BDT | "
                     f"{html.escape(str(r['method'])[:10])} | {icon.get(r['status'], r['status'])}")
    L.append("━━━━━━━━━━━━━━━━━━")
    L.append("<i>Service income শুধু OTP reward থেকে। Refer/admin-adjust balance-এ আলাদা যোগ হয়।</i>")
    return "\n".join(L)

def build_payout_service_text(key):
    """একটা service: মোট OTP, মোট BDT (rate অনুযায়ী) আর top user-wise income।"""
    total_o, total_e = 0, 0.0
    top = []
    if db:
        try:
            d = db.collection("payout_services").document(key).get()
            if d.exists:
                x = d.to_dict() or {}
                total_o = int(x.get("otps", 0) or 0)
                total_e = float(x.get("earned", 0) or 0)
            q = (db.collection("payout_services").document(key).collection("users")
                 .order_by("earned", direction=firestore.Query.DESCENDING).limit(15).stream())
            for u in q:
                r = u.to_dict() or {}
                top.append((u.id, int(r.get("otps", 0) or 0), float(r.get("earned", 0) or 0)))
        except Exception as e:
            print(f"⚠️ [Payout] service read failed: {e}")
    L = [f"📱 <b>PAYOUT SERVICE: {html.escape(key.replace('_', ' '))}</b>", "━━━━━━━━━━━━━━━━━━",
         f"⚙️ Service rate: <b>{get_service_otp_rate(key):g} BDT/OTP</b> <i>(country/user rate আলাদা হলে সেটাই ধরা হয়)</i>",
         f"🔢 Total OTP: <b>{total_o}</b>", f"💰 Total User Income: <b>{total_e:.2f} BDT</b>",
         "━━━━━━━━━━━━━━━━━━", "🏆 <b>TOP USERS (this service)</b>"]
    if top:
        for i, (uid, o, e) in enumerate(top, 1):
            L.append(f"{i}. <code>{uid}</code> — {o} OTP → <b>{e:.2f} BDT</b>")
    else:
        L.append("<i>এখনো কোনো data নেই (service add করার পর থেকে জমা হবে)।</i>")
    return "\n".join(L)

def payout_menu_text():
    svc = payout_services_list()
    L = ["💳 <b>PAYOUT SYSTEM</b>", "━━━━━━━━━━━━━━━━━━",
         "Service add করুন → প্রতিটা service থেকে user-রা কত BDT income করেছে আলাদা দেখুন।",
         "User ID দিয়ে check করুন → কোন service-এ কত income, কত withdraw, admin কত payout করেছে।",
         "━━━━━━━━━━━━━━━━━━", f"📱 Added Services: <b>{len(svc)}</b>"]
    for k in svc[:20]:
        o, e = 0, 0.0
        if db:
            try:
                d = db.collection("payout_services").document(k).get()
                if d.exists:
                    x = d.to_dict() or {}
                    o = int(x.get("otps", 0) or 0); e = float(x.get("earned", 0) or 0)
            except Exception:
                pass
        L.append(f"• <b>{html.escape(k.replace('_', ' '))}</b>: {o} OTP → {e:.2f} BDT")
    return "\n".join(L)

def payout_menu_keyboard():
    kb = []
    svc = payout_services_list()
    row = []
    for i, k in enumerate(svc):
        row.append({"text": k.replace("_", " ")[:20], "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"pay_srv_{i}", "style": "primary"})
        if len(row) == 2:
            kb.append(row); row = []
    if row: kb.append(row)
    kb.append([{"text": "Add Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "payout_add", "style": "success"}])
    kb.append([{"text": "Check User ID", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "payout_user", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}])
    return {"inline_keyboard": kb}

def payout_add_keyboard():
    kb, row = [], []
    have = set(payout_services_list())
    avail = [x for x in get_rate_services() if _otp_service_count_key(x) not in have][:40]
    for i, name in enumerate(avail):
        row.append({"text": name[:20], "callback_data": f"pay_pick_{_otp_service_count_key(name)[:40]}", "style": "primary"})
        if len(row) == 2:
            kb.append(row); row = []
    if row: kb.append(row)
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "payout_menu", "style": "danger"}])
    return {"inline_keyboard": kb}

def get_service_otp_rate(service):
    service_key = str(service or "").strip().upper()
    rates = bot_settings.get("service_otp_rates", {})
    try:
        return float(rates.get(service_key, bot_settings.get("otp_reward", 0.0)))
    except (TypeError, ValueError):
        return float(bot_settings.get("otp_reward", 0.0))

def get_country_name_for_number(number):
    """Country name (UPPER) of a phone number/range using the flag database."""
    digits = re.sub(r"\D", "", str(number or ""))
    if len(digits) < 3:
        return ""
    name = get_flag_info_html("+" + digits, return_full_name=True)
    if not name or re.sub(r"\D", "", str(name)) == digits:
        return ""
    return str(name).strip().upper()

def get_country_otp_rate(number):
    """Country based OTP rate (set while uploading numbers). None if not set."""
    rates = bot_settings.get("country_otp_rates", {})
    if not rates or not number:
        return None
    name = get_country_name_for_number(number)
    if name and name in rates:
        try:
            return float(rates[name])
        except (TypeError, ValueError):
            return None
    return None

def get_country_rate_by_name(country):
    rates = bot_settings.get("country_otp_rates", {})
    key = str(country or "").strip().upper()
    if key and key in rates:
        try:
            return float(rates[key])
        except (TypeError, ValueError):
            return None
    return None

def _sc_rates_for_service(service):
    """service_country_rates-এর যে dict এই service-এর (না থাকলে {})."""
    allr = bot_settings.get("service_country_rates", {})
    if not allr or not service:
        return {}
    sk = str(service).strip().upper()
    if sk in allr:
        return allr[sk]
    mk = match_service_key(service)
    if mk and mk in allr:
        return allr[mk]
    return {}

def get_service_country_rate(service, country=None, number=None):
    """শুধু এই SERVICE-এর এই COUNTRY-র আলাদা rate. সেট না থাকলে None."""
    rates = _sc_rates_for_service(service)
    if not rates:
        return None
    keys = []
    if country:
        keys.append(str(country).strip().upper())
    if number:
        nm = get_country_name_for_number(number)
        if nm:
            keys.append(nm)
    for k in keys:
        if k in rates:
            try:
                return float(rates[k])
            except (TypeError, ValueError):
                return None
    return None

def set_service_country_rate(service, country, rate, sample_number=None):
    """একটা service-এর country rate সেট করে (rate=None দিলে মুছে যাবে). অন্য service-এ কোনো প্রভাব পড়ে না."""
    sk = str(service or "").strip().upper()
    if not sk:
        return
    allr = bot_settings.setdefault("service_country_rates", {})
    srates = allr.setdefault(sk, {})
    for key in country_alias_keys(country, sample_number):
        if rate is None:
            srates.pop(key, None)
        else:
            srates[key] = float(rate)
    if not srates:
        allr.pop(sk, None)
    save_db()

def _find_uploaded_number_batch(number, service=None):
    """Find the exact uploaded-number batch so its configured rate survives service-name mismatches."""
    digits = normalize_phone_number(number)
    if not digits:
        return None

    matches = []
    for batch in number_batches.values():
        if not isinstance(batch, dict):
            continue
        for item in batch.get("numbers", []):
            if isinstance(item, dict) and normalize_phone_number(item.get("num")) == digits:
                matches.append(batch)
                break

    if not matches:
        # Assigned numbers may already be removed from stock; their rate context
        # is kept in the active session until the OTP is credited.
        for session in user_active_sessions.values():
            if not isinstance(session, dict):
                continue
            contexts = session.get("number_rate_context", {})
            if isinstance(contexts, dict):
                context = contexts.get(digits)
                if isinstance(context, dict):
                    return context
        return None

    requested_service = str(service or "").strip().upper()
    requested_canonical = match_service_key(service) if service else None
    for batch in matches:
        batch_service = str(batch.get("service", "")).strip().upper()
        batch_canonical = match_service_key(batch_service) if batch_service else None
        if batch_service == requested_service or (
            requested_canonical and batch_canonical == requested_canonical
        ):
            return batch
    return matches[0]

_num_otp_lock = threading.Lock()

def get_otp_reward_limited(owner_id, service, number):
    """OTP ashle reward dewar age call hoy. Admin 'OTP/NUMBER LIMIT' set korle, ekta number e
    limit-er beshi OTP ashle reward 0 hoye jay (OTP user ke jay, shudhu revenue add hoy na).
    limit = 0 hole unlimited (ager moto)."""
    reward = get_otp_reward(owner_id, service, number)
    try:
        limit = int(bot_settings.get("otp_per_number_limit", 0) or 0)
    except (TypeError, ValueError):
        limit = 0
    if limit <= 0:
        return reward
    digits = "".join(ch for ch in str(number) if ch.isdigit())
    key = f"{owner_id}:{digits}"
    with _num_otp_lock:
        counts = bot_settings.setdefault("number_otp_counts", {})
        c = int(counts.get(key, 0) or 0)
        counts[key] = c + 1
    save_local_db_async()
    if c >= limit:
        return 0.0
    return reward

def get_otp_reward(user_id, service, number=None, country=None):
    """Reward order: personal override -> SERVICE+COUNTRY rate -> uploaded batch rate -> COUNTRY rate -> service/global default."""
    user_key = str(user_id)
    user_rates = bot_settings.get("user_otp_rates", {})
    if user_key in user_rates:
        try:
            return float(user_rates[user_key])
        except (TypeError, ValueError):
            pass

    user_data = user_cache.get(user_id)
    if user_data and user_data.get("otp_rate") is not None:
        try:
            return float(user_data["otp_rate"])
        except (TypeError, ValueError):
            pass

    uploaded_batch = _find_uploaded_number_batch(number, service) if number else None
    batch_service = str((uploaded_batch or {}).get("service", "")).strip()
    batch_country = str((uploaded_batch or {}).get("country", "")).strip()
    rate_country = batch_country or country

    # Use the service selected during number upload first; the detected SMS service
    # can have a different label even when it belongs to the same uploaded number.
    rate_services = []
    for rate_service in (batch_service, service):
        rate_service = str(rate_service or "").strip()
        if rate_service and rate_service.upper() not in {s.upper() for s in rate_services}:
            rate_services.append(rate_service)
    for rate_service in rate_services:
        sc_rate = get_service_country_rate(rate_service, rate_country, number)
        if sc_rate is not None:
            return sc_rate

    # Upload-time rate is the number's specific SERVICE+COUNTRY rate fallback.
    if uploaded_batch and uploaded_batch.get("rate") is not None:
        try:
            return float(uploaded_batch["rate"])
        except (TypeError, ValueError):
            pass

    country_rate = get_country_otp_rate(number) if number else None
    if country_rate is None:
        for rate_country_name in (batch_country, country):
            if rate_country_name:
                country_rate = get_country_rate_by_name(rate_country_name)
                if country_rate is not None:
                    break
    if country_rate is not None:
        return country_rate

    return get_service_otp_rate(batch_service or service)

def country_known_prefixes(country, service=None):
    """Dial prefixes we know for a country name (stex/voltx ranges + uploaded numbers)."""
    cu = str(country or "").strip().upper()
    out = []
    for src in ("stex_services", "voltx_services", "zenex_services"):
        for srv, cdict in bot_settings.get(src, {}).items():
            if service and str(srv).upper() != str(service).upper():
                continue
            for cname, ranges in cdict.items():
                if str(cname).upper() == cu:
                    out.extend(str(r) for r in ranges)
    for srv, cdict in bot_settings.get("ivas_services", {}).items():
        if service and str(srv).upper() != str(service).upper():
            continue
        for cname, ranges in cdict.items():
            if str(cname).upper() == cu:
                out.extend(str(r) for r in ranges if str(r).isdigit())
    for batch in number_batches.values():
        if str(batch.get("country", "")).upper() == cu and batch.get("numbers"):
            out.append(str(batch["numbers"][0].get("num", "")).replace("+", ""))
    return [p for p in out if p]

def find_country_flag(country, service=None):
    """Return (flag_char, custom_emoji_id or None) for a country name."""
    flags = bot_settings.get("premium_flags", {})
    cu = str(country or "").strip().upper()
    if cu:
        for d in flags.values():
            if cu == str(d.get("iso", "")).upper() or cu == str(d.get("name", "")).upper():
                return d.get("char", "🌍"), d.get("id")
        for d in flags.values():
            nm = str(d.get("name", "")).upper()
            if nm and (nm in cu or cu in nm):
                return d.get("char", "🌍"), d.get("id")
    for prefix in country_known_prefixes(country, service) + country_known_prefixes(country):
        char, iso, eid = get_flag_info_from_num(prefix)
        if eid or char != "🌍":
            return char, eid
    return "🌍", None

def find_app_emoji_id(service, default="5352694861990501856"):
    data = find_premium_app(service)
    if data and data.get("id"):
        return data["id"]
    return default

def build_service_rows(all_services):
    """Service buttons for GET NUMBER. Uses the saved premium emoji only if Telegram confirms the id
    exists; otherwise falls back to the normal emoji char in the button text so an emoji always shows."""
    items = []
    for s in sorted(all_services, key=lambda x: str(x).upper()):
        data = find_premium_app(s) or {}
        eid = str(data.get("id") or "").strip() or "5352694861990501856"
        char = data.get("char") or "📌"
        items.append((s, eid, char))
    try:
        bad = find_invalid_custom_emoji({e for _, e, _ in items})
    except Exception:
        bad = set()
    rows = []
    for s, eid, char in items:
        btn = {"text": f"{s}", "callback_data": f"g_s_{s}", "style": "primary"}
        if eid in bad:
            btn["text"] = f"{char} {s}"
            print(f"[EMOJI] service '{s}' uses invalid emoji id {eid} -> re-save it in Premium Emoji settings")
        else:
            btn["icon_custom_emoji_id"] = eid
        rows.append([btn])
    return rows

def check_app_emoji_ids():
    """Startup check: tell which service emoji ids Telegram does not accept (printed in console)."""
    try:
        apps = bot_settings.get("premium_apps", {})
        ids = {str(d.get("id")) for d in apps.values() if d.get("id")}
        bad = find_invalid_custom_emoji(ids)
        names = sorted(k for k, d in apps.items() if str(d.get("id")) in bad)
        if names:
            print(f"⚠️ Invalid service emoji ids ({len(names)}): {', '.join(names)}")
        else:
            print(f"✅ All {len(apps)} service emoji ids are valid")
    except Exception as e:
        print(f"emoji check error: {e}")

def country_alias_keys(country, sample_number=None):
    """All keys a country rate should be stored under (typed name + flag-db names)."""
    cu = str(country or "").strip().upper()
    keys = {cu} if cu else set()
    for d in bot_settings.get("premium_flags", {}).values():
        nm = str(d.get("name", "")).strip().upper()
        if cu and (cu == nm or cu == str(d.get("iso", "")).upper()) and nm:
            keys.add(nm)
    samples = list(country_known_prefixes(country))
    if sample_number:
        samples.append(str(sample_number))
    for sample in samples:
        nm = get_country_name_for_number(sample)
        if nm:
            keys.add(nm)
    return keys

def set_country_rate(country, rate, sample_number=None):
    """rate=None removes the custom country rate."""
    crates = bot_settings.setdefault("country_otp_rates", {})
    for key in country_alias_keys(country, sample_number):
        if rate is None:
            crates.pop(key, None)
        else:
            crates[key] = float(rate)
    save_db()

def get_rate_countries():
    names = set(str(k).upper() for k in bot_settings.get("country_otp_rates", {}))
    for b in number_batches.values():
        if b.get("country"):
            names.add(str(b["country"]).upper())
    for src in ("stex_services", "voltx_services", "zenex_services", "ivas_services"):
        for cdict in bot_settings.get(src, {}).values():
            for c in cdict:
                names.add(str(c).upper())
    return sorted(n for n in names if n)

def get_service_rate_countries(service):
    """এই service-এর জন্য যে country গুলো rate সেট করার তালিকায় দেখাবে."""
    sk = str(service or "").strip().upper()
    names = set()
    for b in number_batches.values():
        if str(b.get("service", "")).strip().upper() == sk and b.get("country"):
            names.add(str(b["country"]).strip().upper())
    for src in ("stex_services", "voltx_services", "zenex_services", "ivas_services"):
        for srv, cdict in bot_settings.get(src, {}).items():
            if str(srv).strip().upper() == sk and isinstance(cdict, dict):
                names.update(str(c).strip().upper() for c in cdict)
    for k in _sc_rates_for_service(service):
        k = str(k).strip().upper()
        if k and not any(k in country_alias_keys(c) for c in names):
            names.add(k)
    return sorted(n for n in names if n)

def country_otp_rates_menu_keyboard():
    """Country OTP Rate-এর প্রথম পেজ: আগে Service বাছাই."""
    kb = []
    for idx, srv in enumerate(get_rate_services()[:80]):
        cnt = len(_sc_rates_for_service(srv))
        label = f"{srv} ({cnt} set)" if cnt else srv
        kb.append([{"text": label, "icon_custom_emoji_id": find_app_emoji_id(srv, "5337302974806922068"), "callback_data": f"scr_s_{idx}", "style": "primary"}])
    kb.append([{"text": "All Services (Global Country Rate)", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "country_otp_rates_all", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def service_country_rates_keyboard(service):
    """একটা service-এর country-wise rate তালিকা."""
    services = get_rate_services()
    sidx = services.index(str(service).strip().upper()) if str(service).strip().upper() in services else 0
    kb = []
    countries = get_service_rate_countries(service)[:80]
    if not countries:
        kb.append([{"text": "No countries yet", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "ignore", "style": "danger"}])
    for cidx, c in enumerate(countries):
        char, eid = find_country_flag(c, service)
        rate = get_service_country_rate(service, c)
        rate_text = fmt_bdt(rate) if rate is not None else "default"
        btn = {"text": f"{c}: {rate_text} BDT/OTP", "callback_data": f"scr_c_{sidx}_{cidx}", "style": "primary"}
        if eid: btn["icon_custom_emoji_id"] = eid
        else: btn["text"] = f"{char} {btn['text']}"
        kb.append([btn])
    kb.append([{"text": "Add / Set Country by Name", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"scr_add_{sidx}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "country_otp_rates", "style": "danger"}])
    return {"inline_keyboard": kb}

def country_otp_rates_keyboard():
    kb = []
    countries = get_rate_countries()[:80]
    if not countries:
        kb.append([{"text": "No countries yet", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "ignore", "style": "danger"}])
    for idx, c in enumerate(countries):
        char, eid = find_country_flag(c)
        rate = get_country_rate_by_name(c)
        rate_text = fmt_bdt(rate) if rate is not None else "default"
        btn = {"text": f"{c}: {rate_text} BDT/OTP", "callback_data": f"set_cty_rate_{idx}", "style": "primary"}
        if eid: btn["icon_custom_emoji_id"] = eid
        else: btn["text"] = f"{char} {btn['text']}"
        kb.append([btn])
    kb.append([{"text": "Add / Set Country by Name", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_cty_rate", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "country_otp_rates", "style": "danger"}])
    return {"inline_keyboard": kb}

def fmt_bdt(value):
    try:
        text = f"{float(value):.4f}".rstrip("0").rstrip(".")
    except (TypeError, ValueError):
        return "0"
    return text or "0"

def credit_otp_reward(user_id, reward):
    """Add reward and return (old_balance, new_balance)."""
    old_balance = float(get_user(user_id).get("balance", 0.0) or 0.0)
    update_balance(user_id, reward)
    new_balance = float(user_cache.get(user_id, {}).get("balance", old_balance + float(reward)) or 0.0)
    return old_balance, new_balance

def credit_otp_reward_fast(user_id, reward):
    """OTP reward: balance cache-এ সাথে সাথে বাড়ে (user-এর OTP card আর আটকায় না),
    Firestore write background thread-এ হয়। cache-এ user না থাকলে আগের মতো সাধারণ পথ।"""
    cached = user_cache.get(user_id)
    if not isinstance(cached, dict) or not db:
        return credit_otp_reward(user_id, reward)
    old_balance = float(cached.get("balance", 0.0) or 0.0)
    cached["balance"] = old_balance + float(reward)
    def _write():
        try:
            db.collection('users').document(str(user_id)).set(
                {"user_id": user_id, "balance": firestore.Increment(float(reward))}, merge=True)
        except Exception:
            pass
    threading.Thread(target=_write, daemon=True).start()
    return old_balance, cached["balance"]

INBOX_BTN_ORDER = ["otp", "added", "old", "new"]
INBOX_BTN_DEFAULTS = {
    "otp":   {"label": "OTP Code",    "style": "success", "emoji": "5353022963132174959", "layout": "single"},
    "added": {"label": "Added Reward", "style": "primary", "emoji": "5420396762189831222", "layout": "single"},
    "old":   {"label": "Old Balance", "style": "danger",  "emoji": "5348469219761626211", "layout": "side"},
    "new":   {"label": "New Balance", "style": "success", "emoji": "5348469219761626211", "layout": "side"},
}
INBOX_COLOR_NAMES = {"success": "Green", "danger": "Red", "primary": "Blue", "normal": "Normal"}

def get_inbox_btn(key):
    cfg = dict(INBOX_BTN_DEFAULTS[key])
    cfg.update((bot_settings.get("inbox_btn", {}) or {}).get(key, {}))
    return cfg

def build_inbox_kb(otp, reward=0, old_bal=None, new_bal=None):
    """User inbox OTP keyboard. Color / emoji / layout of every button is admin-controlled (System > Inbox OTP Button)."""
    items = []
    for key in INBOX_BTN_ORDER:
        if key != "otp" and not (reward and reward > 0):
            continue
        cfg = get_inbox_btn(key)
        if key == "otp":
            btn = {"text": f"{otp}", "copy_text": {"text": otp}}
        elif key == "added":
            btn = {"text": f"Added {fmt_bdt(reward)} BDT", "callback_data": "ignore"}
        elif key == "old":
            btn = {"text": f"Old: {fmt_bdt(old_bal)}", "callback_data": "ignore"}
        else:
            btn = {"text": f"New: {fmt_bdt(new_bal)}", "callback_data": "ignore"}
        if cfg.get("emoji") and str(cfg["emoji"]).lower() != "none":
            btn["icon_custom_emoji_id"] = str(cfg["emoji"])
        if cfg.get("style") and cfg["style"] != "normal":
            btn["style"] = cfg["style"]
        items.append((btn, cfg.get("layout", "single")))
    rows = []
    for btn, layout in items:
        if layout == "side" and rows and rows[-1][0] and len(rows[-1][1]) < 2:
            rows[-1][1].append(btn)
        else:
            rows.append([layout == "side", [btn]])
    return [r[1] for r in rows]

def otp_tpl_emoji_menu_keyboard():
    kb = []
    row = []
    for key, label, fb in OTP_TPL_EMOJI_SLOTS:
        cur = get_otp_tpl_emoji_id(key)
        btn = {"text": label, "callback_data": f"otpe_sel_{key}", "style": "primary"}
        btn["icon_custom_emoji_id"] = cur if cur.isdigit() else "5352552689983067014"
        row.append(btn)
        if len(row) == 2:
            kb.append(row); row = []
    if row:
        kb.append(row)
    kb.append([{"text": "Preview", "icon_custom_emoji_id": "5463352748751753567", "callback_data": "otpe_preview", "style": "success"},
               {"text": "Reset All", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "otpe_reset", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def otp_tpl_emoji_item_keyboard(key):
    return {"inline_keyboard": [
        [{"text": "Set Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": f"otpe_set_{key}", "style": "primary"},
         {"text": "Remove Emoji", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"otpe_rm_{key}", "style": "danger"}],
        [{"text": "Default Emoji", "icon_custom_emoji_id": "5192812028632274956", "callback_data": f"otpe_rst_{key}", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "otpe_menu", "style": "danger"}],
    ]}

def inbox_btn_menu_keyboard():
    kb = []
    for key in INBOX_BTN_ORDER:
        cfg = get_inbox_btn(key)
        lay = "↔ Side" if cfg.get("layout") == "side" else "↕ Single"
        kb.append([{"text": f"{cfg['label']} | {INBOX_COLOR_NAMES.get(cfg.get('style'), 'Normal')} | {lay}",
                    "icon_custom_emoji_id": cfg.get("emoji") if str(cfg.get("emoji")).isdigit() else "5352552689983067014",
                    "callback_data": f"ibtn_sel_{key}", "style": "primary"}])
    kb.append([{"text": "Preview", "icon_custom_emoji_id": "5463352748751753567", "callback_data": "ibtn_preview", "style": "success"},
               {"text": "Reset All", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "ibtn_reset", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def inbox_btn_item_keyboard(key):
    cfg = get_inbox_btn(key)
    lay = "↔ Side" if cfg.get("layout") == "side" else "↕ Single"
    return {"inline_keyboard": [
        [{"text": "Green", "callback_data": f"ibtn_col_{key}_success", "style": "success"},
         {"text": "Red", "callback_data": f"ibtn_col_{key}_danger", "style": "danger"}],
        [{"text": "Blue", "callback_data": f"ibtn_col_{key}_primary", "style": "primary"},
         {"text": "Normal", "callback_data": f"ibtn_col_{key}_normal"}],
        [{"text": "Set Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": f"ibtn_emo_{key}", "style": "primary"},
         {"text": "Remove Emoji", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"ibtn_noemo_{key}", "style": "danger"}],
        [{"text": f"Layout: {lay} (tap to change)", "icon_custom_emoji_id": "5193100774988617665", "callback_data": f"ibtn_lay_{key}", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "inbox_btn_menu", "style": "danger"}],
    ]}

def reward_button_rows(reward, old_balance, new_balance):
    return [
        [{"text": f"Added {fmt_bdt(reward)} BDT", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "ignore", "style": "primary"}],
        [{"text": f"Old: {fmt_bdt(old_balance)}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "ignore", "style": "danger"},
         {"text": f"New: {fmt_bdt(new_balance)}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "ignore", "style": "success"}],
    ]

def get_rate_services():
    """Return all services that can be assigned an OTP rate."""
    services = set()
    services.update(str(key).strip().upper() for key in bot_settings.get("service_otp_rates", {}) if str(key).strip())
    services.update(str(key).strip().upper() for key in bot_settings.get("premium_apps", {}) if str(key).strip())
    for batch in number_batches.values():
        service = str(batch.get("service", "")).strip().upper()
        if service:
            services.add(service)
    for source_key in ("stex_services", "voltx_services", "zenex_services", "ivas_services"):
        services.update(str(key).strip().upper() for key in bot_settings.get(source_key, {}) if str(key).strip())
    return sorted(services)

def update_user_profile(user_id, telegram_user):
    """Keep the Telegram display name alongside each user's OTP count."""
    if not telegram_user:
        return

    profile = {
        "first_name": str(telegram_user.get("first_name", "")).strip(),
        "last_name": str(telegram_user.get("last_name", "")).strip(),
        "username": str(telegram_user.get("username", "")).strip(),
    }
    current = user_cache.get(user_id) or get_user(user_id)
    user_cache[user_id] = current
    changed = any(current.get(key, "") != value for key, value in profile.items())
    if not changed:
        return

    current.update(profile)
    lb_refresh_name(user_id)
    if db:
        try:
            db.collection("users").document(str(user_id)).set(profile, merge=True)
        except:
            pass

def get_leaderboard_name(user_id, user_data):
    first_name = str(user_data.get("first_name", "")).strip()
    last_name = str(user_data.get("last_name", "")).strip()
    full_name = " ".join(part for part in (first_name, last_name) if part).strip()
    if full_name:
        return full_name

    username = str(user_data.get("username", "")).strip().lstrip("@")
    if username:
        return f"@{username}"
    return f"User {user_id}"

def _lb_name_for(uid):
    udata = user_cache.get(uid)
    if udata is None:
        try: udata = user_cache.get(int(uid))
        except Exception: udata = None
    return get_leaderboard_name(uid, udata or {})

def _lb_store_name(uid):
    name = _lb_name_for(uid)
    if not name.startswith("User ") or str(uid) not in leaderboard_data["names"]:
        leaderboard_data["names"][str(uid)] = name

def lb_add_otp(uid):
    """+1 OTP for a user in the local leaderboard."""
    try:
        with _lb_lock:
            k = str(uid)
            leaderboard_data["otps"][k] = int(leaderboard_data["otps"].get(k, 0) or 0) + 1
            _lb_store_name(k)
        save_local_db()
    except Exception as e:
        print(f"[LB] add_otp error: {e}")

def lb_add_ref(uid):
    """+1 referral for a user in the local leaderboard."""
    try:
        with _lb_lock:
            k = str(uid)
            leaderboard_data["refs"][k] = int(leaderboard_data["refs"].get(k, 0) or 0) + 1
            _lb_store_name(k)
        save_local_db()
    except Exception as e:
        print(f"[LB] add_ref error: {e}")

def lb_refresh_name(uid):
    k = str(uid)
    if k in leaderboard_data["otps"] or k in leaderboard_data["refs"]:
        with _lb_lock:
            _lb_store_name(k)

def lb_record_withdrawal(req_id, user_id, amount, method):
    with _lb_lock:
        leaderboard_data["w_history"].append({
            "req_id": str(req_id), "user_id": str(user_id), "amount": amount,
            "method": str(method), "status": "pending", "time": time.time(),
        })
        del leaderboard_data["w_history"][:-300]   # keep last 300
    save_local_db()

def lb_update_withdrawal(req_id, status):
    with _lb_lock:
        for rec in leaderboard_data["w_history"]:
            if rec.get("req_id") == str(req_id):
                rec["status"] = status
                break
    save_local_db()

def lb_top(bucket, limit):
    """Return [(count, uid)] sorted high -> low for 'otps' or 'refs'."""
    rows = []
    for uid, val in leaderboard_data.get(bucket, {}).items():
        try: val = int(val)
        except Exception: continue
        if val > 0: rows.append((val, str(uid)))
    rows.sort(key=lambda r: (-r[0], r[1]))
    return rows[:limit]

def reset_leaderboard():
    """Clear OTP + referral leaderboard counters (local DB only). Balances/user data/withdrawal history stay.
    Returns (users_cleared, errors, remaining)."""
    with _lb_lock:
        cleared = len(set(leaderboard_data["otps"]) | set(leaderboard_data["refs"]))
        leaderboard_data["otps"].clear()
        leaderboard_data["refs"].clear()
        leaderboard_data["names"].clear()
    save_local_db()
    return cleared, [], 0

_user_otp_reset_busy = False

def reset_all_user_otps():
    """Sob user-er OTP data 0 kore: total_otps, service-wise OTP count/earning (OTP Report),
    leaderboard OTP count ar Recent OTP list. Balance / referral / profile / withdrawal ager moto thake.
    Returns (users_reset, errors)."""
    # 1) memory / local data
    with _recent_otp_lock:
        user_recent_otps.clear()
    with _lb_lock:
        leaderboard_data["otps"].clear()
    for _u in list(user_cache.values()):
        if isinstance(_u, dict):
            _u["total_otps"] = 0
            _u["otp_today"] = 0
            _u.pop("otp_service_counts", None)
            _u.pop("otp_service_earnings", None)
    save_local_db()

    # 2) Firestore: every user document (400 per batch, Firestore limit is 500)
    done, errors = 0, 0
    if db:
        try:
            batch, in_batch = db.batch(), 0
            for doc in db.collection('users').select([]).stream():
                batch.update(doc.reference, {
                    "total_otps": 0,
                    "otp_today": 0,
                    "otp_service_counts": firestore.DELETE_FIELD,
                    "otp_service_earnings": firestore.DELETE_FIELD,
                })
                in_batch += 1
                done += 1
                if in_batch >= 400:
                    try:
                        batch.commit()
                    except Exception as e:
                        errors += in_batch
                        done -= in_batch
                        print(f"[UserOTP Reset] batch error: {e}")
                    batch, in_batch = db.batch(), 0
            if in_batch:
                try:
                    batch.commit()
                except Exception as e:
                    errors += in_batch
                    done -= in_batch
                    print(f"[UserOTP Reset] batch error: {e}")
        except Exception as e:
            errors += 1
            print(f"[UserOTP Reset] error: {e}")
    return done, errors

def build_leaderboard_ui():
    """Return the top 15 users ranked by the number of received OTPs (from the local DB)."""
    top_users = [(cnt, leaderboard_data["names"].get(uid) or f"User {uid}", uid) for cnt, uid in lb_top("otps", 15)]

    lines = [
        "🏆 <b>TOP 15 OTP RECEIVERS</b>",
        "━━━━━━━━━━━━━━━━━━",
    ]
    if not top_users:
        lines.append("<i>No OTP receivers yet.</i>")
    else:
        medals = ("🥇", "🥈", "🥉")
        for rank, (total_otps, name, _user_id) in enumerate(top_users, 1):
            rank_icon = medals[rank - 1] if rank <= len(medals) else f"{rank}."
            safe_name = html.escape(name)
            lines.append(f"{rank_icon} <b>{safe_name}</b> — {total_otps} OTP")

    lines.append("━━━━━━━━━━━━━━━━━━")
    return render_body_text("\n".join(lines)), {
        "inline_keyboard": [
            [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
        ]
    }

def add_referral(inviter_id, new_user_id):
    if not db.collection('users').document(str(new_user_id)).get().exists:
        get_user(new_user_id) 
        reward = bot_settings.get("refer_reward", 0.2)
        update_balance(inviter_id, reward)
        lb_add_ref(inviter_id)
        db.collection('users').document(str(inviter_id)).update({"total_refers": firestore.Increment(1)})
        if inviter_id in user_cache:
            user_cache[inviter_id]["total_refers"] = user_cache[inviter_id].get("total_refers", 0) + 1
        
        # আপনার দেওয়া নতুন ডিজাইন
        ref_msg = (
            f"{PEM['gift']} <b>New Referral !</b>\n"
            f"------------------\n"
            f"🔥 <b>You Received {reward} BDT</b>\n"
            f"------------------\n"
            f"{PEM['user']} <b>From User ID:</b> <code>{new_user_id}</code>"
        )
        send_message(inviter_id, render_body_text(ref_msg))

# ==========================================
# UI Keyboards & Menu Builders
# ==========================================
def get_cancel_kb():
    return {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]}

def balance_menu(user_id):
    """Show the user's balance with referral and withdrawal actions."""
    user_data = get_user(user_id)
    balance = max(0.0, float(user_data.get("balance", 0.0) or 0.0))
    total_refers = user_data.get("total_refers", 0)
    total_otps = user_data.get("total_otps", 0)
    today_otps = get_user_today_otp(user_data)

    text = (
        "━━━━━━━━━━━━━━━\n"
        "《 💰 <b>BALANCE</b> 》\n"
        "━━━━━━━━━━━━━━━\n"
        f"🆔 <b>User ID:</b> <code>{user_id}</code>\n"
        f"💰 <b>Available Balance:</b> {balance:.2f} BDT\n"
        f"🎁 <b>Total Refers:</b> {total_refers}\n"
        f"🔐 <b>Total OTPs:</b> {total_otps}\n"
        f"📅 <b>Today OTP:</b> {today_otps}\n"
        "━━━━━━━━━━━━━━━\n"
        "Choose an option below:"
    )
    keyboard = {
        "inline_keyboard": [
            [
                {
                    "text": "REFER",
                    "icon_custom_emoji_id": "4956582500865410174",
                    "callback_data": "open_refer",
                    "style": "success",
                },
                {
                    "text": "WITHDRAWAL",
                    "icon_custom_emoji_id": "6077860241213497922",
                    "callback_data": "open_withdrawal",
                    "style": "danger",
                },
            ],
            [
                {
                    "text": "CLOSE",
                    "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": "close_msg",
                    "style": "danger",
                }
            ],
        ]
    }
    return render_body_text(text), keyboard

def build_balance_card(user_id):
    """BALANCE বাটনের table card। (rich_html, plain_text, markup) ফেরত দেয়।
    plain_text + markup = আগের balance_menu (table না গেলে সেটাই যায়)।"""
    plain, markup = balance_menu(user_id)
    user_data = get_user(user_id)
    balance = max(0.0, float(user_data.get("balance", 0.0) or 0.0))
    total_refers = user_data.get("total_refers", 0)
    total_otps = user_data.get("total_otps", 0)
    today_otps = get_user_today_otp(user_data)
    e_today = '<tg-emoji emoji-id="5336983442125001376">🕒</tg-emoji>'
    e_bal = '<tg-emoji emoji-id="5192879906295397710">💰</tg-emoji>'
    e_ref = '<tg-emoji emoji-id="5192739271886282680">🎁</tg-emoji>'
    e_otp = _otp_article_emoji("code", "🔑")
    _w = min(40, max(get_otp_card_width(), kb_min_value_width(markup.get("inline_keyboard", []))))
    def cell(x):
        t = str(x).strip() or "—"
        if len(t) > _w:
            t = t[:_w - 1] + "…"
        return f"<b>{html.escape(bold_unicode(t + chr(160) * (_w - len(t))))}</b>"
    e_uid = _otp_article_emoji("number", "☎️")
    rows = (
        f"<tr><td>{e_uid} <b>{bold_unicode('USER ID')}</b></td><td><code>{user_id}</code>{chr(160) * max(0, _w - len(str(user_id)))}</td></tr>"
        f"<tr><td>{e_bal} <b>{bold_unicode('BALANCE')}</b></td><td>{cell(f'{balance:.2f} BDT')}</td></tr>"
        f"<tr><td>{e_ref} <b>{bold_unicode('REFERS')}</b></td><td>{cell(total_refers)}</td></tr>"
        f"<tr><td>{e_otp} <b>{bold_unicode('TOTAL OTP')}</b></td><td>{cell(total_otps)}</td></tr>"
        f"<tr><td>{e_today} <b>{bold_unicode('TODAY OTP')}</b></td><td>{cell(today_otps)}</td></tr>"
    )
    rich = f"<h2>{e_bal} · {bold_unicode('MY BALANCE')}</h2><table bordered compact>{rows}</table>"
    return rich, plain, markup

def send_balance_card(chat_id):
    rich, plain, markup = build_balance_card(chat_id)
    rows = apply_button_config_to_markup(markup).get("inline_keyboard", [])
    return _send_rich_otp(chat_id, rich, rows, plain)

MAIN_MENU_BUTTONS = [
    {
        "key": "get_number",
        "text": "GET NUMBER",
        "icon_custom_emoji_id": "6300766415355908268",
        "style": "primary",
    },
    {
        "key": "two_fa",
        "text": "2FA CODE",
        "icon_custom_emoji_id": "6235589560789635771",
        "style": "primary",
    },
    {
        "key": "balance",
        "text": "BALANCE",
        "icon_custom_emoji_id": "6077687686607414392",
        "style": "success",
    },
    {
        "key": "traffic",
        "text": "TRAFFIC",
        "icon_custom_emoji_id": "5253737930727384427",
        "style": "success",
    },
    {
        "key": "live_support",
        "text": "LIVE SUPPORT",
        "icon_custom_emoji_id": "6271607783599117330",
        "style": "primary",
    },
    {
        "key": "leaderboard",
        "text": "LEADERBOARD",
        "icon_custom_emoji_id": "6237772233104691646",
        "style": "primary",
    },
    {
        "key": "admin_panel",
        "text": "Admin Panel",
        "icon_custom_emoji_id": "5420155432272438703",
        "style": "danger",
        "admin_only": True,
    },
]

EXTRA_MENU_BUTTONS = [
    {
        "key": "change_number",
        "text": "Change Number",
        "icon_custom_emoji_id": "6078127456898785994",
        "style": "danger",
        "default_layout": "single",
    },
    {
        "key": "back_country",
        "text": "BACK COUNTRY",
        "icon_custom_emoji_id": "6079955034202708951",
        "style": "danger",
        "default_layout": "single",
    },
    {
        "key": "otp_group",
        "text": "OTP Group",
        "icon_custom_emoji_id": "6147489559526513603",
        "style": "primary",
        "default_layout": "single",
    },
    {
        "key": "add_cc",
        "text": "Add CC",
        "icon_custom_emoji_id": "5420323438508155202",
        "style": "success",
        "default_layout": "side",
    },
    {
        "key": "remove_cc",
        "text": "Remove CC",
        "icon_custom_emoji_id": "5420130255174145507",
        "style": "danger",
        "default_layout": "side",
    },
    {
        "key": "refer",
        "text": "REFER",
        "icon_custom_emoji_id": "4956582500865410174",
        "style": "success",
        "default_layout": "side",
    },
    {
        "key": "withdrawal",
        "text": "WITHDRAWAL",
        "icon_custom_emoji_id": "6077860241213497922",
        "style": "danger",
        "default_layout": "side",
    },
    {
        "key": "group_otp",
        "text": "Group OTP",
        "icon_custom_emoji_id": "5251227707026470504",
        "style": "primary",
        "default_layout": "single",
        "no_layout": True,
        "no_rename": True,
    },
    {
        "key": "group_channel",
        "text": "Group Channel",
        "icon_custom_emoji_id": "5197304993920616826",
        "style": "primary",
        "default_layout": "single",
        "no_layout": True,
    },
    {
        "key": "inbox_otp",
        "text": "Inbox OTP",
        "icon_custom_emoji_id": "5353022963132174959",
        "style": "success",
        "default_layout": "single",
        "no_layout": True,
        "no_rename": True,
    },
    {
        "key": "support_yes",
        "text": "YES, SEND",
        "icon_custom_emoji_id": "5352694861990501856",
        "style": "success",
        "default_layout": "side",
    },
    {
        "key": "support_no",
        "text": "NO, CANCEL",
        "icon_custom_emoji_id": "5420130255174145507",
        "style": "danger",
        "default_layout": "side",
    },
]

ALL_CONFIGURABLE_BUTTONS = MAIN_MENU_BUTTONS + EXTRA_MENU_BUTTONS

STATIC_BUTTON_NAMES = [
    'APPROVE',
    'REJECT',
    'OPEN PENDING LIST',
    'Remove CC',
    'Add CC',
    'Check Joined',
    'Refresh',
    'Back',
    'New Number',
    'Add / Set Country by Name',
    'Close',
    'Cancel',
    'REFER',
    'WITHDRAWAL',
    'GET NUMBER',
    '2FA CODE',
    'BALANCE',
    'TRAFFIC',
    'LIVE SUPPORT',
    'LEADERBOARD',
    'Admin Panel',
    'Change Number',
    'BACK COUNTRY',
    'OTP Group',
    'Reset Defaults',
    'LEADER BOARD SYSTEM',
    'Upload Number',
    'Delete files',
    'Broadcast',
    'System',
    'Active Panels',
    'Used number',
    'Unused number',
    'StexSMS Control',
    'Voltx Control',
    'Force Join System',
    'Admin Management',
    'User Management',
    'AGENT PANNEL',
    'Subscription',
    'Settings',
    'Service OTP Rate',
    'Country OTP Rate',
    'Console OTP Forward',
    'Menu Design',
    'Premium Emoji',
    'Button Color',
    'Button Emoji',
    'Main Menu Buttons',
    'Button Layout',
    'Test',
    'Add Service',
    'Remove Service',
    'Manage Balance',
    'Set OTP Rate',
    'Ban/Unban User',
    'User Profile',
    'Add / Set Service by Name',
    'Back to Admin',
    'Edit /start Menu',
    'Edit GET NUMBER',
    'Edit Search Number',
    'Edit Select Country',
    'Edit TRAFFIC',
    'Edit Refer',
    'Edit WITHDRAWAL',
    'Edit SUPPORT',
    'Edit Body (Text)',
    'Edit Inline Buttons',
    'Back to Menus',
    'Add Inline Button',
    'Upload Flags (TXT)',
    'Download Flags',
    'Upload Services (TXT)',
    'Download Services',
    'Delete All Flags',
    'Add Single Emoji',
    'Add Channel',
    'Add Admin',
    'Edit OTP Button Link',
    'Add Forward Group',
    'Add StexSMS Key',
    'View/Del Keys',
    'Manage StexSMS Services',
    'Search Country',
    'Add Voltx Key',
    'Manage Voltx Services',
    'Delete Entire Group',
    'Back to Groups',
    'W. METHODS',
    'Add Method',
    'Add New Provider',
    'Delete Provider',
    'Set API URL',
    'Set Token',
    'Test Connection',
    'Back to Providers',
    'Reply to User',
    'New Code',
    'COPY LINK',
    'Generate 2fa code',
    'Number Expired',
    'Download TXT',
    'Yes, Reset',
    'Top Referrers',
    'Top OTP Receivers',
    'Withdrawal History',
    'Reset Leaderboard',
    'Back to Pending',
    'Add Country Code',
    'Add New Service',
    'Add Country',
    'Delete Service',
    'Add Range',
    'Delete Entire Country',
    'Back to System',
    'OTP Template Emoji',
    'OTP Table Size',
]

def get_rename_registry():
    """Every button whose name the admin can change (menu buttons first, then all other fixed buttons)."""
    names, seen_names = [], set()
    for b in ALL_CONFIGURABLE_BUTTONS:
        if b.get("admin_only") and not is_admin(OWNER_ID):
            continue
        if b.get("no_rename"):
            continue
        t = str(b["text"])
        if t.casefold() not in seen_names:
            seen_names.add(t.casefold()); names.append(t)
    for t in STATIC_BUTTON_NAMES:
        if t.casefold() not in seen_names:
            seen_names.add(t.casefold()); names.append(t)
    return names

RENAME_PAGE_SIZE = 8

def button_rename_keyboard(page=0):
    names = get_rename_registry()
    pages = max(1, (len(names) + RENAME_PAGE_SIZE - 1) // RENAME_PAGE_SIZE)
    page = max(0, min(int(page), pages - 1))
    kb = []
    for idx in range(page * RENAME_PAGE_SIZE, min(len(names), (page + 1) * RENAME_PAGE_SIZE)):
        orig = names[idx]
        label = BUTTON_CACHE.get(_button_cache_key(orig), {}).get("label")
        shown = f"{orig} \u279c {label}" if label else orig
        kb.append([{"text": shown, "callback_data": f"brn_sel_{idx}", "style": "primary"}])
    nav = []
    if page > 0:
        nav.append({"text": "Prev", "callback_data": f"brn_pg_{page - 1}", "style": "primary"})
    nav.append({"text": f"{page + 1}/{pages}", "callback_data": "ignore", "style": "primary"})
    if page < pages - 1:
        nav.append({"text": "Next", "callback_data": f"brn_pg_{page + 1}", "style": "primary"})
    kb.append(nav)
    kb.append([{"text": "Type Button Name", "callback_data": "brn_type", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def get_main_menu_button_settings():
    settings = bot_settings.setdefault("main_menu_buttons", {})
    for button in MAIN_MENU_BUTTONS:
        settings.setdefault(button["key"], True)
    return settings

def get_main_menu_layout():
    layout = bot_settings.setdefault("main_menu_layout", {})
    for button in MAIN_MENU_BUTTONS:
        layout.setdefault(button["key"], "side")
    return layout

def main_menu_button_settings_keyboard():
    settings = get_main_menu_button_settings()
    layout = get_main_menu_layout()
    kb = []
    for button in MAIN_MENU_BUTTONS:
        enabled = bool(settings.get(button["key"], True))
        status = "✅ ON" if enabled else "❌ OFF"
        kb.append([
            {
                "text": f"{status} {button['text']}",
                "icon_custom_emoji_id": button["icon_custom_emoji_id"],
                "callback_data": f"toggle_main_{button['key']}",
                "style": "success" if enabled else "danger",
            },
            {
                "text": "↕ Single" if layout.get(button["key"]) == "single" else "↔ Side",
                "icon_custom_emoji_id": "5193100774988617665",
                "callback_data": f"layout_main_{button['key']}",
                "style": "primary",
            },
        ])
    kb.append([
        {
            "text": "Reset Defaults",
            "icon_custom_emoji_id": "5192812028632274956",
            "callback_data": "reset_main_buttons",
            "style": "primary",
        },
        {
            "text": "Back",
            "icon_custom_emoji_id": "5267490665117275176",
            "callback_data": "system_settings",
            "style": "danger",
        },
    ])
    return {"inline_keyboard": kb}

def main_menu_button_select_keyboard(action):
    """Show every main-menu button so the admin can select one visually."""
    settings = get_main_menu_button_settings()
    kb = []
    for button in ALL_CONFIGURABLE_BUTTONS:
        if button.get("admin_only") and not is_admin(OWNER_ID):
            continue
        status = (
            "✅" if settings.get(button["key"], True)
            else "❌"
        ) if button in MAIN_MENU_BUTTONS else "🔘"
        kb.append([
            {
                "text": f"{status} {button['text']}",
                "icon_custom_emoji_id": button["icon_custom_emoji_id"],
                "callback_data": f"select_btn_{action}_{button['key']}",
                "style": "primary",
            }
        ])
    kb.append([
        {
            "text": "Back",
            "icon_custom_emoji_id": "5267490665117275176",
            "callback_data": "system_settings",
            "style": "danger",
        }
    ])
    return {"inline_keyboard": kb}

def menu_button_layout_keyboard():
    main_layout = get_main_menu_layout()
    kb = []
    for button in ALL_CONFIGURABLE_BUTTONS:
        if button.get("admin_only") and not is_admin(OWNER_ID):
            continue
        if button.get("no_layout"):
            continue
        if button in MAIN_MENU_BUTTONS:
            layout = main_layout.get(button["key"], "side")
        else:
            config = BUTTON_CACHE.get(_button_cache_key(button["text"]), {})
            layout = config.get("layout") or button.get("default_layout", "single")
        kb.append([
            {
                "text": f"{'↕ Single' if layout == 'single' else '↔ Side'} {button['text']}",
                "icon_custom_emoji_id": button["icon_custom_emoji_id"],
                "callback_data": f"toggle_menu_layout_{button['key']}",
                "style": "primary",
            }
        ])
    kb.append([
        {
            "text": "Back",
            "icon_custom_emoji_id": "5267490665117275176",
            "callback_data": "system_settings",
            "style": "danger",
        }
    ])
    return {"inline_keyboard": kb}

def get_main_menu_button(button_key):
    for button in ALL_CONFIGURABLE_BUTTONS:
        if button["key"] == button_key:
            return button
    return None

def main_menu(user_id):
    settings = get_main_menu_button_settings()
    layout = get_main_menu_layout()
    active_buttons = []
    for button in MAIN_MENU_BUTTONS:
        if button.get("admin_only") and not is_admin(user_id):
            continue
        if not settings.get(button["key"], True):
            continue
        active_buttons.append({
            key: value
            for key, value in button.items()
            if key not in {"key", "admin_only"}
        })

    kb = []
    current_row = []
    for button in active_buttons:
        button_key = next(
            item["key"] for item in MAIN_MENU_BUTTONS
            if item["text"] == button["text"]
        )
        is_single = layout.get(button_key) == "single"
        if is_single:
            if current_row:
                kb.append(current_row)
                current_row = []
            kb.append([button])
        elif current_row:
            current_row.append(button)
            kb.append(current_row)
            current_row = []
        else:
            current_row = [button]
    if current_row:
        kb.append(current_row)
    return {"keyboard": kb, "resize_keyboard": True}

def get_admin_text():
    users_count = len(all_known_users) # 🌟 Zero Cost User Count!
    total_files = len(number_batches)
    available_nums = sum(len(b["numbers"]) for b in number_batches.values())

    txt = f"""
{PEM['admin']} <b>ADMIN CONTROL PANEL</b> {PEM['admin']}
━━━━━━━━━━━━━━━━━━

{PEM['graph']} <b>DATABASE OVERVIEW</b>
— — — — — — — — — —
{PEM['user']} Users      » {users_count}
{PEM['file']} Files      » {total_files}
{PEM['num']} Numbers    » {total_uploaded_stats}
{PEM['ok']} Assigned   » {total_assigned_stats}
{PEM['rocket']} Available  » {available_nums}

{PEM['graph']} <b>STOCK LEVEL</b>
— — — — — — — — — —
[██████░░░░░░░░░] {available_nums} free
"""
    return render_body_text(txt)

def admin_panel_keyboard():
    pending_count = len(pending_withdrawals)
    return {"inline_keyboard": [
        [{"text": "LEADER BOARD SYSTEM", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "lb_main", "style": "primary"}],
        [{"text": f"Pending Withdrawals ({pending_count})", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "pending_withdrawals", "style": "primary"}],
        [{"text": "Payout", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "payout_menu", "style": "success"}],
        [{"text": "Upload Number", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "upload_num", "style": "primary"},
         {"text": "Delete files", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "delete_files", "style": "primary"}],
        [{"text": "Broadcast", "icon_custom_emoji_id": "5789428375261023681", "callback_data": "broadcast_msg", "style": "primary"},
         {"text": "System", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "system_settings", "style": "primary"}],
        [{"text": "Active Panels", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "active_panels", "style": "success"}],
        [{"text": "Used number", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "show_used", "style": "primary"},
         {"text": "Unused number", "icon_custom_emoji_id": "5352597830089347330", "callback_data": "show_unused", "style": "primary"}],
        [{"text": "Stock Number", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "stock_numbers", "style": "success"}],
        [{"text": f"OTP Animation: {'ON' if otp_anim_enabled() else 'OFF'}", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "otpanim_toggle", "style": "success" if otp_anim_enabled() else "danger"}],
        [{"text": "All User OTP Reset", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "uotp_ask", "style": "danger"}],
        [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "primary"}]
    ]}

def system_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "StexSMS Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_control", "style": "primary"},
         {"text": "Voltx Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_control", "style": "primary"}],
        [{"text": "Zenex Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_control", "style": "primary"},
         {"text": "IVAS Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "ivas_control", "style": "primary"}],
        [{"text": "Universal Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "univ_control", "style": "primary"}],
        [{"text": "Force Join System", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "manage_fj", "style": "primary"},
         {"text": "Admin Management", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "manage_admins", "style": "primary"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "callback_data": "manage_otp_groups", "style": "primary"},
         {"text": "User Management", "icon_custom_emoji_id": "5193063022226086560", "callback_data": "user_management", "style": "primary"}], 
        [{"text": "AGENT PANNEL", "icon_custom_emoji_id": "5336879280578138635", "callback_data": "manage_panels", "style": "primary"},
         {"text": "Subscription", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "dummy_alert", "style": "primary"}],
        [{"text": "Settings", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "rm_control", "style": "primary"},
         {"text": "Service OTP Rate", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "service_otp_rates", "style": "primary"}],
        [{"text": "Country OTP Rate", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "country_otp_rates", "style": "success"}],
        [{"text": "Console OTP Forward", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "console_fw_menu", "style": "success"}],
        [{"text": "Menu Design", "icon_custom_emoji_id": "5190751148704833975", "callback_data": "menu_design_list", "style": "primary"},
         {"text": "Premium Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "manage_emojis", "style": "primary"}],
        [{"text": "Button Color", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "button_color", "style": "success"},
         {"text": "Button Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "button_emoji", "style": "primary"}],
        [{"text": "Main Menu Buttons", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "main_menu_buttons", "style": "success"}],
        [{"text": "Button Layout", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "menu_button_layout", "style": "primary"},
         {"text": "Button Name", "icon_custom_emoji_id": "5190751148704833975", "callback_data": "button_rename", "style": "success"}],
        [{"text": "Inbox OTP Button", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "inbox_btn_menu", "style": "success"}],
        [{"text": "OTP Template Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "otpe_menu", "style": "success"}],
        [{"text": "OTP Table Size", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "otpw_menu", "style": "primary"}],
        [{"text": "Test", "icon_custom_emoji_id": "5190781475468915802", "callback_data": "test_message_flow", "style": "primary"}], 
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}]
    ]}

def console_fw_keyboard():
    svcs = get_console_fw_services()
    master_on = bot_settings.get("console_fw_on", True)
    kb = [[{"text": f"Console Forward: {'ON' if master_on else 'OFF'}", "icon_custom_emoji_id": "5336972142066047577",
            "callback_data": "cfw_master", "style": "success" if master_on else "danger"}]]
    # Per-panel switches: each panel's console can be turned ON/OFF separately
    src_row = []
    for _k in ("s", "v", "z"):
        _on = console_source_on(_k)
        src_row.append({"text": f"{CONSOLE_SOURCE_NAMES[_k]}: {'ON' if _on else 'OFF'}", "icon_custom_emoji_id": "5336972142066047577",
                        "callback_data": f"cfws_{_k}", "style": "success" if _on else "danger"})
    kb.append(src_row)
    for idx, name in enumerate(sorted(svcs)):
        on = bool(svcs[name])
        kb.append([{"text": f"{name}: {'ON' if on else 'OFF'}", "icon_custom_emoji_id": find_app_emoji_id(name, "5337302974806922068"),
                    "callback_data": f"cfw_toggle_{idx}", "style": "success" if on else "danger"}])
    kb.append([{"text": "Add Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "cfw_add", "style": "primary"},
               {"text": "Remove Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "cfw_remove_menu", "style": "danger"}])
    kb.append([{"text": "New Number Button", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "cbtn_menu", "style": "primary"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def console_fw_text():
    return render_body_text("📣 <b>CONSOLE OTP FORWARD</b>\n\nOnly the services turned <b>ON</b> are forwarded from the Stex / Voltx / Zenex console to your OTP group.\n\n<b>Console Forward</b> = master switch (all panels).\n<b>Stex / Voltx / Zenex</b> = switch each panel\'s console ON/OFF separately.\nTap a service to switch it ON/OFF.")

def reset_all_balances(admin_chat_id, msg_id=None):
    """সব user-এর balance 0 করে (cache + Firestore batch)। শেষে admin-কে জানায়।"""
    uids = set(str(u) for u in all_known_users) | set(str(u) for u in user_cache.keys())
    if db:
        try:
            for _d in db.collection('users').select([]).stream():
                uids.add(str(_d.id))
        except Exception as e:
            print(f"⚠️ [Reset Balance] user list read failed, known users দিয়ে চলছে: {e}")
    done, failed = 0, 0
    for _k in list(user_cache.keys()):
        try:
            if isinstance(user_cache[_k], dict):
                user_cache[_k]["balance"] = 0.0
        except Exception:
            pass
    if db:
        ids = sorted(uids)
        for i in range(0, len(ids), 400):
            chunk = ids[i:i + 400]
            try:
                batch = db.batch()
                for uid in chunk:
                    batch.set(db.collection('users').document(uid), {"balance": 0.0}, merge=True)
                batch.commit()
                done += len(chunk)
            except Exception as e:
                failed += len(chunk)
                print(f"⚠️ [Reset Balance] batch failed: {e}")
    else:
        done = len(uids)
    txt = f"✅ <b>All balances reset to 0.00 BDT</b>\n👥 Users: {done}"
    if failed:
        txt += f"\n⚠️ Failed: {failed} (আবার চেষ্টা করুন)"
    kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]}
    try:
        if msg_id:
            edit_message(admin_chat_id, msg_id, render_body_text(txt), reply_markup=kb)
        else:
            send_message(admin_chat_id, render_body_text(txt), reply_markup=kb)
    except Exception:
        send_message(admin_chat_id, render_body_text(txt), reply_markup=kb)

def get_user_management_text():
    # 🌟 Fast & Free User Management Stats!
    total = len(all_known_users)
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    txt = f"""➖➖➖➖➖➖➖➖
《 👋 USER VIEW 》
➖➖➖➖➖➖➖➖
📊 LIVE STATISTICS:
➖➖➖➖➖➖➖➖
🫂 TOTAL USERS: {total}
✅ VERIFIED USERS: (Hidden to save DB Cost)
🚫 BANNED USERS: (Hidden to save DB Cost)
➖➖➖➖➖➖➖➖
⌛ UPDATED: {now_str}"""
    return render_body_text(txt)

def user_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "Manage Balance", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "um_manage_balance", "style": "primary"},
         {"text": "Set OTP Rate", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "um_otp_rate", "style": "primary"}],
        [{"text": "Ban/Unban User", "icon_custom_emoji_id": "5334807341109908955", "callback_data": "um_ban_unban", "style": "danger"},
         {"text": "User Profile", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "um_user_profile", "style": "success"}],
        [{"text": "OTP Report", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "um_otp_report", "style": "success"},
         {"text": "Reset All Balance", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "um_reset_all_bal", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def service_otp_rates_keyboard():
    """Build the service rate editor using stable indexes in callback data."""
    kb = []
    services = get_rate_services()
    if not services:
        kb.append([{"text": "No services configured yet", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "ignore", "style": "danger"}])
    for idx, service in enumerate(services):
        current = bot_settings.get("service_otp_rates", {}).get(service)
        rate_text = f"{float(current):g}" if current is not None else f"default {float(bot_settings.get('otp_reward', 0.0)):g}"
        kb.append([{"text": f"{service}: {rate_text} BDT/OTP", "icon_custom_emoji_id": "5190576863226933563", "callback_data": f"set_srv_rate_{idx}", "style": "primary"}])
    kb.append([{"text": "Add / Set Service by Name", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_srv_rate", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def pending_withdrawals_keyboard():
    """Show each pending withdrawal with direct approve/reject controls."""
    kb = []
    for req_id, req_data in pending_withdrawals.items():
        user_id = req_data.get("user_id", "unknown")
        amount = req_data.get("amount", 0)
        method = str(req_data.get("method", ""))[:12]
        kb.append([{"text": f"{req_id} | {amount} BDT | {method} | {user_id}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": f"view_w_{req_id}", "style": "primary"}])
    if not kb:
        kb.append([{"text": "No pending withdrawals", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "ignore", "style": "success"}])
    kb.append([{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "pending_withdrawals", "style": "primary"}])
    kb.append([{"text": "Back to Admin", "icon_custom_emoji_id": "5267494861990501856", "callback_data": "back_to_admin", "style": "danger"}])
    return {"inline_keyboard": kb}

def pending_withdrawal_text():
    if not pending_withdrawals:
        return "💸 <b>PENDING WITHDRAWALS</b>\n\n✅ No pending withdrawal requests."
    lines = ["💸 <b>PENDING WITHDRAWALS</b>", "━━━━━━━━━━━━━━━━━━"]
    for req_id, req_data in pending_withdrawals.items():
        lines.extend([
            f"🧾 <b>{req_id}</b> | {req_data.get('amount', 0)} BDT",
            f"👤 User: <code>{req_data.get('user_id', '')}</code> | {html.escape(str(req_data.get('method', '')))}",
            "━━━━━━━━━━━━━━━━━━",
        ])
    return "\n".join(lines)

def menu_design_list_keyboard():
    return {"inline_keyboard": [
        [{"text": "Edit /start Menu", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "md_edit_start", "style": "primary"}],
        [{"text": "Edit GET NUMBER", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "md_edit_get_number", "style": "success"},
         {"text": "Edit Search Number", "icon_custom_emoji_id": "5190645917711114179", "callback_data": "md_edit_search_number", "style": "success"}],
        [{"text": "Edit Select Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "md_edit_select_country", "style": "primary"}],
        [{"text": "Edit TRAFFIC", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "md_edit_traffic", "style": "primary"},
         {"text": "Edit Refer", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "md_edit_refer", "style": "primary"}],
        [{"text": "Edit WITHDRAWAL", "icon_custom_emoji_id": "5352585194295564660", "callback_data": "md_edit_withdrawal", "style": "danger"},
         {"text": "Edit SUPPORT", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "md_edit_support", "style": "danger"}],
        [{"text": "Reset Defaults", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "md_reset_defaults", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def menu_edit_options_keyboard(menu_key):
    return {"inline_keyboard": [
        [{"text": "Edit Body (Text)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"md_text_{menu_key}", "style": "primary"}],
        [{"text": "Edit Inline Buttons", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"md_btns_{menu_key}", "style": "success"}],
        [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
    ]}

def menu_buttons_list_keyboard(menu_key):
    kb = []
    btns = bot_settings["custom_messages"].get(menu_key, {}).get("buttons", [])
    for idx, btn in enumerate(btns):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"md_delbtn_{menu_key}_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"md_addbtn_{menu_key}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{menu_key}", "style": "primary"}])
    return {"inline_keyboard": kb}

def emoji_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Flags (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_flags_txt", "style": "primary"},
         {"text": "Download Flags", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_flags_txt", "style": "success"}],
        [{"text": "Upload Services (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_apps_txt", "style": "primary"},
         {"text": "Download Services", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_apps_txt", "style": "success"}],
        [{"text": "Delete All Flags", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_all_flags", "style": "danger"},
         {"text": "Add Single Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_single_emoji", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def fj_settings_keyboard():
    status_text = 'ON' if bot_settings['fj_on'] else 'OFF'
    status_icon = "5352694861990501856" if bot_settings['fj_on'] else "5318840353510408444"
    kb = [[{"text": f"STATUS: {status_text}", "icon_custom_emoji_id": status_icon, "callback_data": "toggle_fj", "style": "primary"}]]
    for idx, ch in enumerate(bot_settings["fj_channels"]):
        kb.append([{"text": f"Delete: {ch}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fj_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Channel", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fj", "style": "success"},
               {"text": "Test Channels", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "test_fj", "style": "primary"}])
    _al_on = fj_alert_enabled()
    kb.append([{"text": f"JOIN ALERT: {'ON' if _al_on else 'OFF'}", "icon_custom_emoji_id": "5352694861990501856" if _al_on else "5318840353510408444", "callback_data": "fj_alert_toggle", "style": "success" if _al_on else "danger"},
               {"text": "JOIN REPORT", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "fj_report", "style": "primary"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def admin_settings_keyboard():
    kb = []
    for idx, adm in enumerate(bot_settings["admins"]):
        text_btn = f"Owner: {adm}" if adm == OWNER_ID else f"Delete: {adm}"
        icon_id = "5353032893096567467" if adm == OWNER_ID else "5420130255174145507"
        cb_data = "ignore" if adm == OWNER_ID else f"del_adm_{idx}"
        kb.append([{"text": text_btn, "icon_custom_emoji_id": icon_id, "callback_data": cb_data, "style": "danger" if adm != OWNER_ID else "primary"}])
    kb.append([{"text": "Add Admin", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_adm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def otp_groups_list_keyboard():
    kb = [[{"text": "Edit OTP Button Link", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "edit_otp_link", "style": "primary"}]]
    for idx, fg in enumerate(bot_settings["fw_groups"]):
        kb.append([{"text": f"Group: {fg['chat_id']}", "icon_custom_emoji_id": "5193063022226086560", "callback_data": f"manage_fw_{idx}", "style": "primary"}])
    kb.append([{"text": "Add Forward Group", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fw", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def stex_control_keyboard():
    auto_status = "ON" if bot_settings.get("stex_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add StexSMS Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_stex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_stex_keys", "style": "danger"}],
        [{"text": "Manage StexSMS Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_stex_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_stex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def voltx_control_keyboard():
    auto_status = "ON" if bot_settings.get("voltx_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Voltx Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_voltx_keys", "style": "danger"}],
        [{"text": "Manage Voltx Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_voltx_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_voltx_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def zenex_control_keyboard():
    auto_status = "ON" if bot_settings.get("zenex_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Zenex Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zenex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_zenex_keys", "style": "danger"}],
        [{"text": "Manage Zenex Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_zenex_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_zenex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def zenex_control_text():
    return render_body_text(f"🛰 <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:")

def ivas_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add IVAS Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_ivas_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_ivas_keys", "style": "danger"}],
        [{"text": "Manage IVAS Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_ivas_srv", "style": "success"}],
        [{"text": "Numbers Pool", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "ivas_pool_info", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "ivas_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def ivas_control_text():
    return render_body_text(f"📶 <b>IVAS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('ivas_keys', []))}\nManage your IVAS API Keys below:")

def univ_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add Universal Token", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_univ_key", "style": "success"},
         {"text": "View/Del Tokens", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_univ_keys", "style": "danger"}],
        [{"text": "Refresh Status", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "univ_control", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def univ_control_text():
    keys = [str(k).strip() for k in bot_settings.get("univ_keys", []) if str(k).strip()]
    lines = [f"🌐 <b>Universal Control Panel</b>\n\nTotal API Tokens: {len(keys)}"]
    now = time.time()
    for k in keys:
        st = _univ_st(k)
        if st["last_ok"]:
            stat = f"✅ OK ({int(now - st['last_ok'])}s ago)"
        elif st["last_err"]:
            stat = f"⚠️ {html.escape(st['last_err'])}"
        else:
            stat = "⏳ waiting for first poll"
        lines.append(f"🔑 <code>...{html.escape(k[-6:])}</code> - {stat}")
    lines.append("\nManage your Universal API Tokens below:")
    return render_body_text("\n".join(lines))

def specific_fw_group_keyboard(idx):
    group = bot_settings["fw_groups"][idx]
    kb = []
    for b_idx, btn in enumerate(group.get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fwbtn_{idx}_{b_idx}", "style": "danger"}])
    
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"add_fwbtn_{idx}", "style": "success"}])
    kb.append([{"text": "Delete Entire Group", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_fw_{idx}", "style": "danger"}])
    kb.append([{"text": "Back to Groups", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}])
    return {"inline_keyboard": kb}

def _otp_limit_label():
    try:
        lim = int(bot_settings.get("otp_per_number_limit", 0) or 0)
    except (TypeError, ValueError):
        lim = 0
    return str(lim) if lim > 0 else "OFF"

def rm_control_keyboard():
    w_status = "ON" if bot_settings["withdraw_on"] else "OFF"
    sup_status = "ON" if bot_settings.get("support_link") else "OFF"
    grp_status = "ON" if bot_settings.get("w_group") else "OFF"
    return {"inline_keyboard": [
        [{"text": f"WITHDRAW: {w_status}", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "rm_toggle_w", "style": "primary"}],
        [{"text": f"MIN WITHDRAW: {bot_settings['min_withdraw']}", "icon_custom_emoji_id": "5352877703043258544", "callback_data": "rm_min_w", "style": "success"},
         {"text": f"OTP REWARD: {bot_settings['otp_reward']}", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "rm_otp_r", "style": "primary"}],
        [{"text": f"REFER REWARD: {bot_settings['refer_reward']}", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "rm_ref_r", "style": "success"},
         {"text": f"COOLDOWN: {bot_settings['cooldown']}s", "icon_custom_emoji_id": "5337172996211648018", "callback_data": "rm_cool", "style": "primary"}],
        [{"text": f"NUM/REQ: {bot_settings['num_req']}", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "rm_num_req", "style": "success"},
         {"text": f"NUM/SHARE: {bot_settings['num_share']}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "rm_num_share", "style": "primary"}],
        [{"text": f"SUPPORT LINK: {sup_status}", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "rm_sup_link", "style": "success"},
         {"text": "W. METHODS", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "manage_w_methods", "style": "primary"}],
        [{"text": f"W. GROUP: {grp_status}", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "rm_w_group", "style": "success"},
         {"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}],
        [{"text": f"OTP/NUMBER LIMIT: {_otp_limit_label()}", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "rm_num_otp_lim", "style": "primary"},
         {"text": "RESET COUNTS", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "rm_reset_cnt", "style": "danger"}]
    ]}

def w_methods_keyboard():
    kb = []
    for idx, m in enumerate(bot_settings["w_methods"]):
        kb.append([{"text": f"Delete: {m}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_wm_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Method", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_wm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "rm_control", "style": "primary"}])
    return {"inline_keyboard": kb}

def typed_panels_list_keyboard(p_type):
    kb = []
    for idx, p in enumerate(bot_settings["panels"]):
        if p.get("type", "API Panel") != p_type: continue
        action_text = f"Turn OFF {p['name']}" if p['status'] == 'ON' else f"Turn ON {p['name']}"
        action_icon = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
        icon_id = "5420155432272438703" 
        kb.append([
            {"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"},
            {"text": f"{p['name']}", "icon_custom_emoji_id": icon_id, "callback_data": f"conf_pnl_{idx}", "style": "primary"}
        ])
    add_cb = "add_api_panel" if p_type == "API Panel" else "add_cpt_panel"
    kb.append([{"text": "Add New Provider", "icon_custom_emoji_id": "5420323438508155202", "callback_data": add_cb, "style": "success"}])
    kb.append([{"text": "Delete Provider", "icon_custom_emoji_id": "5336944168944047463", "callback_data": f"list_del_{'api' if p_type=='API Panel' else 'cpt'}", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_panels", "style": "primary"}])
    return {"inline_keyboard": kb}

def panel_config_keyboard(idx):
    p = bot_settings["panels"][idx]
    
    kb = []
    action_text = "Turn OFF" if p['status'] == 'ON' else "Turn ON"
    action_icon = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
    kb.append([{"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"}])
    
    if p["type"] != "Auto Captcha Panel":
        rec_count_text = "All (Unlimited)" if p.get('records', 0) == 0 else str(p.get('records'))
        kb.append([{"text": "Set API URL", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_api_{idx}", "style": "primary"}])
        kb.append([{"text": "Set Token", "icon_custom_emoji_id": "5353022963132174959", "callback_data": f"set_p_tok_{idx}", "style": "primary"}])
        kb.append([{"text": "🌐 Full API (URL+Token)", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_fapi_{idx}", "style": "primary"}])
        kb.append([{"text": f"Set Records Count: {rec_count_text}", "icon_custom_emoji_id": "5192739271886282680", "callback_data": f"set_p_rec_{idx}", "style": "primary"}])
        
    kb.append([{"text": "Test Connection", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"test_p_conn_{idx}", "style": "success"}])
        
    back_data = "manage_api_panels" if p.get("type", "API Panel") == "API Panel" else "manage_cpt_panels"
    kb.append([{"text": "Back to Providers", "icon_custom_emoji_id": "5267490665117275176", "callback_data": back_data, "style": "danger"}])
    return {"inline_keyboard": kb}

def build_traffic_ui():
    global recent_traffic
    current_time = time.time()
    # ১০ মিনিটের ট্রাফিক নেওয়ার জন্য 3600 (১ ঘণ্টা) এর জায়গায় 600 (১০ মিনিট) করে দেওয়া হলো
    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 600]
    
    stats = {}
    for t in recent_traffic:
        srv = t.get("service", "Unknown")
        iso = t.get("iso", "XX")
        flag = t.get("flag", "🌍")
        
        if srv not in stats:
            stats[srv] = {}
        if iso not in stats[srv]:
            stats[srv][iso] = {"count": 0, "flag": flag}
        stats[srv][iso]["count"] += 1
        
    txt = "🔥 10 Minute LIVE Traffic\n\n"
    
    kb = []
    if not stats:
        txt += "<i>No recent traffic found in the last 10 minutes...</i>\n"
    else:
        srv_totals = []
        for srv, countries in stats.items():
            total = sum(c["count"] for c in countries.values())
            srv_totals.append((srv, total, countries))
        
        srv_totals.sort(key=lambda x: x[1], reverse=True)
        
        for srv, total, countries in srv_totals:
            app_full_name, prem_app_html = get_service_info_html(srv)
            # Service Name and Total count
            txt += f"{prem_app_html} {app_full_name.upper()} {total}\n"
            
            c_list = sorted(countries.items(), key=lambda x: x[1]["count"], reverse=True)
            c_list = c_list[:7] # আপনি চাইলে লিমিট সরাতে পারেন
            
            for i, (iso, c_data) in enumerate(c_list):
                prem_flag_html = get_flag_info_html(iso)
                count = c_data["count"]
                
                c_name = iso
                for code, fdata in bot_settings.get("premium_flags", {}).items():
                    if fdata.get("iso") == iso:
                        c_name = fdata.get("name", iso)
                        break
                
                # 100% system: this country's share of the service's total traffic
                pct = (count * 100.0 / total) if total else 0
                if pct >= 1 or pct == 0:
                    pct_text = f"{pct:.0f}%"
                else:
                    pct_text = "<1%"
                txt += f"{prem_flag_html} {c_name.upper()} :  {pct_text}\n"
                
            txt += "\n"
        
        now = datetime.now()
        current_time_str = now.strftime("%I:%M %p")
        updated_emoji = '<tg-emoji emoji-id="5336983442125001376">🕒</tg-emoji>'
        txt += f"{updated_emoji} Updated {current_time_str}\n"

        for srv, _, _ in srv_totals: 
            safe_srv = srv[:20] 
            app_full_name, _ = get_service_info_html(safe_srv, safe_srv)
            kb.append([{"text": f"Explore {app_full_name} Range", "icon_custom_emoji_id": "5190645917711114179", "callback_data": f"exp_rng_{safe_srv}", "style": "success"}])
            
    txt = render_body_text(txt)
    kb.append([{"text": "Refresh", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "refresh_traffic", "style": "primary"}])
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    
    return txt, {"inline_keyboard": kb}

# ==========================================
# Message Handler
# ==========================================
# ==========================================
# Leaderboard / Traffic -> table card (OTP card-এর মতো)
# ==========================================
def edit_rich_card(chat_id, msg_id, rich_html, markup):
    """Table message-কে একই জায়গায় edit করে। True = হয়েছে।"""
    if time.time() < _rich_edit_ok.get("until", 0):
        return False
    cands = [_rich_edit_ok["m"]] if _rich_edit_ok.get("m") else ["editMessageRichMessage", "editRichMessage", "editMessageText"]
    all404 = True
    for m in cands:
        res = api_call(m, {
            "chat_id": chat_id, "message_id": msg_id,
            "rich_message": {"html": rich_html},
            "reply_markup": apply_button_config_to_markup(markup),
        })
        res = res if isinstance(res, dict) else {}
        if res.get("ok") or "not modified" in str(res.get("description", "")).lower():
            _rich_edit_ok["m"] = m
            return True
        if res.get("error_code") != 404:
            all404 = False
        print(f"⚠️ [Table card] edit via {m} failed: {res.get('error_code')} {res.get('description')}")
    if all404 and not _rich_edit_ok.get("m"):
        _rich_edit_ok["until"] = time.time() + 600
    return False

def edit_or_replace(chat_id, msg_id, text, markup):
    """সাধারণ text edit; ব্যর্থ হলে (যেমন table message) নতুন message পাঠিয়ে পুরনোটা মুছে দেয়।"""
    res = edit_message(chat_id, msg_id, text, reply_markup=markup)
    if isinstance(res, dict) and (res.get("ok") or "not modified" in str(res.get("description", "")).lower()):
        return
    send_message(chat_id, text, reply_markup=markup)
    delete_message(chat_id, msg_id)

def _short_name(name, n=18):
    name = str(name or "").strip() or "User"
    return name if len(name) <= n else name[:n - 1] + "…"

def build_leaderboard_card():
    txt, markup = build_leaderboard_ui()
    top = [(cnt, leaderboard_data["names"].get(uid) or f"User {uid}") for cnt, uid in lb_top("otps", 15)]
    medals = ("🥇", "🥈", "🥉")
    rows = (f"<tr><td><b>{bold_unicode('RANK')}</b></td><td><b>{bold_unicode('USER')}</b></td>"
            f"<td><b>{bold_unicode('OTP')}</b></td></tr>")
    if not top:
        rows += "<tr><td>—</td><td>No OTP receivers yet</td><td>—</td></tr>"
    for rank, (cnt, name) in enumerate(top, 1):
        icon = medals[rank - 1] if rank <= 3 else f"{rank}."
        rows += f"<tr><td>{icon}</td><td><b>{html.escape(_short_name(name))}</b></td><td><b>{cnt}</b></td></tr>"
    rich = f"<h2>🏆 {bold_unicode('TOP 15 OTP RECEIVERS')}</h2><table bordered compact>{rows}</table>"
    return rich, txt, markup

def send_leaderboard_card(chat_id):
    rich, txt, markup = build_leaderboard_card()
    rows = apply_button_config_to_markup(markup).get("inline_keyboard", [])
    return _send_rich_otp(chat_id, rich, rows, txt)

def build_traffic_card():
    txt, markup = build_traffic_ui()   # plain fallback + keyboard (এটা পুরনো traffic-ও ছেঁটে ফেলে)
    cur = time.time()
    stats = {}
    for t in recent_traffic:
        if cur - t.get("time", 0) > 600:
            continue
        srv = t.get("service", "Unknown")
        iso = t.get("iso", "XX")
        stats.setdefault(srv, {}).setdefault(iso, {"count": 0})["count"] += 1

    tables = ""
    if not stats:
        tables = "<table bordered compact><tr><td>No recent traffic</td><td>—</td></tr></table>"
    else:
        srv_totals = sorted(((s, sum(c["count"] for c in cs.values()), cs) for s, cs in stats.items()),
                            key=lambda x: x[1], reverse=True)[:8]
        for srv, total, countries in srv_totals:
            app_full_name, prem_app_html = get_service_info_html(srv)
            rows = (f"<tr><td>{prem_app_html} <b>{html.escape(bold_unicode(app_full_name.upper()))}</b></td>"
                    f"<td><b>{total}</b></td></tr>")
            for iso, c in sorted(countries.items(), key=lambda x: x[1]["count"], reverse=True)[:7]:
                c_name = iso
                for fdata in bot_settings.get("premium_flags", {}).values():
                    if fdata.get("iso") == iso:
                        c_name = fdata.get("name", iso)
                        break
                pct = (c["count"] * 100.0 / total) if total else 0
                pct_text = f"{pct:.0f}%" if (pct >= 1 or pct == 0) else "<1%"
                rows += (f"<tr><td>{get_flag_info_html(iso)} {html.escape(c_name.upper())}</td>"
                         f"<td>{html.escape(pct_text)}</td></tr>")
            tables += f"<table bordered compact>{rows}</table>"
    updated = datetime.now().strftime("%I:%M %p")
    e_time = '<tg-emoji emoji-id="5336983442125001376">🕒</tg-emoji>'
    tables += (f"<table bordered compact><tr><td>{e_time} <b>{bold_unicode('UPDATED')}</b></td>"
               f"<td><b>{html.escape(updated)}</b></td></tr></table>")
    rich = f"<h2>🔥 {bold_unicode('10 MINUTE LIVE TRAFFIC')}</h2>{tables}"
    return rich, txt, markup

def send_traffic_card(chat_id):
    rich, txt, markup = build_traffic_card()
    rows = apply_button_config_to_markup(markup).get("inline_keyboard", [])
    return _send_rich_otp(chat_id, rich, rows, txt)

def refresh_traffic_card(chat_id, msg_id):
    rich, txt, markup = build_traffic_card()
    if edit_rich_card(chat_id, msg_id, rich, markup):
        return True
    rows = apply_button_config_to_markup(markup).get("inline_keyboard", [])
    if _send_rich_otp(chat_id, rich, rows, txt):
        delete_message(chat_id, msg_id)
        return True
    return False

# ==========================================
# 2FA CODE -> table card (Balance / Traffic card-er moto)
# ==========================================
_2fa_secret_store = {}   # callback_data 64 byte limit er jonno lomba secret er short id

def _2fa_cell(x, w, copy=False):
    t = str(x).strip() or "—"
    if len(t) > w:
        t = t[:w - 1] + "…"
    if copy and t != "—":
        return f"<code>{html.escape(t)}</code>" + "\u00a0" * (w - len(t))
    return f"<b>{html.escape(bold_unicode(t + chr(160) * (w - len(t))))}</b>"

def _2fa_width(markup):
    return min(40, max(get_otp_card_width(), kb_min_value_width(markup.get("inline_keyboard", []))))

def _2fa_row(emoji, label, value, w, copy=False):
    return f"<tr><td>{emoji} <b>{bold_unicode(label)}</b></td><td>{_2fa_cell(value, w, copy)}</td></tr>"

def _2fa_close_row():
    return [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]

def build_2fa_intro_card():
    """'2FA CODE' button er table card. (rich_html, plain_text, markup)"""
    plain = render_body_text("━━━━━━━━━━━━━━━\n《 🔐 <b>2FA ONLINE</b> 》\n━━━━━━━━━━━━━━━\n<i>Generate your 2FA security code instantly using your secret key.</i>\n━━━━━━━━━━━━━━━")
    markup = {"inline_keyboard": [
        [{"text": "Generate 2fa code", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "gen_2fa", "style": "success"}],
        _2fa_close_row()]}
    w = _2fa_width(markup)
    rows = (_2fa_row(PEM['lock'], "STEP 1", "Tap Generate", w)
            + _2fa_row(PEM['pin'], "STEP 2", "Send Secret Key", w)
            + _2fa_row(PEM['ok'], "STEP 3", "Get 2FA Code", w))
    rich = f"<h2>{PEM['lock']} · {bold_unicode('2FA ONLINE')}</h2><table bordered compact>{rows}</table>"
    return rich, plain, markup

def build_2fa_ask_card(error=False):
    """'Generate 2fa code' chepe key chaoar table card."""
    plain_txt = "━━━━━━━━━━━━━━━\n《 🔑 <b>ENTER 2FA KEY</b> 》\n━━━━━━━━━━━━━━━\n📝 <b>SEND YOUR 2FA SECRET KEY</b>\n━━━━━━━━━━━━━━━"
    if error:
        plain_txt += "\n❌ <b>Invalid Secret Key! Try again.</b>\n━━━━━━━━━━━━━━━"
    plain = render_body_text(plain_txt)
    markup = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_2fa", "style": "danger"}]]}
    w = _2fa_width(markup)
    e_key = _otp_article_emoji("code", "🔑")
    rows = _2fa_row(e_key, "STATUS", "Send Secret Key", w)
    if error:
        rows += _2fa_row(PEM['no'], "ERROR", "Invalid Key", w)
    rich = f"<h2>{e_key} · {bold_unicode('ENTER 2FA KEY')}</h2><table bordered compact>{rows}</table>"
    return rich, plain, markup

def _2fa_ref_data(secret):
    if len(secret) <= 50:
        return "ref_2fa_" + secret
    key = "#" + uuid.uuid4().hex[:12]
    _2fa_secret_store[key] = secret
    if len(_2fa_secret_store) > 2000:
        _2fa_secret_store.pop(next(iter(_2fa_secret_store)), None)
    return "ref_2fa_" + key

def build_2fa_code_card(secret, code, remaining):
    """Code dekhanor table card (CODE + EXPIRES IN)."""
    plain = render_body_text(
        f"━━━━━━━━━━━━━━━\n《 🔐 <b>2FA CODE</b> 》\n━━━━━━━━━━━━━━━\n"
        f"🔐 <b>CODE:</b> <code>{code}</code>\n━━━━━━━━━━━━━━━\n"
        f"🕓 <b>EXPIRES IN:</b> {remaining}s\n━━━━━━━━━━━━━━━")
    markup = {"inline_keyboard": [
        [{"text": f"Click to copy {code}", "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": code}, "style": "success"}],
        [{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": _2fa_ref_data(secret), "style": "primary"},
         {"text": "New Code", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "gen_2fa", "style": "danger"}],
        _2fa_close_row()]}
    w = _2fa_width(markup)
    e_time = '<tg-emoji emoji-id="5336983442125001376">🕒</tg-emoji>'
    rows = (_2fa_row(PEM['lock'], "CODE", code, w, copy=True)
            + _2fa_row(e_time, "EXPIRES IN", f"{remaining}s", w))
    rich = f"<h2>{PEM['lock']} · {bold_unicode('2FA CODE')}</h2><table bordered compact>{rows}</table>"
    return rich, plain, markup

def _parse_2fa_secret(text):
    """User er pathano key theke (secret, TOTP) ferot dey. Vul hole exception.
    Space / dash / choto-boro hater lekha / otpauth:// link shob cholbe."""
    t = str(text or "").strip()
    if t.lower().startswith("otpauth://"):
        totp = pyotp.parse_uri(t)
        if not isinstance(totp, pyotp.TOTP):
            raise ValueError("not a TOTP uri")
        secret = totp.secret
    else:
        secret = re.sub(r"[\s\-]", "", t).upper()
        if not secret:
            raise ValueError("empty key")
        totp = pyotp.TOTP(secret)
    totp.now()   # invalid base32 hole ekhanei exception
    return secret, totp

def _2fa_show(chat_id, msg_id, rich, plain, markup):
    """Table card dekhay: msg_id thakle oi message edit, na hole notun pathay.
    Final message_id ferot dey (edit na hole notun message e jay, purano ta muche dey)."""
    cfg = apply_button_config_to_markup(markup)
    if msg_id:
        if edit_rich_card(chat_id, msg_id, rich, markup):
            return msg_id
    mid, _res = _send_rich_card(chat_id, rich, cfg)
    if mid:
        if msg_id:
            delete_message(chat_id, msg_id)
        return mid
    # table card gelo na -> ager plain text system
    if msg_id:
        res = edit_message(chat_id, msg_id, plain, reply_markup=markup)
        if isinstance(res, dict) and (res.get("ok") or "not modified" in str(res.get("description", "")).lower()):
            return msg_id
    res = send_message(chat_id, plain, reply_markup=markup)
    new_id = ((res or {}).get("result") or {}).get("message_id") if isinstance(res, dict) else None
    if msg_id and new_id:
        delete_message(chat_id, msg_id)
    return new_id or msg_id

# ---- 2FA loading animation (key pathanor por code card ashar age) ----
_2FA_LOADING_FRAMES = [
    ("▰▱▱▱▱", ""),
    ("▰▰▰▱▱", ""),
    ("▰▰▰▰▰", " 100%"),
]
_2FA_FRAME_DELAY = 0.35   # 3 frame mile ~1-1.2 second

def build_2fa_loading_card(bar, pct=""):
    """'🔐 GENERATING… ▰▱▱▱▱' table card (Traffic / Leaderboard card er moto same table system)."""
    plain = render_body_text(
        f"━━━━━━━━━━━━━━━\n《 🔐 <b>GENERATING…</b> 》\n━━━━━━━━━━━━━━━\n"
        f"<b>{bar}{pct}</b>\n━━━━━━━━━━━━━━━")
    markup = {"inline_keyboard": [_2fa_close_row()]}
    w = _2fa_width(markup)
    rows = _2fa_row(PEM['lock'], "GENERATING…", f"{bar}{pct}", w)
    rich = f"<h2>{PEM['lock']} · {bold_unicode('2FA ONLINE')}</h2><table bordered compact>{rows}</table>"
    return rich, plain, markup

def _2fa_play_loading(chat_id, msg_id):
    """Loading frame gulo edit kore dekhay; shesh e (possibly bodlano) message_id ferot dey."""
    cur = msg_id
    for bar, pct in _2FA_LOADING_FRAMES:
        try:
            rich, plain, markup = build_2fa_loading_card(bar, pct)
            cur = _2fa_show(chat_id, cur, rich, plain, markup) or cur
        except Exception as e:
            print(f"⚠️ [2FA anim] frame failed: {e}")
            break
        time.sleep(_2FA_FRAME_DELAY)
    return cur

# ---- Traffic / Leaderboard: button chepe age loading animation, tarpor card open ----
def _build_loading_card_generic(title_emoji_html, title_plain_emoji, title, bar, pct=""):
    plain = render_body_text(
        f"━━━━━━━━━━━━━━━\n《 {title_plain_emoji} <b>{title}…</b> 》\n━━━━━━━━━━━━━━━\n"
        f"<b>{bar}{pct}</b>\n━━━━━━━━━━━━━━━")
    markup = {"inline_keyboard": [_2fa_close_row()]}
    w = _2fa_width(markup)
    rows = _2fa_row(title_emoji_html, "LOADING…", f"{bar}{pct}", w)
    rich = f"<h2>{title_emoji_html} · {bold_unicode(title)}</h2><table bordered compact>{rows}</table>"
    return rich, plain, markup

def _open_card_with_loading(chat_id, build_fn, title, emoji_html, plain_emoji):
    """Loading frame (▰▱▱▱▱ -> ▰▰▰▱▱ -> ▰▰▰▰▰ 100%) dekhay, tarpor oi message ei asol card edit kore open kore.
    build_fn() -> (rich, plain_txt, markup)"""
    mid = None
    for bar, pct in _2FA_LOADING_FRAMES:
        try:
            rich_l, plain_l, markup_l = _build_loading_card_generic(emoji_html, plain_emoji, title, bar, pct)
            mid = _2fa_show(chat_id, mid, rich_l, plain_l, markup_l) or mid
        except Exception as e:
            print(f"⚠️ [{title} anim] frame failed: {e}")
            break
        time.sleep(_2FA_FRAME_DELAY)
    # animation sesh -> fresh data diye asol card
    rich, txt, markup = build_fn()
    if mid and edit_rich_card(chat_id, mid, rich, markup):
        return mid
    rows = apply_button_config_to_markup(markup).get("inline_keyboard", [])
    if _send_rich_otp(chat_id, rich, rows, txt):
        if mid:
            delete_message(chat_id, mid)
        return None
    if mid:
        edit_message(chat_id, mid, txt, reply_markup=markup)
    else:
        send_message(chat_id, txt, reply_markup=markup)
    return mid

def open_traffic_with_loading(chat_id):
    return _open_card_with_loading(chat_id, build_traffic_card, "LIVE TRAFFIC", "🔥", "🔥")

def open_balance_with_loading(chat_id):
    return _open_card_with_loading(chat_id, lambda: build_balance_card(chat_id), "MY BALANCE", "💰", "💰")

def open_leaderboard_with_loading(chat_id):
    return _open_card_with_loading(chat_id, build_leaderboard_card, "LEADERBOARD", "🏆", "🏆")

def handle_message(msg):
    global total_uploaded_stats
    chat_id = msg["chat"]["id"]
    chat_type = msg["chat"].get("type", "private")
    
    if chat_type != "private":
        return
        
    text = msg.get("text", "")
    if text and not text.startswith("/") and chat_id not in user_states:
        text = BUTTON_LABEL_REVERSE.get(text.strip().casefold(), text)
    register_user_local(chat_id) # 🌟 Save User locally for Free Broadcasts!
    update_user_profile(chat_id, msg.get("from", {}))

    if is_user_banned(chat_id):
        send_message(chat_id, render_body_text("🚫 <b>You are banned from using this bot!</b>\nIf you think this is a mistake, please contact support."))
        return
    
    # --- REFERRAL FIX: Save inviter BEFORE Force Join ---
    if text.startswith("/start"):
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            inviter = int(parts[1])
            if inviter != chat_id:
                if db:
                    doc = db.collection('users').document(str(chat_id)).get()
                    if not doc.exists:
                        get_user(chat_id)
                        db.collection('users').document(str(chat_id)).update({"referred_by": inviter, "ref_paid": False})
                        
    if not check_force_join(chat_id):
        send_force_join_msg(chat_id)
        return
        
    MAIN_MENU_CMDS = [
        "GET NUMBER",
        "Search Number",
        "TRAFFIC",
        "LEADERBOARD",
        "BALANCE",
        "Refer",
        "REFER",
        "WITHDRAWAL",
        "SUPPORT",
        "LIVE SUPPORT",
        "Admin Panel",
        "2FA CODE",
        "2FA ONLINE",
    ]
    
    is_main_cmd = False
    if text in MAIN_MENU_CMDS or text.startswith("/start"):
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        is_main_cmd = True
    
    if chat_id in user_states and not is_main_cmd:
        state = user_states[chat_id]

        if state == "wait_button_color_name" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                temp_data.pop(chat_id, None)
                return
            button_name = text.strip()
            if not button_name:
                send_message(chat_id, render_body_text("❌ Please send a valid button name."))
                return
            temp_data[chat_id]["button_name"] = button_name
            user_states[chat_id] = "wait_button_color_choice"
            send_message(
                chat_id,
                render_body_text(
                    f"🎨 Select color for <b>{html.escape(button_name)}</b>:"
                ),
                reply_markup={
                    "inline_keyboard": [
                        [
                            {"text": "Green", "callback_data": "btn_color_green", "style": "success"},
                            {"text": "Red", "callback_data": "btn_color_red", "style": "danger"},
                        ],
                        [
                            {"text": "Blue", "callback_data": "btn_color_blue", "style": "primary"},
                            {"text": "Normal", "callback_data": "btn_color_normal", "style": "primary"},
                        ],
                        [
                            {"text": "Cancel", "callback_data": "system_settings", "style": "danger"}
                        ],
                    ]
                },
            )
            return

        if state == "wait_button_rename_name" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                temp_data.pop(chat_id, None)
                return
            temp_data.setdefault(chat_id, {})["button_name"] = text.strip()
            user_states[chat_id] = "wait_button_new_name"
            send_message(chat_id, render_body_text(f"\u270f\ufe0f Send the <b>new name</b> for <b>{html.escape(text.strip())}</b>.\nSend <code>reset</code> to restore the original name."), reply_markup=get_cancel_kb())
            return

        if state == "wait_button_new_name" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                temp_data.pop(chat_id, None)
                return
            original = temp_data.get(chat_id, {}).get("button_name", "").strip()
            new_name = text.strip()
            if not original:
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            if len(new_name) > 60:
                send_message(chat_id, render_body_text("\u274c Name is too long (max 60 characters). Send a shorter name."), reply_markup=get_cancel_kb())
                return
            if new_name.lower() in ("reset", "default", "original"):
                save_button_config(original, label="")
                done = f"\u2705 <b>{html.escape(original)}</b> is back to its original name."
            else:
                save_button_config(original, label=new_name)
                done = f"\u2705 <b>{html.escape(original)}</b> \u279c <b>{html.escape(new_name)}</b> saved.\nUsers will see the new name the next time the menu is shown (send /start to refresh the main menu)."
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(done), reply_markup=button_rename_keyboard(0))
            return

        if state == "wait_button_emoji_name" and text:
            if not is_admin(chat_id):
                del user_states[chat_id]
                temp_data.pop(chat_id, None)
                return
            button_name = text.strip()
            if not button_name:
                send_message(chat_id, render_body_text("❌ Please send a valid button name."))
                return
            temp_data[chat_id]["button_name"] = button_name
            user_states[chat_id] = "wait_button_emoji"
            send_message(
                chat_id,
                render_body_text(
                    f"✨ এখন <b>{html.escape(button_name)}</b> বাটনের জন্য একটি Premium custom emoji পাঠান।"
                ),
                reply_markup=get_cancel_kb(),
            )
            return

        if state == "wait_console_btn_name" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            new_name = text.strip()
            if not new_name or len(new_name) > 32:
                send_message(chat_id, render_body_text("❌ Name ১ থেকে ৩২ অক্ষরের মধ্যে দিন। আবার পাঠান।"), reply_markup=get_cancel_kb())
                return
            bot_settings.setdefault("console_btn", {}).setdefault("new", {})["name"] = new_name
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, console_btn_text(), reply_markup=console_btn_keyboard())
            return

        if state == "wait_console_btn_emoji" and msg.get("message_id"):
            if not is_admin(chat_id):
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            emoji_id = None
            for entity in msg.get("entities", []) + msg.get("caption_entities", []):
                if entity.get("type") == "custom_emoji" and entity.get("custom_emoji_id"):
                    emoji_id = entity["custom_emoji_id"]
                    break
            if not emoji_id:
                send_message(chat_id, render_body_text("❌ Premium custom emoji পাওয়া যায়নি। একটি premium emoji পাঠান।"), reply_markup=get_cancel_kb())
                return
            bot_settings.setdefault("console_btn", {}).setdefault("new", {})["emoji"] = str(emoji_id)
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, console_btn_text(), reply_markup=console_btn_keyboard())
            return

        if state == "wait_inbox_btn_emoji" and msg.get("message_id"):
            if not is_admin(chat_id):
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            emoji_id = None
            for entity in msg.get("entities", []) + msg.get("caption_entities", []):
                if entity.get("type") == "custom_emoji" and entity.get("custom_emoji_id"):
                    emoji_id = entity["custom_emoji_id"]
                    break
            if not emoji_id:
                send_message(chat_id, render_body_text("❌ Premium custom emoji পাওয়া যায়নি। একটি premium emoji পাঠান।"), reply_markup=get_cancel_kb())
                return
            _key = temp_data.get(chat_id, {}).get("ibtn_key")
            _orig = temp_data.get(chat_id, {}).get("msg_id")
            if _key in INBOX_BTN_DEFAULTS:
                bot_settings.setdefault("inbox_btn", {}).setdefault(_key, {})["emoji"] = str(emoji_id)
                save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            if _orig:
                edit_message(chat_id, _orig, render_body_text("✅ Emoji saved."), reply_markup=inbox_btn_menu_keyboard())
            else:
                send_message(chat_id, render_body_text("✅ Emoji saved."), reply_markup=inbox_btn_menu_keyboard())
            return

        if state == "wait_otp_tpl_emoji" and msg.get("message_id"):
            if not is_admin(chat_id):
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            emoji_id = None
            for entity in msg.get("entities", []) + msg.get("caption_entities", []):
                if entity.get("type") == "custom_emoji" and entity.get("custom_emoji_id"):
                    emoji_id = entity["custom_emoji_id"]
                    break
            if not emoji_id:
                send_message(chat_id, render_body_text("❌ Premium custom emoji পাওয়া যায়নি। একটি premium emoji পাঠান।"), reply_markup=get_cancel_kb())
                return
            _key = temp_data.get(chat_id, {}).get("otpe_key")
            _orig = temp_data.get(chat_id, {}).get("msg_id")
            if _key in OTP_TPL_EMOJI_INFO:
                bot_settings.setdefault("otp_tpl_emoji", {})[_key] = str(emoji_id)
                save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            _head = "✅ Emoji saved.\n\n✨ <b>OTP Template Emoji</b>"
            if _orig:
                edit_message(chat_id, _orig, render_body_text(_head), reply_markup=otp_tpl_emoji_menu_keyboard())
            else:
                send_message(chat_id, render_body_text(_head), reply_markup=otp_tpl_emoji_menu_keyboard())
            return

        if state == "wait_button_emoji" and msg.get("message_id"):
            if not is_admin(chat_id):
                del user_states[chat_id]
                temp_data.pop(chat_id, None)
                return
            emoji_id = None
            entities = msg.get("entities", []) + msg.get("caption_entities", [])
            for entity in entities:
                if entity.get("type") == "custom_emoji" and entity.get("custom_emoji_id"):
                    emoji_id = entity["custom_emoji_id"]
                    break
            if not emoji_id:
                send_message(
                    chat_id,
                    render_body_text("❌ Premium custom emoji পাওয়া যায়নি। একটি premium emoji পাঠান।"),
                    reply_markup=get_cancel_kb(),
                )
                return

            button_name = temp_data.get(chat_id, {}).get("button_name", "").strip()
            save_button_config(button_name, icon_custom_emoji_id=emoji_id)
            original_msg_id = temp_data.get(chat_id, {}).get("msg_id")
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            if original_msg_id:
                edit_message(
                    chat_id,
                    original_msg_id,
                    render_body_text(
                        f"✅ Emoji saved for <b>{html.escape(button_name)}</b>."
                    ),
                    reply_markup=system_settings_keyboard(),
                )
            else:
                send_message(chat_id, render_body_text("✅ Button emoji saved."))
            return

        # --- Live Support: forward the user's next message to every admin ---
        if state == "live_support" and msg.get("message_id"):
            message_id = msg["message_id"]
            user_info = msg.get("from", {})
            display_name = " ".join(
                part for part in [
                    user_info.get("first_name", ""),
                    user_info.get("last_name", ""),
                ] if part
            ).strip() or "User"
            username = user_info.get("username")
            username_line = f"\n👤 Username: @{username}" if username else ""
            admin_notice = (
                "━━━━━━━━━━━━━━━\n"
                "《 💬 <b>LIVE SUPPORT MESSAGE</b> 》\n"
                "━━━━━━━━━━━━━━━\n"
                f"👤 <b>User:</b> {html.escape(display_name)}\n"
                f"🆔 <b>User ID:</b> <code>{chat_id}</code>{username_line}\n"
                "━━━━━━━━━━━━━━━"
            )
            reply_kb = {
                "inline_keyboard": [[
                    {
                        "text": "Reply to User",
                        "icon_custom_emoji_id": "6271607783599117330",
                        "callback_data": f"support_reply_{chat_id}",
                        "style": "success",
                    }
                ]]
            }
            admin_ids = set(bot_settings.get("admins", []))
            admin_ids.add(OWNER_ID)
            delivered = False
            for admin_id in admin_ids:
                notice_result = send_message(
                    admin_id,
                    render_body_text(admin_notice),
                    reply_markup=reply_kb,
                )
                message_result = copy_message(admin_id, chat_id, message_id)
                if (notice_result and notice_result.get("ok")) or (
                    message_result and message_result.get("ok")
                ):
                    delivered = True

            if delivered:
                send_message(
                    chat_id,
                    render_body_text(
                        f"{PEM['ok']} Your message has been sent to Live Support.\n"
                        "Please wait for an admin reply."
                    ),
                )
            else:
                send_message(
                    chat_id,
                    render_body_text(
                        f"{PEM['no']} Live Support is temporarily unavailable. "
                        "Please try again later."
                    ),
                )
            del user_states[chat_id]
            if chat_id in temp_data:
                del temp_data[chat_id]
            return

        # --- Live Support: send the admin's reply to the selected user ---
        if state == "wait_for_support_reply" and text:
            target_user_id = temp_data.get(chat_id, {}).get("target_user_id")
            if not target_user_id:
                send_message(chat_id, render_body_text(f"{PEM['no']} Support request expired."))
                del user_states[chat_id]
                if chat_id in temp_data:
                    del temp_data[chat_id]
                return

            reply_text = text.strip()
            sent_result = send_message(
                target_user_id,
                render_body_text(
                    "━━━━━━━━━━━━━━━\n"
                    "《 💬 <b>LIVE SUPPORT REPLY</b> 》\n"
                    "━━━━━━━━━━━━━━━\n"
                    f"{html.escape(reply_text)}\n"
                    "━━━━━━━━━━━━━━━"
                ),
                reply_markup=main_menu(target_user_id),
            )
            if sent_result and sent_result.get("ok"):
                send_message(
                    chat_id,
                    render_body_text(f"{PEM['ok']} Reply sent to user <code>{target_user_id}</code>."),
                    reply_markup=main_menu(chat_id),
                )
            else:
                send_message(
                    chat_id,
                    render_body_text(f"{PEM['no']} Could not send the reply. The user may have blocked the bot."),
                )
            del user_states[chat_id]
            if chat_id in temp_data:
                del temp_data[chat_id]
            return
        
        # 🌟 Auto Captcha Panel Setup Flow 
        if state == "wait_for_cpanel_url" and text:
            temp_data[chat_id]["p_data"]["login_url"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_user"
            send_message(chat_id, render_body_text("2️⃣ <b>Username</b>\n➡️ Panel এর Username দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_user" and text:
            temp_data[chat_id]["p_data"]["username"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_pass"
            send_message(chat_id, render_body_text("3️⃣ <b>Password</b>\n➡️ Panel এর Password দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_pass" and text:
            temp_data[chat_id]["p_data"]["password"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_link"
            send_message(chat_id, render_body_text("4️⃣ <b>Message Link</b>\n➡️ যেখান থেকে SMS/OTP ডাটা (JSON) আসবে সেই Link দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_link" and text:
            temp_data[chat_id]["p_data"]["msg_link"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_name"
            send_message(chat_id, render_body_text("5️⃣ <b>Number Column Name</b>\n➡️ Data তে Number column এর নাম কী? (যেমন: number, phone):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_num_col_name" and text:
            temp_data[chat_id]["p_data"]["num_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_idx"
            send_message(chat_id, render_body_text("6️⃣ <b>Number Column Serial</b>\n➡️ Number Column এর Serial Number কত? (যেমন: 3, 5):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_num_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["num_col_idx"] = int(text)
                user_states[chat_id] = "wait_for_cpanel_msg_col_name"
                send_message(chat_id, render_body_text("7️⃣ <b>Message Column Name</b>\n➡️ Message/OTP column এর নাম কী? (যেমন: message, sms):"), reply_markup=get_cancel_kb())
            else:
                 send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_col_name" and text:
            temp_data[chat_id]["p_data"]["msg_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_col_idx"
            send_message(chat_id, render_body_text("8️⃣ <b>Message Column Serial</b>\n➡️ Message Column এর Serial Number কত? (যেমন: 5, 7):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["msg_col_idx"] = int(text)
                temp_data[chat_id]["p_data"]["login_status"] = "⏳ Pending Auto-Login..."
                
                # Save the panel configuration
                bot_settings["panels"].append(temp_data[chat_id]["p_data"])
                save_db()
                
                send_message(chat_id, render_body_text(f"{PEM['ok']} <b>Auto Captcha Panel Added Successfully!</b>\nবট এখন থেকে নিজেই ব্যাকগ্রাউন্ডে ক্যাপচা সলভ করে লগিন করে নিবে।"), reply_markup=main_menu(chat_id))
                
                msg_id = temp_data[chat_id]["msg_id"]
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_cpt_panels", "id": "internal"})
                
                del user_states[chat_id]
                del temp_data[chat_id]
            else:
                 send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return

        # --- User Management Flows ---
        elif state == "wait_for_um_bal_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Please send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                try:
                    doc = db.collection('users').document(str(target_uid)).get()
                    if not doc.exists:
                        send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                        return
                    current_bal = max(0.0, float(doc.to_dict().get('balance', 0.0) or 0.0))
                except Exception:
                    send_message(chat_id, render_body_text("❌ Could not read this user right now. Please try again."), reply_markup=get_cancel_kb())
                    return
            else:
                current_bal = max(0.0, float(get_user(target_uid).get("balance", 0.0) or 0.0))
            temp_data[chat_id]["target_uid"] = target_uid
            user_states[chat_id] = "wait_for_um_bal_amt"
            send_message(chat_id, render_body_text(f"✅ User found!\n💰 Current Balance: {current_bal} BDT\n\n📝 Send the amount to ADD (e.g. 50) or REMOVE (e.g. -50).\n🔄 Send <b>0</b> to set the balance to 0:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_bal_amt" and text:
            try:
                amt = float(text.strip())
                target_uid = temp_data[chat_id]["target_uid"]
                _reset = (amt == 0)          # 0 = reset the balance to 0
                applied = update_balance(target_uid, -1e15 if _reset else amt)
                new_bal = float(get_user(target_uid).get("balance", 0.0) or 0.0)
                _note = ""
                if amt < 0 and abs(applied) + 1e-9 < abs(amt):
                    _note = f"\n⚠️ Balance can't go below 0, so only {abs(applied):g} BDT was removed."
                send_message(chat_id, render_body_text(f"{PEM['ok']} Balance updated successfully for {target_uid}!\n💰 New Balance: {new_bal:.2f} BDT{_note}"), reply_markup=main_menu(chat_id))
                if abs(applied) > 1e-9:
                    if _reset:
                        send_message(target_uid, render_body_text("🔔 Your balance has been reset to <b>0 BDT</b> by an Admin."))
                    else:
                        send_message(target_uid, render_body_text(f"🔔 Your balance has been adjusted by <b>{applied:g} BDT</b> by an Admin."))
                del user_states[chat_id]
                del temp_data[chat_id]
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid amount! Please send a number."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_otp_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Please send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            target_user = get_user(target_uid)
            current_rate = bot_settings.get("user_otp_rates", {}).get(str(target_uid), target_user.get("otp_rate"))
            current_text = "service default" if current_rate is None else f"{float(current_rate):g} BDT/OTP"
            temp_data[chat_id]["target_uid"] = target_uid
            user_states[chat_id] = "wait_for_um_otp_amt"
            send_message(
                chat_id,
                render_body_text(
                    f"✅ User found: <code>{target_uid}</code>\n"
                    f"💸 Current personal OTP rate: <b>{current_text}</b>\n\n"
                    "📝 Send the new rate per OTP (example: <code>0.50</code>).\n"
                    "Send <code>default</code> to remove the personal rate and use service rate."
                ),
                reply_markup=get_cancel_kb(),
            )
            return

        elif state == "wait_for_um_otp_amt" and text:
            target_uid = temp_data[chat_id]["target_uid"]
            rate_text = text.strip().lower()
            user_rates = bot_settings.setdefault("user_otp_rates", {})
            if rate_text in ("default", "reset", "remove", "clear"):
                user_rates.pop(str(target_uid), None)
                if db:
                    try:
                        db.collection("users").document(str(target_uid)).set({"otp_rate": None}, merge=True)
                    except Exception:
                        pass
                result_text = f"{PEM['ok']} Personal OTP rate removed for <code>{target_uid}</code>."
            else:
                try:
                    rate = float(rate_text)
                    if rate < 0:
                        raise ValueError
                    user_rates[str(target_uid)] = rate
                    if db:
                        try:
                            db.collection("users").document(str(target_uid)).set({"otp_rate": rate}, merge=True)
                        except Exception:
                            pass
                    result_text = f"{PEM['ok']} Personal OTP rate for <code>{target_uid}</code> is now <b>{rate:g} BDT/OTP</b>."
                except ValueError:
                    send_message(chat_id, render_body_text("❌ Invalid rate. Send a non-negative number or <code>default</code>."), reply_markup=get_cancel_kb())
                    return
            save_db()
            send_message(chat_id, render_body_text(result_text), reply_markup=main_menu(chat_id))
            try:
                send_message(target_uid, render_body_text(f"🔔 Your OTP earning rate was updated by an Admin.\nNew rate: <b>{rate_text}</b>"))
            except Exception:
                pass
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_service_rate_name" and text:
            service = text.strip().upper()
            if not service or len(service) > 50:
                send_message(chat_id, render_body_text("❌ Invalid service name. Try again."), reply_markup=get_cancel_kb())
                return
            temp_data[chat_id]["service"] = service
            user_states[chat_id] = "wait_for_service_rate_value"
            current_rate = bot_settings.get("service_otp_rates", {}).get(service)
            current_text = "global default" if current_rate is None else f"{float(current_rate):g} BDT/OTP"
            send_message(
                chat_id,
                render_body_text(
                    f"⚙️ Service: <b>{html.escape(service)}</b>\n"
                    f"Current rate: <b>{current_text}</b>\n\n"
                    "📝 Send the new OTP rate (example: <code>0.50</code>).\n"
                    "Send <code>default</code> to use the global rate."
                ),
                reply_markup=get_cancel_kb(),
            )
            return

        elif state == "wait_for_service_rate_value" and text:
            service = temp_data[chat_id]["service"]
            rate_text = text.strip().lower()
            service_rates = bot_settings.setdefault("service_otp_rates", {})
            if rate_text in ("default", "reset", "remove", "clear"):
                service_rates.pop(service, None)
                result_text = f"{PEM['ok']} <b>{html.escape(service)}</b> now uses the global OTP rate."
            else:
                try:
                    rate = float(rate_text)
                    if rate < 0:
                        raise ValueError
                    service_rates[service] = rate
                    result_text = f"{PEM['ok']} <b>{html.escape(service)}</b> rate set to <b>{rate:g} BDT/OTP</b>."
                except ValueError:
                    send_message(chat_id, render_body_text("❌ Invalid rate. Send a non-negative number or <code>default</code>."), reply_markup=get_cancel_kb())
                    return
            save_db()
            send_message(chat_id, render_body_text(result_text), reply_markup=service_otp_rates_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_cfw_service" and text:
            name = re.sub(r"[^A-Za-z0-9 ]", "", text).strip().upper()
            if not name or len(name) > 30:
                send_message(chat_id, render_body_text("❌ Invalid service name. Try again."), reply_markup=get_cancel_kb())
                return
            get_console_fw_services()[name] = True
            save_db()
            send_message(chat_id, console_fw_text(), reply_markup=console_fw_keyboard())
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            return

        elif state == "wait_for_cty_rate_name" and text:
            country = text.strip().upper()
            if not country or len(country) > 50:
                send_message(chat_id, render_body_text("❌ Invalid country name. Try again."), reply_markup=get_cancel_kb())
                return
            temp_data[chat_id]["country"] = country
            user_states[chat_id] = "wait_for_cty_rate_value"
            cur = get_country_rate_by_name(country)
            cur_text = "global default" if cur is None else f"{fmt_bdt(cur)} BDT/OTP"
            send_message(chat_id, render_body_text(
                f"🌍 Country: <b>{html.escape(country)}</b>\nCurrent rate: <b>{cur_text}</b>\n\n"
                "📝 Send the new rate per OTP (example: <code>0.50</code>), or <code>default</code> to remove it."),
                reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_cty_rate_value" and text:
            country = temp_data[chat_id]["country"]
            rate_text = text.strip().lower()
            if rate_text in ("default", "reset", "remove", "clear"):
                set_country_rate(country, None)
                result_text = f"{PEM['ok']} <b>{html.escape(country)}</b> now uses the default rate."
            else:
                try:
                    rate = float(rate_text)
                    if rate < 0: raise ValueError
                except ValueError:
                    send_message(chat_id, render_body_text("❌ Invalid rate. Send a non-negative number or <code>default</code>."), reply_markup=get_cancel_kb())
                    return
                set_country_rate(country, rate)
                result_text = f"{PEM['ok']} <b>{html.escape(country)}</b> rate set to <b>{fmt_bdt(rate)} BDT/OTP</b>."
            send_message(chat_id, render_body_text(result_text), reply_markup=country_otp_rates_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_sc_rate_name" and text:
            country = text.strip().upper()
            if not country or len(country) > 50:
                send_message(chat_id, render_body_text("❌ Invalid country name. Try again."), reply_markup=get_cancel_kb())
                return
            temp_data[chat_id]["country"] = country
            user_states[chat_id] = "wait_for_sc_rate_value"
            service = temp_data[chat_id]["service"]
            cur = get_service_country_rate(service, country)
            cur_text = "default (no separate rate)" if cur is None else f"{fmt_bdt(cur)} BDT/OTP"
            send_message(chat_id, render_body_text(
                f"⚙️ Service: <b>{html.escape(service)}</b>\n🌍 Country: <b>{html.escape(country)}</b>\nCurrent rate: <b>{cur_text}</b>\n\n"
                "📝 Send the new rate per OTP (example: <code>0.50</code>), or <code>default</code> to remove it."),
                reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_sc_rate_value" and text:
            service = temp_data[chat_id]["service"]
            country = temp_data[chat_id]["country"]
            rate_text = text.strip().lower()
            if rate_text in ("default", "reset", "remove", "clear"):
                set_service_country_rate(service, country, None)
                result_text = f"{PEM['ok']} <b>{html.escape(service)}</b> › <b>{html.escape(country)}</b> now uses the default rate."
            else:
                try:
                    rate = float(rate_text)
                    if rate < 0: raise ValueError
                except ValueError:
                    send_message(chat_id, render_body_text("❌ Invalid rate. Send a non-negative number or <code>default</code>."), reply_markup=get_cancel_kb())
                    return
                set_service_country_rate(service, country, rate)
                result_text = f"{PEM['ok']} <b>{html.escape(service)}</b> › <b>{html.escape(country)}</b> rate set to <b>{fmt_bdt(rate)} BDT/OTP</b>."
            send_message(chat_id, render_body_text(result_text), reply_markup=service_country_rates_keyboard(service))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_um_ban_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc_ref = db.collection('users').document(str(target_uid))
                doc = doc_ref.get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                current_status = doc.to_dict().get("banned", False)
                new_status = not current_status
                doc_ref.update({"banned": new_status})
                
                user_banned_cache[target_uid] = {'banned': new_status, 'time': time.time()}
                
                status_text = "BANNED 🚫" if new_status else "UNBANNED ✅"
                send_message(chat_id, render_body_text(f"✅ User {target_uid} has been {status_text}!"), reply_markup=main_menu(chat_id))
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_um_prof_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                try:
                    doc = db.collection('users').document(str(target_uid)).get()
                    if not doc.exists:
                        send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                        return
                    data = doc.to_dict()
                except Exception:
                    send_message(chat_id, render_body_text("❌ Could not read this user right now. Please try again."), reply_markup=get_cancel_kb())
                    return
            else:
                data = get_user(target_uid)
            personal_rate = bot_settings.get("user_otp_rates", {}).get(str(target_uid), data.get("otp_rate"))
            if personal_rate is not None:
                try:
                    effective_rate = float(personal_rate)
                    effective_rate_text = f"{effective_rate:g} BDT/OTP"
                except (TypeError, ValueError):
                    effective_rate_text = "Invalid personal override"
                rate_source = "personal override"
            else:
                effective_rate_text = f"service-specific (global fallback: {get_service_otp_rate(''):g} BDT/OTP)"
                rate_source = "service/global default"
            is_verified = True if data.get('total_otps', 0) > 0 else data.get('verified', False)
            service_otp_summary = format_user_service_otp_counts(data)
            prof_text = f"""➖➖➖➖➖➖➖➖
👤 <b>USER PROFILE</b>
➖➖➖➖➖➖➖➖
🆔 ID: <code>{target_uid}</code>
💰 Balance: {max(0.0, float(data.get('balance', 0.0) or 0.0))} BDT
🤝 Total Refers: {data.get('total_refers', 0)}
🔐 Total OTPs: {data.get('total_otps', 0)}
📊 <b>OTPs by Service:</b>
{service_otp_summary}
💸 Effective OTP Rate: {effective_rate_text}
🧩 Rate Source: {rate_source}
✅ Verified: {is_verified}
🚫 Banned: {data.get('banned', False)}
➖➖➖➖➖➖➖➖"""
            kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]}
            send_message(chat_id, render_body_text(prof_text), reply_markup=kb)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_payout_service" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            name = text.strip().upper()
            if not name or len(name) > 50:
                send_message(chat_id, render_body_text("❌ Invalid service name. Try again."), reply_markup=get_cancel_kb())
                return
            key = _otp_service_count_key(name)
            lst = payout_services_list()
            note = "already added" if key in lst else "added"
            if key not in lst:
                lst.append(key)
                save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"✅ Service <b>{html.escape(key)}</b> {note}.\n\n" + payout_menu_text()), reply_markup=payout_menu_keyboard())
            return

        elif state == "wait_for_payout_uid" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            _uid_s = text.strip()
            if not _uid_s.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            _uid = int(_uid_s)
            _data = None
            if db:
                try:
                    _doc = db.collection('users').document(str(_uid)).get()
                    if not _doc.exists:
                        send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                        return
                    _data = _doc.to_dict()
                except Exception:
                    send_message(chat_id, render_body_text("❌ Could not read this user right now. Please try again."), reply_markup=get_cancel_kb())
                    return
            else:
                _data = get_user(_uid)
            _kb = {"inline_keyboard": [[{"text": "Check Another", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "payout_user", "style": "success"}],
                                       [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "payout_menu", "style": "primary"}]]}
            send_message(chat_id, render_body_text(build_payout_user_report(_uid, _data or {})), reply_markup=_kb)
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            return

        elif state == "wait_for_um_report_uid" and text:
            _uid_s = text.strip()
            if not _uid_s.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            _uid = int(_uid_s)
            _data = None
            if db:
                try:
                    _doc = db.collection('users').document(str(_uid)).get()
                    if not _doc.exists:
                        send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                        return
                    _data = _doc.to_dict()
                except Exception:
                    send_message(chat_id, render_body_text("❌ Could not read this user right now. Please try again."), reply_markup=get_cancel_kb())
                    return
            else:
                _data = get_user(_uid)
            _rich, _plain = build_user_otp_report(_uid, _data or {})
            _kb = [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]
            _send_rich_otp(chat_id, _rich, _kb, _plain)
            del user_states[chat_id]
            temp_data.pop(chat_id, None)
            return

        # --- Menu Design Flow ---
        elif state == "wait_for_menu_text" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                formatted_html_text = extract_premium_html(msg)
                
                bot_settings["custom_messages"][menu_key]["text"] = formatted_html_text
                save_db()
                
                delete_message(chat_id, msg["message_id"])
                
                preview_text = render_body_text(formatted_html_text)
                success_text = f"{PEM['ok']} <b>Message Body Updated successfully!</b>\n\n🎨 <b>Editing: {menu_key.upper()}</b>\n\nPreview of current Text:\n{preview_text}"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(success_text), reply_markup=menu_edit_options_keyboard(menu_key))
            except Exception as e:
                send_message(chat_id, f"❌ Error saving text: {e}")
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return
            
        elif state == "wait_for_menu_btn" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                if "-" in text:
                    parts = text.split("-", 1)
                    btn_text = parts[0].strip()
                    btn_url = parts[1].strip()
                    
                    emoji_id = None
                    emoji_char = ""
                    for ent in msg.get("entities", []):
                        if ent.get("type") == "custom_emoji":
                            emoji_id = ent.get("custom_emoji_id")
                            offset = ent.get("offset", 0)
                            length = ent.get("length", 0)
                            b_text = text.encode('utf-16-le')
                            emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                            break
                            
                    if emoji_char:
                        btn_text = btn_text.replace(emoji_char, "").strip()
                        
                    btn_data = {"text": btn_text, "url": btn_url, "style": "primary"}
                    if emoji_id:
                        btn_data["icon_custom_emoji_id"] = emoji_id
                        
                    bot_settings["custom_messages"][menu_key]["buttons"].append(btn_data)
                    save_db()
                    delete_message(chat_id, msg["message_id"])
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"{PEM['gear']} <b>Edit Inline Buttons: {menu_key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(menu_key))
                else:
                    send_message(chat_id, render_body_text(f"{PEM['no']} Invalid format. Use <code>Button Text - https://link.com</code>"))
            except Exception as e:
                 pass
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_for_test_service" and text:
            temp_data[chat_id]["service"] = text.strip()
            user_states[chat_id] = "wait_for_test_number"
            send_message(chat_id, render_body_text("📝 Send the Number (e.g. +8801712345678):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_number" and text:
            temp_data[chat_id]["number"] = text.strip()
            user_states[chat_id] = "wait_for_test_otp"
            send_message(chat_id, render_body_text("📝 Send the OTP (e.g. 556677):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_otp" and text:
            temp_data[chat_id]["otp"] = text.strip()
            user_states[chat_id] = "wait_for_test_lang"
            send_message(chat_id, render_body_text("📝 Send the Language (e.g. EN, AR):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_lang" and text:
            lang = text.strip().upper()
            if not lang.startswith("#"):
                lang = "#" + lang
                
            srv = temp_data[chat_id]["service"]
            num = temp_data[chat_id]["number"]
            otp = temp_data[chat_id]["otp"]
            
            masked = mask_number(num)
            prem_flag_html = get_flag_info_html(num)
            char, iso = get_flag_and_code(num)
            app_full_name, prem_app_html = get_service_info_html(srv, otp_template=True)
            
            display_num_test = num if str(num).startswith("+") else f"+{num}"
            _fw_send_otp(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num_test, lang, otp)
                
            send_message(chat_id, render_body_text(f"{PEM['ok']} Test message formatted and sent to all Forward Groups!"), reply_markup=main_menu(chat_id))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_emoji_extract":
            entities = msg.get("entities", [])
            custom_emoji_id = None
            emoji_text = ""
            for ent in entities:
                if ent.get("type") == "custom_emoji":
                    custom_emoji_id = ent.get("custom_emoji_id")
                    offset = ent.get("offset", 0)
                    length = ent.get("length", 0)
                    b_text = msg.get("text", "").encode('utf-16-le')
                    emoji_text = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                    break
            
            if custom_emoji_id:
                temp_data[chat_id] = {"id": custom_emoji_id, "char": emoji_text}
                user_states[chat_id] = "wait_for_emoji_details"
                send_message(chat_id, render_body_text(f"{PEM['ok']} Emoji ID পাওয়া গেছে: <code>{custom_emoji_id}</code>\n\n📌 এখন এটি সেভ করার জন্য টাইপ এবং নাম লিখুন।\n\n<b>ফরমেট:</b>\n`FLAG | 880 | BD | Bangladesh`\nঅথবা\n`APP | WhatsApp`"), reply_markup=get_cancel_kb())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} কোনো Premium Emoji পাওয়া যায়নি! দয়া করে Custom Emoji সেন্ড করুন।"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_emoji_details" and text:
            parts = [p.strip() for p in text.split("|")]
            mode = parts[0].upper()
            eid = temp_data[chat_id]["id"]
            char = temp_data[chat_id]["char"]
            
            if mode == "FLAG" and len(parts) == 4:
                code, iso, name = parts[1], parts[2], parts[3]
                bot_settings["premium_flags"][code] = {"char": char, "iso": iso.upper(), "name": name, "id": eid}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} Flag Emoji সেভ হয়েছে!\nCode: {code} | Name: {name}"), reply_markup=emoji_settings_keyboard())
            elif mode == "APP" and len(parts) == 2:
                name = parts[1]
                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name.title()}
                apply_fixed_app_emojis()
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} App Emoji সেভ হয়েছে!\nName: {name}"), reply_markup=emoji_settings_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} ফরম্যাট ভুল!\n\nসঠিক ফরম্যাট:\n`FLAG | 880 | BD | Bangladesh`\n`APP | WhatsApp`"))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state in ["wait_for_flag_txt", "wait_for_app_txt"] and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            content = requests.get(f"{FILE_URL}{file_path}").text
            
            mode = "flags" if state == "wait_for_flag_txt" else "apps"
            count = 0
            
            if mode == "flags":
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            prefix_str = line[:json_match.start()].strip()
                            code_match = re.search(r'\((\d+)\)', prefix_str)
                            iso_match = re.search(r'\(([A-Za-z]+)\)', prefix_str)
                            
                            if code_match and iso_match and char and eid:
                                code = code_match.group(1)
                                iso = iso_match.group(1).upper()
                                name = prefix_str.replace(f"({code})", "").replace(f"({iso_match.group(1)})", "").replace(char, "").strip()
                                eid = str(eid)
                                # shared dial codes: keep the main country, never let Wales/Canada/etc. overwrite UK/US
                                if name.lower() == "wales": continue
                                if code == "1" and iso != "US": continue
                                if code == "358" and iso != "FI": continue
                                if code == "7" and iso == "KZ":
                                    for kz_code in ("76", "77"):
                                        bot_settings["premium_flags"][kz_code] = {"char": char, "iso": iso, "name": name, "id": eid}
                                    count += 1
                                    continue
                                if code == "79" and iso == "RU": code = "7"
                                bot_settings["premium_flags"][code] = {"char": char, "iso": iso, "name": name, "id": eid}
                                count += 1
                        except: pass
            else:
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            name_part = line[:json_match.start()].strip()
                            name = name_part.replace(char, '').strip() if char else name_part
                            
                            if char and eid and name:
                                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": str(eid), "name": name}
                                count += 1
                        except: pass
            
            apply_fixed_app_emojis()
            save_db()
            send_message(chat_id, render_body_text(f"{PEM['ok']} Successfully loaded {count} Emojis!"), reply_markup=emoji_settings_keyboard())
            del user_states[chat_id]
            return

        elif state == "wait_for_broadcast":
            msg_id = msg["message_id"]
            send_message(chat_id, render_body_text(f"{PEM['ok']} Broadcast started..."))
            threading.Thread(target=broadcast_copymessage, args=(chat_id, msg_id)).start()
            del user_states[chat_id]
            return

        elif state == "wait_for_txt" and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            file_content = requests.get(f"{FILE_URL}{file_path}").text
            
            temp_data[chat_id] = {"numbers": file_content.splitlines(), "filename": doc["file_name"]}
            user_states[chat_id] = "wait_for_service"
            send_message(chat_id, render_body_text(f"{PEM['ok']} File received.\n\n📌 Enter the service name (e.g., WHATSAPP):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_service" and text:
            temp_data[chat_id]["service"] = text.upper()
            user_states[chat_id] = "wait_for_country"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Service set.\n\n🌍 Enter the country name (e.g., YEMEN):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_country" and text:
            temp_data[chat_id]["country"] = text.upper()
            user_states[chat_id] = "wait_for_country_rate"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Country set: <b>{html.escape(text.upper())}</b>\n\n💸 Send the <b>country OTP rate</b> for <b>{html.escape(temp_data[chat_id].get('service', ''))}</b> (BDT per OTP), example: <code>0.50</code>\nএই rate শুধু এই service-এর জন্য। Send <code>default</code> to use the normal rate."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_country_rate" and text:
            rate_text = text.strip().lower()
            if rate_text in ("default", "reset", "remove", "clear"):
                country_rate = None
            else:
                try:
                    country_rate = float(rate_text)
                    if country_rate < 0: raise ValueError
                except ValueError:
                    send_message(chat_id, render_body_text("❌ Invalid rate. Send a non-negative number (e.g. 0.50) or <code>default</code>."), reply_markup=get_cancel_kb())
                    return
            country = temp_data[chat_id]["country"]
            service = temp_data[chat_id]["service"]
            raw_numbers = temp_data[chat_id]["numbers"]
            
            clean_nums = []
            for num in raw_numbers:
                num = num.strip()
                if num:
                    if not num.startswith('+'): num = '+' + num
                    clean_nums.append(num)
            
            set_service_country_rate(service, country, country_rate, clean_nums[0] if clean_nums else None)

            batch_id = str(uuid.uuid4())[:8]
            number_batches[batch_id] = {"filename": temp_data[chat_id]["filename"], "service": service, "country": country, "rate": country_rate, "numbers": [{"num": n, "shares": 0, "used_by": []} for n in clean_nums]}
            total_uploaded_stats += len(clean_nums)
            save_db()
            
            app_full_name, prem_app_html = get_service_info_html(service)
            prem_flag_html = get_flag_info_html(clean_nums[0]) if clean_nums else f"{PEM['world']} "
            
            broadcast_txt = f"➖➖➖➖➖➖➖➖\n《 NEW NUMBERS 》\n➖➖➖➖➖➖➖➖\n{prem_flag_html} {country} {prem_app_html} {service}\n➖➖➖➖➖➖➖➖\n📤 Total Added: <b>{len(clean_nums)}</b>\n➖➖➖➖➖➖➖➖\nUse /start to get your numbers!"
            broadcast_txt = render_body_text(broadcast_txt)
            
            send_message(chat_id, render_body_text(f"{PEM['ok']} Numbers added to local stock!\n🌍 Country: <b>{html.escape(country)}</b>\n💸 Rate: <b>{(fmt_bdt(country_rate) + ' BDT/OTP') if country_rate is not None else 'default'}</b>\nStarting broadcast..."))
            
            def simple_broadcast(txt):
                b_session = requests.Session()
                url = f"{BASE_URL}/sendMessage"
                for u_id in list(all_known_users):
                    try:
                        b_session.post(url, json={"chat_id": u_id, "text": txt, "parse_mode": "HTML", "disable_web_page_preview": True}, timeout=5)
                    except: pass
                    time.sleep(0.035)
            threading.Thread(target=simple_broadcast, args=(broadcast_txt,)).start()

            # Also announce in every OTP group
            group_txt = render_body_text(
                f'{prem_flag_html} <tg-emoji emoji-id="5231071730449004635">⭐</tg-emoji> <b>NEW NUMBER ADD {len(clean_nums)}</b>\n'
                f'<tg-emoji emoji-id="5228843986747147814">⭐</tg-emoji> <b>ALL USER WORK START NOW</b> <tg-emoji emoji-id="6161366173658126965">⭐</tg-emoji>\n'
                f'<b>Earning Now More Revenue</b> <tg-emoji emoji-id="6307740024905408162">⭐</tg-emoji>'
            )
            def group_broadcast(txt):
                for fw in list(bot_settings.get("fw_groups", [])):
                    try:
                        kb = []
                        if BOT_USERNAME:
                            kb.append([{"text": "Get Number", "icon_custom_emoji_id": "6291804901668297930", "url": f"https://t.me/{str(BOT_USERNAME).lstrip('@')}", "style": "primary"}])
                        kb += build_fw_button_rows(fw)
                        send_console_message(fw["chat_id"], txt, kb)
                    except Exception as e:
                        print(f"[NEW-NUMBER-FW] group send error: {e}")
                    time.sleep(1)
            threading.Thread(target=group_broadcast, args=(group_txt,), daemon=True).start()
            
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_stex_key" and text:
            bot_settings["stex_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ StexSMS API Key Added! Total Keys: {len(bot_settings.get('stex_keys', []))}"), reply_markup=stex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_voltx_key" and text:
            bot_settings["voltx_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Voltx API Key Added! Total Keys: {len(bot_settings.get('voltx_keys', []))}"), reply_markup=voltx_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_univ_key" and text:
            _uk = text.strip()
            _m = re.search(r"token=([^&\s]+)", _uk)          # admin may paste the full URL -> keep only the token
            if _m: _uk = _m.group(1)
            _uk = re.sub(r"^\s*Bearer\s+", "", _uk, flags=re.I).strip()
            _ukeys = bot_settings.setdefault("univ_keys", [])
            if _uk and _uk not in _ukeys: _ukeys.append(_uk)
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Universal Token Added! Total Tokens: {len(_ukeys)}"), reply_markup=univ_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_ivas_key" and text:
            _ik = re.sub(r"^\s*Bearer\s+", "", text.strip(), flags=re.I).strip()
            _ikeys = bot_settings.setdefault("ivas_keys", [])
            if _ik and _ik not in _ikeys: _ikeys.append(_ik)
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ IVAS API Key Added! Total Keys: {len(_ikeys)}"), reply_markup=ivas_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_ivsc" and text:
            code = text.strip().replace("+", "")
            if "ivas_search_countries" not in bot_settings: bot_settings["ivas_search_countries"] = []
            if code and code not in bot_settings["ivas_search_countries"]: bot_settings["ivas_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "ivas_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_iv_srv_name" and text:
            srv = text.strip().upper().replace("_", " ")
            if "ivas_services" not in bot_settings: bot_settings["ivas_services"] = {}
            if srv not in bot_settings["ivas_services"]: bot_settings["ivas_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_ivas_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_iv_cnt_name" and text:
            cnt = text.strip().replace("_", " ")
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["ivas_services"][srv]: bot_settings["ivas_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"iv_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_iv_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "").replace("_", " ")
            if new_range and new_range not in bot_settings["ivas_services"][srv][cnt]:
                bot_settings["ivas_services"][srv][cnt].append(new_range)
                # digit prefixes are also allowed for the normal "search number" box (text range names are not)
                if new_range.isdigit():
                    if "ivas_search_countries" not in bot_settings:
                        bot_settings["ivas_search_countries"] = []
                    if new_range not in bot_settings["ivas_search_countries"]:
                        bot_settings["ivas_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"iv_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_zenex_key" and text:
            bot_settings.setdefault("zenex_keys", []).append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Zenex API Key Added! Total Keys: {len(bot_settings.get('zenex_keys', []))}"), reply_markup=zenex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_zsc" and text:
            code = text.strip().replace("+", "")
            if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []
            bot_settings["zenex_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "zenex_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_zx_srv_name" and text:
            srv = text.strip().upper()
            if "zenex_services" not in bot_settings: bot_settings["zenex_services"] = {}
            if srv not in bot_settings["zenex_services"]: bot_settings["zenex_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_zenex_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_zx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["zenex_services"][srv]: bot_settings["zenex_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_zx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")

            if new_range not in bot_settings["zenex_services"][srv][cnt]:
                bot_settings["zenex_services"][srv][cnt].append(new_range)

                if "zenex_search_countries" not in bot_settings:
                    bot_settings["zenex_search_countries"] = []
                if new_range not in bot_settings["zenex_search_countries"]:
                    bot_settings["zenex_search_countries"].append(new_range)

                save_db()

            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_sc" and text:
            code = text.strip().replace("+", "")
            if "search_countries" not in bot_settings: bot_settings["search_countries"] = []
            bot_settings["search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            kb = []
            for idx, c in enumerate(bot_settings.get("search_countries", [])):
                kb.append([{"text": f"❌ Delete {c}", "callback_data": f"del_sc_{idx}", "style": "danger"}])
            kb.append([{"text": "➕ Add Country Code", "callback_data": "add_search_country", "style": "success"}])
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_vsc" and text:
            code = text.strip().replace("+", "")
            if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []
            bot_settings["voltx_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "voltx_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_nx_srv_name" and text:
            srv = text.strip().upper()
            if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
            if srv not in bot_settings["stex_services"]: bot_settings["stex_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_stex_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["stex_services"][srv]: bot_settings["stex_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            
            if new_range not in bot_settings["stex_services"][srv][cnt]:
                bot_settings["stex_services"][srv][cnt].append(new_range)
                
                if "search_countries" not in bot_settings:
                    bot_settings["search_countries"] = []
                if new_range not in bot_settings["search_countries"]:
                    bot_settings["search_countries"].append(new_range)
                    
                save_db()
                
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_srv_name" and text:
            srv = text.strip().upper()
            if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
            if srv not in bot_settings["voltx_services"]: bot_settings["voltx_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_voltx_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["voltx_services"][srv]: bot_settings["voltx_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            
            if new_range not in bot_settings["voltx_services"][srv][cnt]:
                bot_settings["voltx_services"][srv][cnt].append(new_range)
                
                if "voltx_search_countries" not in bot_settings:
                    bot_settings["voltx_search_countries"] = []
                if new_range not in bot_settings["voltx_search_countries"]:
                    bot_settings["voltx_search_countries"].append(new_range)
                    
                save_db()
                
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_wm" and text:
            bot_settings["w_methods"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fj" and text:
            _tok = text.strip().split()
            _link = next((t for t in _tok if t.lower().startswith(("http://", "https://", "t.me/"))), None)
            _idtok = next((t for t in _tok if t != _link), None)
            _private = bool(_link) and ("/+" in _link or "joinchat" in _link)
            if _idtok:
                _ch = parse_chat_id(_idtok)
            elif _link and not _private:
                _ch = parse_chat_id(_link)
            else:
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(
                    "❌ Private invite link থেকে channel চেনা যায় না।\n\nএভাবে পাঠান (ID + link):\n<code>-1001234567890 https://t.me/+AbCdEf</code>"),
                    reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})
                return
            if _ch not in bot_settings["fj_channels"]:
                bot_settings["fj_channels"].append(_ch)
            if _link:
                bot_settings.setdefault("fj_links", {})[_ch] = _link if _link.startswith("http") else "https://" + _link
            save_db()
            delete_message(chat_id, msg["message_id"])
            _bid = get_bot_id()
            _chk = api_call("getChatMember", {"chat_id": _ch, "user_id": _bid}) if _bid else {}
            _st = ((_chk.get("result") or {}).get("status") if isinstance(_chk, dict) and _chk.get("ok") else None)
            if _st in ("administrator", "creator"):
                _note = f"✅ <code>{html.escape(_ch)}</code> added — bot is admin there."
            else:
                _why = (_chk.get("description") if isinstance(_chk, dict) else "") or "bot is not an admin"
                _note = f"⚠️ <code>{html.escape(_ch)}</code> added, কিন্তু bot চেক করতে পারছে না ({html.escape(str(_why)[:100])}). Bot-কে channel-এর Admin বানান, নাহলে force join কাজ করবে না।"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"🔗 <b>FORCE JOIN SYSTEM</b>\n{_note}\n<i>(Admin-রা force join থেকে বাদ — test করতে অন্য account ব্যবহার করুন)</i>"), reply_markup=fj_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_adm" and text:
            if text.isdigit():
                bot_settings["admins"].append(int(text))
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("👥 <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fw_id" and text:
            bot_settings["fw_groups"].append({"chat_id": text.strip(), "buttons": []})
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_fw_btn" and text:
            fw_idx = temp_data[chat_id]["fw_idx"]
            if "-" in text:
                parts = text.split("-", 1)
                btn_text = parts[0].strip()
                btn_url = parts[1].strip()
                
                emoji_id = None
                emoji_char = ""
                for ent in msg.get("entities", []):
                    if ent.get("type") == "custom_emoji":
                        emoji_id = ent.get("custom_emoji_id")
                        offset = ent.get("offset", 0)
                        length = ent.get("length", 0)
                        b_text = text.encode('utf-16-le')
                        emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                        break
                
                if emoji_char:
                    btn_text = btn_text.replace(emoji_char, "").strip()
                    
                btn_data = {"text": btn_text, "url": btn_url}
                if emoji_id:
                    btn_data["icon_custom_emoji_id"] = emoji_id
                    
                bot_settings["fw_groups"][fw_idx]["buttons"].append(btn_data)
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][fw_idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(fw_idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_otp_link" and text:
            bot_settings["otp_link"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_panel_name" and text:
            p_name = text.strip()
            t_key = temp_data[chat_id].get("add_type", "api")
            msg_id = temp_data[chat_id]["msg_id"]
            delete_message(chat_id, msg["message_id"])
            
            if t_key == "logc":
                user_states[chat_id] = "wait_for_cpanel_url"
                temp_data[chat_id] = {"msg_id": msg_id, "p_data": {
                    "name": p_name, "type": "Auto Captcha Panel", "status": "ON", "records": 0, "login_status": "⏳ Pending First Login"
                }}
                edit_message(chat_id, msg_id, render_body_text("1️⃣ <b>Login URL</b>\n➡️ Panel এর Login Link দিন:"), reply_markup=get_cancel_kb())
                return
            else:
                bot_settings["panels"].append({
                    "name": p_name, "type": "API Panel", "status": "OFF", "api_url": "", "token": "", "records": 0
                })
                save_db()
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_api_panels", "id": "internal"})
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                return

        elif state == "wait_for_p_api" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_tok" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["token"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_fapi" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["full_api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_rec" and text:
            if text.isdigit():
                idx = temp_data[chat_id]["p_idx"]
                bot_settings["panels"][idx]["records"] = int(text)
                save_db()
                delete_message(chat_id, msg["message_id"])
                p = bot_settings["panels"][idx]
                
                ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number! Try again."), reply_markup=get_cancel_kb())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "set_rm":
            msg_id = temp_data[chat_id]["msg_id"]
            key = temp_data[chat_id]["key"]
            try:
                if key in ["min_withdraw", "otp_reward", "refer_reward"]: bot_settings[key] = float(text)
                elif key in ["cooldown", "num_req", "num_share"]: bot_settings[key] = int(text)
                elif key == "otp_per_number_limit": bot_settings[key] = max(0, int(text))
                else: bot_settings[key] = text
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>RM CONTROL PANEL</b>"), reply_markup=rm_control_keyboard())
            except:
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>RM CONTROL PANEL</b>\n\n❌ Invalid value!"), reply_markup=rm_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_search" and text:
            query = text.strip().replace("+", "")
            if not query.isdigit() or len(query) < 3 or len(query) > 9:
                send_message(chat_id, render_body_text("❌ Please enter a valid 3 to 9 digit number!"))
                return
                
            expire_previous_number(chat_id)
            wait_msg = send_message(chat_id, render_body_text('<tg-emoji emoji-id="5341498088408234504">⌛</tg-emoji> <i>Processing... Finding Number...</i>'))
            wait_msg_id = wait_msg.get("result", {}).get("message_id")
            
            # 🌟 ১. প্রথমে Local থেকে নাম্বার খুঁজবে (যে কোনো দেশের জন্য)
            found_indices = []
            for b_id, b_data in number_batches.items():
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))
            
            fetched_nums = []
            assigned_rate_context = {}
            if not found_indices:
                # 🌟 ২. যদি Local এ না পায়, তখন চেক করবে Voltx বা StexSMS থেকে আনা যাবে কি না
                stex_allowed = bot_settings.get("search_countries", [])
                voltx_allowed = bot_settings.get("voltx_search_countries", [])
                zenex_allowed_s = bot_settings.get("zenex_search_countries", [])
                is_zenex_allowed = any(query.startswith(c) for c in zenex_allowed_s) if zenex_allowed_s else False
                ivas_allowed_s = bot_settings.get("ivas_search_countries", [])
                is_ivas_allowed = any(query.startswith(c) for c in ivas_allowed_s) if ivas_allowed_s else False
                
                # ফিক্স: অ্যাডমিন প্যানেলে দেশ এড না থাকলে অটোমেটিক Block করে দেবে
                is_stex_allowed = any(query.startswith(c) for c in stex_allowed) if stex_allowed else False
                is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
                
                if not is_stex_allowed and not is_voltx_allowed and not is_zenex_allowed and not is_ivas_allowed:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ This country code is not allowed!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return
                    
                if wait_msg_id: edit_message(chat_id, wait_msg_id, render_body_text('<tg-emoji emoji-id="5341498088408234504">⌛</tg-emoji> <i>Processing... Finding Number via API...</i>'))
                
                is_voltx_used = False
                is_zenex_used = False
                is_ivas_used = False
                req_count = bot_settings.get("num_req", 1)
                
                # 🌟 প্রথমে Voltx চেক করবে
                if is_voltx_allowed:
                    voltx_keys = bot_settings.get("voltx_keys", [])
                    for _ in range(req_count):
                        if len(fetched_nums) >= req_count: break
                        for api_key in voltx_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = requests.post(f"{VOLTX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    voltx_assigned_numbers[num_str] = chat_id 
                                    is_voltx_used = True
                                    global total_assigned_stats
                                    total_assigned_stats += 1
                                    break # শুধু api_key লুপ ব্রেক করবে, যাতে পরের নাম্বার আনতে পারে
                            except: continue

                # 🌟 Voltx এ না পেলে বা আরও নাম্বার লাগলে StexSMS তে চেক করবে
                if len(fetched_nums) < req_count and is_stex_allowed:
                    stex_keys = bot_settings.get("stex_keys", [])
                    
                    for _ in range(req_count - len(fetched_nums)): 
                        for api_key in stex_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = requests.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                data = res.json()
                                if data.get("meta", {}).get("code") == 200 and data.get("data"):
                                    num_str = str(data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    stex_assigned_numbers[num_str] = chat_id 
                                    total_assigned_stats += 1
                                    break 
                            except: continue

                # Zenex (Stex/Voltx এ না পেলে)
                if len(fetched_nums) < req_count and is_zenex_allowed and not is_voltx_used:
                    for _ in range(req_count - len(fetched_nums)):
                        _zn = zenex_get_number(query, chat_id=chat_id)
                        if not _zn:
                            break
                        fetched_nums.append(_zn)
                        zenex_assigned_numbers[_zn] = chat_id
                        is_zenex_used = True
                        total_assigned_stats += 1

                # IVAS (number pool) - when Voltx/Zenex did not serve this range
                if len(fetched_nums) < req_count and is_ivas_allowed and not is_voltx_used and not is_zenex_used:
                    for _ in range(req_count - len(fetched_nums)):
                        _in = ivas_get_number(query, chat_id=chat_id)
                        if not _in:
                            break
                        fetched_nums.append(_in)
                        is_ivas_used = True
                        total_assigned_stats += 1
                        
                if not fetched_nums:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ Number out of stock!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return
                save_db()
            else:
                random.shuffle(found_indices)
                for b_id, idx in found_indices:
                    if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                    n_obj = number_batches[b_id]["numbers"][idx]
                    num_str = n_obj["num"]
                    
                    fetched_nums.append(num_str)
                    _batch = number_batches[b_id]
                    assigned_rate_context[normalize_phone_number(num_str)] = {
                        "service": _batch.get("service", ""),
                        "country": _batch.get("country", ""),
                        "rate": _batch.get("rate"),
                    }
                    
                    n_obj["shares"] += 1
                    n_obj["used_by"].append(chat_id)
                    total_assigned_stats += 1
                    
                    if n_obj["shares"] >= bot_settings.get("num_share", 1):
                        n_obj["to_remove"] = True
                        used_numbers_list.append(num_str)
                
                for b_id in number_batches:
                    number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
                save_db()
                
            kb = []
            flags_db = bot_settings.get("premium_flags", {})
            country_emoji_html = ""
            for num in fetched_nums:
                char_flag, iso = get_flag_and_code(num)
                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                flag_emoji_id = "5780471598922337683"
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data: 
                            flag_emoji_id = flag_data["id"]
                            country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                        break
                if not country_emoji_html: country_emoji_html = char_flag
                kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "primary"}])
            
            vtx_ext = "_vtx" if 'is_voltx_used' in locals() and is_voltx_used else ("_zen" if 'is_zenex_used' in locals() and is_zenex_used else ("_ivs" if 'is_ivas_used' in locals() and is_ivas_used else ""))
            kb.append(recent_otp_button_row())
            kb.append(cc_button_row())
            kb.append([{"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_s_{query}{vtx_ext}", "style": "danger"}])
            
            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns: 
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
                
            kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])
            
            custom_star_html = f'<tg-emoji emoji-id="5305517382138112561">⭐️</tg-emoji>'
            text_numbers = render_body_text(f"{country_emoji_html} {custom_star_html} NEW NUMBER\n")
            
            _rsess = try_rich_number_card(chat_id, wait_msg_id, fetched_nums, country_emoji_html, kb, rate_ctx=assigned_rate_context, text=text_numbers)
            if _rsess:
                user_active_sessions[chat_id] = _rsess
                return
            if wait_msg_id:
                play_number_animation(chat_id, wait_msg_id)
                edit_message(chat_id, wait_msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
                user_active_sessions[chat_id] = {
                    "msg_id": wait_msg_id,
                    "nums": fetched_nums,
                    "number_rate_context": assigned_rate_context,
                    "text": text_numbers,
                    "reply_markup": {"inline_keyboard": copy.deepcopy(kb)},
                }
            else:
                play_number_animation(chat_id)
                msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
                if msg_res and "result" in msg_res:
                    user_active_sessions[chat_id] = {
                        "msg_id": msg_res["result"]["message_id"],
                        "nums": fetched_nums,
                        "number_rate_context": assigned_rate_context,
                        "text": text_numbers,
                        "reply_markup": {"inline_keyboard": copy.deepcopy(kb)},
                    }
            return
            
        elif state == "wait_for_withdraw_amount" and text:
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            try:
                amount = float(text.strip())
                bal = temp_data[chat_id]["balance"]
                min_w = bot_settings['min_withdraw']
                
                if amount < min_w:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ Minimum withdrawal is {min_w} BDT!\n💰 Balance: {bal} BDT\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return
                if amount > bal:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ You don't have enough balance!\n💰 Balance: {bal} BDT\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return
                    
                temp_data[chat_id]["amount"] = amount
                user_states[chat_id] = "wait_for_withdraw_number"
                if msg_id_to_edit:
                    edit_message(chat_id, msg_id_to_edit, render_body_text(f"✅ Amount: {amount} BDT\n\n📱 Now send your <b>{temp_data[chat_id]['method']}</b> account number:"), reply_markup=get_cancel_kb())
            except ValueError:
                if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text("❌ Invalid amount!\n\n📝 Please send a valid number:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_2fa_key" and text:
            msg_id_to_edit = temp_data.get(chat_id, {}).get("msg_id")
            delete_message(chat_id, msg.get("message_id")) # ইউজারের মেসেজ ডিলিট

            if not msg_id_to_edit:
                send_message(chat_id, render_body_text("❌ Error: Message not found. Try again."))
                del user_states[chat_id]
                return

            try:
                secret, totp = _parse_2fa_secret(text)
                code = totp.now()
            except Exception:
                secret = None
            if secret is None:
                rich, plain, markup = build_2fa_ask_card(error=True)
                new_id = _2fa_show(chat_id, msg_id_to_edit, rich, plain, markup)
                if new_id and chat_id in temp_data:
                    temp_data[chat_id]["msg_id"] = new_id
            else:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                # Loading animation: 🔐 GENERATING… ▰▱▱▱▱ -> ▰▰▰▱▱ -> ▰▰▰▰▰ 100% -> code card
                msg_id_to_edit = _2fa_play_loading(chat_id, msg_id_to_edit)
                code = totp.now()   # animation er por fresh code
                remaining_time = 30 - (int(time.time()) % 30)
                rich, plain, markup = build_2fa_code_card(secret, code, remaining_time)
                _2fa_show(chat_id, msg_id_to_edit, rich, plain, markup)
            return
        elif state == "wait_for_withdraw_number":
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            
            method = temp_data[chat_id]["method"]
            amount = temp_data[chat_id]["amount"]
            number = text
            req_id = f"W_{str(uuid.uuid4())[:6].upper()}"
            
            first_name = msg.get("from", {}).get("first_name", "User")
            last_name = msg.get("from", {}).get("last_name", "")
            full_name = f"{first_name} {last_name}".strip()
            
            _pw_id, _pw = user_pending_withdrawal(chat_id)
            if _pw_id:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                send_message(chat_id, render_body_text(pending_withdrawal_block_text(_pw_id, _pw)), reply_markup=main_menu(chat_id))
                return
            if not try_deduct_balance(chat_id, amount):
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                send_message(chat_id, render_body_text(f"{PEM['no']} <b>Your balance is not enough for this withdrawal.</b>\n💰 Current Balance: {float(get_user(chat_id).get('balance', 0.0) or 0.0):.2f} BDT"), reply_markup=main_menu(chat_id))
                return
            pending_withdrawals[req_id] = {
                "user_id": chat_id,
                "amount": amount,
                "method": method,
                "number": number,
                "full_name": full_name,
                "status": "pending",
                "created_at": datetime.now().isoformat(),
            }
            save_db()
            _fs_pending_save(req_id, pending_withdrawals[req_id])
            payout_log_withdraw_async(req_id, pending_withdrawals[req_id], "pending")
            
            # Withdrawal history is kept in the local DB (not Firebase)
            lb_record_withdrawal(req_id, chat_id, amount, method)
                
            notify_admins_of_withdrawal(req_id, pending_withdrawals[req_id])
            
            kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
            success_text = f"{PEM['ok']} Your withdrawal request has been submitted!\n\n🧾 <b>Req ID:</b> {req_id}\n💰 <b>Amount:</b> {amount} BDT\n🏦 <b>Method:</b> {method}\n📱 <b>Number:</b> <code>{number}</code>"
            
            if msg_id_to_edit:
                edit_message(chat_id, msg_id_to_edit, render_body_text(success_text), reply_markup=kb)
            else:
                send_message(chat_id, render_body_text(success_text), reply_markup=kb)
                
            del user_states[chat_id]
            del temp_data[chat_id]
            return

    # --- Console 'New Number' deep link (from OTP group) ---
    if text.startswith("/start"):
        _sp = text.split(maxsplit=1)
        _payload = _sp[1].strip() if len(_sp) > 1 else ""
        if _payload == "recent_otp":
            try:
                delete_message(chat_id, msg.get("message_id"))   # ট্যাপে যাওয়া "/start recent_otp" মেসেজ মুছে দেয়
            except Exception:
                pass
            if not open_recent_otp_table(chat_id):
                _nr = send_message(chat_id, "📭 No OTP received yet.")
                try:
                    _nid = (_nr or {}).get("result", {}).get("message_id")
                    if _nid:
                        threading.Timer(4, delete_message, args=(chat_id, _nid)).start()
                except Exception:
                    pass
            return
        _g = re.match(r"^getnum_(VTX|STXR|ZNX)_([A-Za-z0-9]{1,40})_(\d{3,9})$", _payload)
        if _g:
            handle_console_number_request(chat_id, _g.group(1) == "VTX", _g.group(3), _g.group(2),
                                          source=("z" if _g.group(1) == "ZNX" else None))
            return
        _m = re.match(r"^cr([sv])_(\d{3,9})_([A-Za-z0-9]{1,30})$", _payload)
        if _m:
            handle_console_number_request(chat_id, _m.group(1) == "v", _m.group(2), _m.group(3))
            return

    # --- Regular Commands ---
    if text.startswith("/start"):
        get_user(chat_id)
        
        # --- PROCESS PENDING REFERRAL ---
        if db:
            doc = db.collection('users').document(str(chat_id)).get()
            if doc.exists:
                u_data = doc.to_dict()
                if u_data.get("referred_by") and not u_data.get("ref_paid"):
                    inviter = u_data["referred_by"]
                    db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                    reward = bot_settings.get("refer_reward", 0.2)
                    update_balance(inviter, reward)
                    lb_add_ref(inviter)
                    db.collection('users').document(str(inviter)).update({"total_refers": firestore.Increment(1)})
                    if inviter in user_cache:
                        user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                    ref_msg = (
                        f"{PEM['gift']} <b>New Referral !</b>\n"
                        f"------------------\n"
                        f"🔥 <b>You Received {reward} BDT</b>\n"
                        f"------------------\n"
                        f"{PEM['user']} <b>From User ID:</b> <code>{chat_id}</code>"
                    )
                    send_message(inviter, render_body_text(ref_msg))
                    
        c_msg = bot_settings["custom_messages"].get("start", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['hi']} Welcome!"))
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        
        if kb:
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})
            send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        else:
            send_message(chat_id, txt, reply_markup=main_menu(chat_id))
            
    elif text == "TRAFFIC":
        open_traffic_with_loading(chat_id)

    elif text == "LEADERBOARD":
        open_leaderboard_with_loading(chat_id)
        
    elif text == "BALANCE":
        open_balance_with_loading(chat_id)

    elif text == "Refer" or text == "REFER":
        u_data = get_user(chat_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
        c_msg = bot_settings["custom_messages"].get("refer", {})
        
        raw_txt = c_msg.get("text", f"{PEM['gift']} Refer").replace("{ref_link}", ref_link).replace("{total_ref}", str(u_data.get('total_refers', 0))).replace("{ref_reward}", str(bot_settings['refer_reward']))
        txt = render_body_text(raw_txt)
        
        kb = [[{"text": "COPY LINK", "icon_custom_emoji_id": "5192739271886282680", "copy_text": {"text": ref_link}, "style": "success"}]]
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "CLOSE", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "WITHDRAWAL":
        if not bot_settings["withdraw_on"]:
            send_message(chat_id, render_body_text(f"{PEM['no']} Withdrawals are currently disabled."))
            return
        _pw_id, _pw = user_pending_withdrawal(chat_id)
        if _pw_id:
            send_message(chat_id, render_body_text(pending_withdrawal_block_text(_pw_id, _pw)))
            return
        
        u_data = get_user(chat_id)
        bal = max(0.0, float(u_data.get('balance', 0.0) or 0.0))
        
        c_msg = bot_settings["custom_messages"].get("withdrawal", {})
        raw_txt = c_msg.get("text", "Withdrawal").replace("{bal}", str(bal)).replace("{total_otp}", str(u_data.get('total_otps', 0))).replace("{total_ref}", str(u_data.get('total_refers', 0))).replace("{min_w}", str(bot_settings['min_withdraw']))
        txt = render_body_text(raw_txt)
        
        kb = []
        for m in bot_settings["w_methods"]:
            kb.append([{"text": m.strip(), "icon_custom_emoji_id": "5190899075968441286", "callback_data": f"sel_wm_{m.strip()}", "style": "primary"}])
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "Admin Panel" and is_admin(chat_id):
        sync_pending_from_fs()
        send_message(chat_id, get_admin_text(), reply_markup=admin_panel_keyboard())

    elif text == "GET NUMBER":
        remove_recent_otp_view(chat_id)
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        ivas_srvs = set(bot_settings.get("ivas_services", {}).keys())
        all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(ivas_srvs)
        
        if not all_services:
            send_message(chat_id, render_body_text(f"{PEM['no']} No numbers or services available!"))
        else:
            c_msg = bot_settings["custom_messages"].get("get_number", {})
            txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))
            
            kb = build_service_rows(all_services)
            
            for b in c_msg.get("buttons", []): 
                b_copy = b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
            kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
            
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "Search Number":
        remove_recent_otp_view(chat_id)
        user_states[chat_id] = "wait_for_search"
        c_msg = bot_settings["custom_messages"].get("search_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['num']} Search Number"))
        kb = [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "2FA CODE" or text == "2FA ONLINE" or text == "🔐 2FA ONLINE":
        rich, plain, markup = build_2fa_intro_card()
        _2fa_show(chat_id, None, rich, plain, markup)

    elif text == "SUPPORT" or text == "LIVE SUPPORT":
        # আগে user-কে confirm করানো হবে: admin-কে message পাঠাবে কিনা
        user_states.pop(chat_id, None)
        txt = render_body_text(
            f"{PEM['msg']} <b>LIVE SUPPORT</b>\n\n"
            "আপনি কি admin কে message পাঠাতে চান?"
        )
        send_message(
            chat_id,
            txt,
            reply_markup={
                "inline_keyboard": [[
                    {
                        "text": "YES, SEND",
                        "icon_custom_emoji_id": "5352694861990501856",
                        "callback_data": "support_confirm_yes",
                        "style": "success",
                    },
                    {
                        "text": "NO, CANCEL",
                        "icon_custom_emoji_id": "5420130255174145507",
                        "callback_data": "support_confirm_no",
                        "style": "danger",
                    },
                ]]
            },
        )

def expire_previous_number(chat_id):
    remove_recent_otp_view(chat_id)   # নতুন number নিলে Recent OTP table নিজে থেকে মুছে যায়
    if chat_id in user_active_sessions:
        prev_data = user_active_sessions[chat_id]
        prev_msg_id = prev_data["msg_id"]
        nums = prev_data["nums"]
        
        # StexSMS সিস্টেম থেকে রিমুভ করা যাতে ইনবক্সে আর মেসেজ না যায়
        for num in nums:
            if num in stex_assigned_numbers:
                del stex_assigned_numbers[num]
            if num in zenex_assigned_numbers:
                del zenex_assigned_numbers[num]
            if num in ivas_assigned_numbers:
                del ivas_assigned_numbers[num]
                ivas_assigned_ts.pop(num, None)
        save_db()
        
        if prev_data.get("rich"):
            # নতুন number নিলে পুরনো table মুছে যাবে
            try:
                delete_message(chat_id, prev_msg_id)
            except:
                pass
        else:
            # আগের মেসেজ ইডিট করে Expired বাটন বসানো
            kb = [[{"text": "Number Expired", "icon_custom_emoji_id": "5336997731481193790", "callback_data": "ignore", "style": "danger"}]]
            try:
                edit_number_card(chat_id, prev_msg_id, "NEW NUMBER\n", {"inline_keyboard": kb}, rich=False)
            except:
                pass
        del user_active_sessions[chat_id]

# ==========================================
# Callback Query Handler
# ==========================================
def handle_callback(call):
    global total_assigned_stats
    chat_id = call["message"]["chat"]["id"]
    chat_type = call["message"]["chat"].get("type", "private")
    data = call.get("data", "")

    # 🌟 Button Loading Fix: বাটন চাপার সাথে সাথেই টেলিগ্রামকে Response দিয়ে দেওয়া, যাতে বাটন আটকে না থাকে!
    if not data.startswith("test_p_conn_") and not data.startswith("c_n_") and not data.startswith("g_c_") and data != "recent_otp":
        try: threading.Thread(target=answer_callback, args=(call["id"],)).start()
        except: pass

    if chat_type != "private" and not (data.startswith("wapp_") or data.startswith("wrej_")):
        return

    msg_id = call["message"]["message_id"]

    if chat_type == "private":
        if is_user_banned(chat_id):
            answer_callback(call["id"], "🚫 You are banned from using this bot!", show_alert=True)
            return

        if not check_force_join(chat_id) and data != "check_fj":
            send_force_join_msg(chat_id)
            return

    if data == "check_fj":
        _fj_ok, msg_id = _fj_check_with_loading(chat_id, msg_id)
        if _fj_ok:
            answer_callback(call["id"])
            _from = call.get("from", {}) or {}
            threading.Thread(target=fj_record_join, args=(chat_id, _from.get("first_name", ""), _from.get("username", "")), daemon=True).start()
            delete_message(chat_id, msg_id)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Thanks for joining! You can now use the bot."), reply_markup=main_menu(chat_id))
            
            # --- PROCESS PENDING REFERRAL ---
            if db:
                doc = db.collection('users').document(str(chat_id)).get()
                if doc.exists:
                    u_data = doc.to_dict()
                    if u_data.get("referred_by") and not u_data.get("ref_paid"):
                        inviter = u_data["referred_by"]
                        db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                        reward = bot_settings.get("refer_reward", 0.2)
                        update_balance(inviter, reward)
                        lb_add_ref(inviter)
                        db.collection('users').document(str(inviter)).update({"total_refers": firestore.Increment(1)})
                        if inviter in user_cache:
                            user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                        ref_msg = (
                            f"{PEM['gift']} <b>New Referral !</b>\n"
                            f"------------------\n"
                            f"🔥 <b>You Received {reward} BDT</b>\n"
                            f"------------------\n"
                            f"{PEM['user']} <b>From User ID:</b> <code>{chat_id}</code>"
                        )
                        send_message(inviter, render_body_text(ref_msg))
        else:
            answer_callback(call["id"], "❌ You haven't joined all channels yet!", show_alert=True)
        return

    if data == "close_msg":
        delete_message(chat_id, msg_id)
        
    elif data == "support_confirm_yes":
        user_states[chat_id] = "live_support"
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                f"{PEM['msg']} <b>LIVE SUPPORT</b>\n\n"
                "Send your message and our admin will reply shortly."
            ),
            reply_markup={
                "inline_keyboard": [[
                    {
                        "text": "CANCEL",
                        "icon_custom_emoji_id": "5420130255174145507",
                        "callback_data": "cancel_state",
                        "style": "danger",
                    }
                ]]
            },
        )
        answer_callback(call["id"])

    elif data == "support_confirm_no":
        if user_states.get(chat_id) == "live_support":
            del user_states[chat_id]
        delete_message(chat_id, msg_id)
        answer_callback(call["id"], "❌ Cancelled.")

    elif data.startswith("support_reply_"):
        if not is_admin(chat_id):
            answer_callback(
                call["id"],
                "🚫 Only Bot Admins can reply to support messages.",
                show_alert=True,
            )
            return
        try:
            target_user_id = int(data.replace("support_reply_", "", 1))
        except ValueError:
            answer_callback(call["id"], "❌ Invalid support request.", show_alert=True)
            return

        user_states[chat_id] = "wait_for_support_reply"
        temp_data[chat_id] = {
            "msg_id": msg_id,
            "target_user_id": target_user_id,
        }
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                f"💬 <b>Reply to User:</b> <code>{target_user_id}</code>\n\n"
                "Send the reply message now."
            ),
            reply_markup=get_cancel_kb(),
        )

    elif data == "open_refer":
        u_data = get_user(chat_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
        c_msg = bot_settings["custom_messages"].get("refer", {})
        raw_txt = (
            c_msg.get("text", f"{PEM['gift']} Refer")
            .replace("{ref_link}", ref_link)
            .replace("{total_ref}", str(u_data.get("total_refers", 0)))
            .replace("{ref_reward}", str(bot_settings["refer_reward"]))
        )
        keyboard = [
            [
                {
                    "text": "COPY LINK",
                    "icon_custom_emoji_id": "5192739271886282680",
                    "copy_text": {"text": ref_link},
                    "style": "success",
                }
            ]
        ]
        for button in c_msg.get("buttons", []):
            button_copy = button.copy()
            if "style" not in button_copy:
                button_copy["style"] = "primary"
            keyboard.append([button_copy])
        keyboard.append(
            [
                {
                    "text": "CLOSE",
                    "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": "close_msg",
                    "style": "danger",
                }
            ]
        )
        edit_or_replace(chat_id, msg_id, render_body_text(raw_txt), {"inline_keyboard": keyboard})

    elif data == "open_withdrawal":
        if not bot_settings["withdraw_on"]:
            answer_callback(
                call["id"],
                "❌ Withdrawals are currently disabled.",
                show_alert=True,
            )
            return

        _pw_id, _pw = user_pending_withdrawal(chat_id)
        if _pw_id:
            answer_callback(call["id"], "⏳ আপনার একটি Withdrawal Request এখনো Pending আছে। Admin Approve/Reject করার পর নতুন Request দিতে পারবেন।", show_alert=True)
            return

        u_data = get_user(chat_id)
        bal = max(0.0, float(u_data.get("balance", 0.0) or 0.0))
        c_msg = bot_settings["custom_messages"].get("withdrawal", {})
        raw_txt = (
            c_msg.get("text", "Withdrawal")
            .replace("{bal}", str(bal))
            .replace("{total_otp}", str(u_data.get("total_otps", 0)))
            .replace("{total_ref}", str(u_data.get("total_refers", 0)))
            .replace("{min_w}", str(bot_settings["min_withdraw"]))
        )
        keyboard = []
        for method in bot_settings["w_methods"]:
            keyboard.append(
                [
                    {
                        "text": method.strip(),
                        "icon_custom_emoji_id": "5190899075968441286",
                        "callback_data": f"sel_wm_{method.strip()}",
                        "style": "primary",
                    }
                ]
            )
        for button in c_msg.get("buttons", []):
            button_copy = button.copy()
            if "style" not in button_copy:
                button_copy["style"] = "primary"
            keyboard.append([button_copy])
        keyboard.append(
            [
                {
                    "text": "CANCEL",
                    "icon_custom_emoji_id": "5420130255174145507",
                    "callback_data": "close_msg",
                    "style": "danger",
                }
            ]
        )
        edit_or_replace(chat_id, msg_id, render_body_text(raw_txt), {"inline_keyboard": keyboard})

    elif data == "cancel_state":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        delete_message(chat_id, msg_id)

    elif data == "cancel_2fa":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        rich, plain, markup = build_2fa_intro_card()
        _2fa_show(chat_id, msg_id, rich, plain, markup)
        answer_callback(call["id"])

    elif data == "gen_2fa":
        user_states[chat_id] = "wait_for_2fa_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        rich, plain, markup = build_2fa_ask_card()
        new_id = _2fa_show(chat_id, msg_id, rich, plain, markup)
        if new_id:
            temp_data[chat_id] = {"msg_id": new_id}
        answer_callback(call["id"])

    elif data.startswith("ref_2fa_"):
        secret = data[len("ref_2fa_"):]
        if secret.startswith("#"):
            secret = _2fa_secret_store.get(secret, "")
        try:
            if not secret:
                raise ValueError("secret expired")
            secret, totp = _parse_2fa_secret(secret)
            code = totp.now()
            remaining_time = 30 - (int(time.time()) % 30)
            rich, plain, markup = build_2fa_code_card(secret, code, remaining_time)
            _2fa_show(chat_id, msg_id, rich, plain, markup)
            answer_callback(call["id"])
        except Exception:
            answer_callback(call["id"], "❌ Error refreshing code! Press New Code.", show_alert=True)

    elif data == "cancel_rm_edit":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>RM CONTROL PANEL</b>"), reply_markup=rm_control_keyboard())
        
    elif data == "dummy_alert":
        answer_callback(call["id"], "This feature will be added later!", show_alert=True)
        
    elif data == "refresh_traffic":
        refresh_traffic_card(chat_id, msg_id)
        answer_callback(call["id"], "✅ Traffic Refreshed!", show_alert=False)

    elif data.startswith("exp_rng_"):
        srv_query = data.replace("exp_rng_", "")
        
        country_stats = {}
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query):
                    iso = t.get("iso", "XX")
                    flag = t.get("flag", "🌍")
                    if iso not in country_stats:
                        country_stats[iso] = {"count": 0, "flag": flag}
                    country_stats[iso]["count"] += 1
        
        if not country_stats:
            answer_callback(call["id"], "❌ No recent traffic found for this service!", show_alert=True)
            return
            
        kb = []
        for iso, c_data in sorted(country_stats.items(), key=lambda x: x[1]["count"], reverse=True):
            count = c_data["count"]
            c_name = iso
            emoji_id = "5780471598922337683"
            for code, fdata in bot_settings.get("premium_flags", {}).items():
                if fdata.get("iso") == iso:
                    c_name = fdata.get("name", iso)
                    if "id" in fdata: emoji_id = fdata["id"]
                    break
            
            btn_text = f"{c_name} ({iso}) - {count} OTP"
            kb.append([{"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"exp_c_{srv_query}_{iso}", "style": "primary"}])
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "refresh_traffic", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        edit_or_replace(chat_id, msg_id, render_body_text(f"📊 <b>Explore Service: {prem_app_html} {app_full_name}</b>\n\nSelect a country to view available ranges:"), {"inline_keyboard": kb})
        answer_callback(call["id"])

    elif data.startswith("exp_c_"):
        parts = data.split("_")
        srv_query = parts[2]
        iso_query = parts[3]
        
        nums = []
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query) and t.get("iso") == iso_query:
                    # 🌟 X রিমুভ করে ক্লিন রেঞ্জ নেওয়া হলো
                    num = t.get("real_range", t.get("number", "").replace("X", "").replace("x", "")).replace("+", "").strip()
                    if num: nums.append(num)
        
        if not nums:
            answer_callback(call["id"], "❌ No recent numbers found for this country!", show_alert=True)
            return
            
        # শুধুমাত্র StexSMS Services থেকে রেঞ্জ নিবো (Search Countries নিবো না, কারণ ওগুলোতে শুধু দেশের কোড থাকে)
        known_ranges = set()
        for s_name, c_dict in bot_settings.get("stex_services", {}).items():
            for c_name, r_list in c_dict.items():
                for r in r_list:
                    # 🌟 এখানেও সেভ করা রেঞ্জ থেকে X সরিয়ে নিচ্ছি
                    known_ranges.add(r.replace("X", "").replace("x", ""))
                    
        sorted_known = sorted(list(known_ranges), key=len, reverse=True)
        
        r_counts = Counter()
        for num in nums:
            matched = False
            for r in sorted_known:
                if num.startswith(r):
                    r_counts[r] += 1
                    matched = True
                    break
            if not matched:
                if len(num) >= 7:
                    r_counts[num[:7]] += 1
                else:
                    r_counts[num] += 1
                    
        r_list = r_counts.most_common(12)
        
        kb = []
        temp_row = []
        for r, count in r_list:
            # 🌟 বাটনে এবং কলব্যাকে যাতে কোনো X না থাকে তা নিশ্চিত করা হলো
            clean_r = str(r).replace("X", "").replace("x", "")
            temp_row.append({"text": f"{clean_r} ({count})", "icon_custom_emoji_id": "5352862640592949843", "callback_data": f"c_n_s_{clean_r}_{srv_query}", "style": "primary"})
            if len(temp_row) == 2:
                kb.append(temp_row)
                temp_row = []
        if temp_row:
            kb.append(temp_row)
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"exp_rng_{srv_query}", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        prem_flag_html = get_flag_info_html(iso_query)
        
        edit_or_replace(chat_id, msg_id, render_body_text(f"📊 <b>Ranges for {prem_app_html} {app_full_name} - {prem_flag_html} {iso_query}</b>\n\nClick on any range to copy it."), {"inline_keyboard": kb})
        answer_callback(call["id"])

    # --- User Management Flows Integration ---
    elif data == "user_management":
        if not is_admin(chat_id):
            return
        edit_message(chat_id, msg_id, get_user_management_text(), reply_markup=user_management_keyboard())

    elif data == "um_manage_balance":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_um_bal_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Manage Balance:"), reply_markup=get_cancel_kb())
        
    elif data == "um_reset_all_bal":
        if not is_admin(chat_id):
            return
        _kb = {"inline_keyboard": [
            [{"text": "YES, RESET ALL", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "um_reset_all_bal_yes", "style": "danger"}],
            [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}],
        ]}
        edit_message(chat_id, msg_id, render_body_text(
            "⚠️ <b>RESET ALL BALANCE</b>\n\nসব user-এর balance <b>0.00 BDT</b> হয়ে যাবে। এটা ফেরানো যাবে না।\n"
            "(Pending withdrawal-এর টাকা আগেই কাটা হয়েছে, সেগুলো reject করলে আগের মতোই refund হবে।)\n\nনিশ্চিত?"), reply_markup=_kb)

    elif data == "um_reset_all_bal_yes":
        if not is_admin(chat_id):
            return
        edit_message(chat_id, msg_id, render_body_text("⏳ Resetting all balances..."))
        threading.Thread(target=reset_all_balances, args=(chat_id, msg_id), daemon=True).start()

    elif data == "um_otp_report":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_um_report_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to see its service-wise OTP report:"), reply_markup=get_cancel_kb())

    elif data == "um_ban_unban":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_um_ban_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Ban or Unban:"), reply_markup=get_cancel_kb())

    elif data == "um_user_profile":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_um_prof_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to View Profile:"), reply_markup=get_cancel_kb())

    elif data == "um_otp_rate":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_um_otp_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to set a personal OTP rate:"), reply_markup=get_cancel_kb())

    # --- Menu Design Integration ---
    elif data == "menu_design_list":
        edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Menu Design Editor</b>\n\nSelect a menu block to edit its Body Text and Inline Buttons. You can use Premium Emojis too!"), reply_markup=menu_design_list_keyboard())

    elif data == "md_reset_defaults":
        bot_settings["custom_messages"] = DEFAULT_CUSTOM_MESSAGES.copy()
        save_db()
        answer_callback(call["id"], "✅ Resetted to Premium Defaults!", show_alert=True)

    elif data.startswith("md_edit_"):
        answer_callback(call["id"])
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_edit_", "")
        cm_text = render_body_text(bot_settings["custom_messages"].get(key, {}).get("text", "..."))
        try:
            edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Editing: {key.upper()}</b>\n\nPreview of current Text:\n{cm_text}"), reply_markup=menu_edit_options_keyboard(key))
        except: pass

    elif data.startswith("md_text_"):
        key = data.replace("md_text_", "")
        user_states[chat_id] = "wait_for_menu_text"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"📝 <b>Edit Body: {key.upper()}</b>\n\nSend the new text. You can use Premium Emojis directly here.\n(Use standard HTML like <b>bold</b>, <i>italic</i> for formatting)"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{key}", "style": "danger"}]]})

    elif data.startswith("md_btns_"):
        answer_callback(call["id"]) 
        if chat_id in user_states: del user_states[chat_id] 
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_btns_", "")
        try:
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))
        except: pass

    elif data.startswith("md_addbtn_"):
        key = data.replace("md_addbtn_", "")
        user_states[chat_id] = "wait_for_menu_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"➕ <b>Add Button: {key.upper()}</b>\n\nSend custom button in this format:\n<code>Button Text - https://link.com</code>\n\n<i>(Only normal Emojis supported here!)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_btns_{key}", "style": "danger"}]]})

    elif data.startswith("md_delbtn_"):
        parts = data.split("_")
        key = parts[2]
        b_idx = int(parts[3])
        if b_idx < len(bot_settings["custom_messages"][key]["buttons"]):
            del bot_settings["custom_messages"][key]["buttons"][b_idx]
            save_db()
            answer_callback(call["id"], "✅ Button Deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))

    elif data.startswith("sel_wm_"):
        method = data.replace("sel_wm_", "")
        _pw_id, _pw = user_pending_withdrawal(chat_id)
        if _pw_id:
            answer_callback(call["id"], "⏳ আপনার একটি Withdrawal Request এখনো Pending আছে। Admin Approve/Reject করার পর নতুন Request দিতে পারবেন।", show_alert=True)
            return
        bal = max(0.0, float(get_user(chat_id).get('balance', 0.0) or 0.0))
        min_w = bot_settings['min_withdraw']
        
        if bal < min_w:
            answer_callback(call["id"], f"❌ আপনার ব্যালেন্স অপর্যাপ্ত! মিনিমাম {min_w} BDT প্রয়োজন।", show_alert=True)
            return
            
        temp_data[chat_id] = {"method": method, "balance": bal, "msg_id": msg_id}
        user_states[chat_id] = "wait_for_withdraw_amount"
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Method: {method}\n💰 Available Balance: {bal} BDT\n\n📝 Enter the amount you want to withdraw (Min: {min_w} BDT):"), reply_markup=get_cancel_kb())
        answer_callback(call["id"])

    elif data == "test_message_flow":
        user_states[chat_id] = "wait_for_test_service"
        temp_data[chat_id] = {}
        edit_message(chat_id, msg_id, render_body_text("🧪 <b>Test Mode</b>\n\n📝 Send the Service Name (e.g., IG):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "manage_emojis":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['star']} <b>Premium Emoji Management</b>\n\nUpload your TXT files or manually add them below:"), reply_markup=emoji_settings_keyboard())

    elif data == "up_flags_txt":
        user_states[chat_id] = "wait_for_flag_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Flag Emojis</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "up_apps_txt":
        user_states[chat_id] = "wait_for_app_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Service Apps</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "add_single_emoji":
        user_states[chat_id] = "wait_for_emoji_extract"
        edit_message(chat_id, msg_id, render_body_text("📝 যেকোনো একটি Premium Emoji সেন্ড করুন (যেমন: 🇧🇩 বা 🚫):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "dl_flags_txt":
        content = generate_emoji_txt("flags")
        if content:
            send_document(chat_id, "Flag_Emojis.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No Flag Emojis found!", show_alert=True)

    elif data == "dl_apps_txt":
        content = generate_emoji_txt("apps")
        if content:
            send_document(chat_id, "Service_Apps.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No App Emojis found!", show_alert=True)

    elif data == "del_all_flags":
        bot_settings["premium_flags"] = {}
        save_db()
        answer_callback(call["id"], "✅ All Premium Flags Deleted Successfully!", show_alert=True)

    elif data == "broadcast_msg":
        user_states[chat_id] = "wait_for_broadcast"
        edit_message(chat_id, msg_id, render_body_text("📢 <b>Broadcast Mode</b>\n\nSend the message you want to broadcast (Text, Photo, Video, File etc)."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "upload_num":
        user_states[chat_id] = "wait_for_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the numbers in a <b>.txt</b> file."), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "delete_files":
        kb = []
        for b_id, b_data in number_batches.items():
            kb.append([{"text": f"{b_data['filename']} ({len(b_data['numbers'])})", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_b_{b_id}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}])
        txt = "🗑 Select a file to delete:" if len(kb) > 1 else f"{PEM['no']} No files found."
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_b_"):
        b_id = data.split("del_b_")[1]
        if b_id in number_batches:
            del number_batches[b_id]
            save_db()
            answer_callback(call["id"], "✅ File deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "delete_files", "id": call["id"]})

    elif data == "show_used":
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_used", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>Total Used Numbers:</b> {len(used_numbers_list)}"), reply_markup=kb)

    elif data == "show_unused":
        unused_count = sum(len(b["numbers"]) for b in number_batches.values())
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_unused", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['rocket']} <b>Total Unused Numbers:</b> {unused_count}"), reply_markup=kb)

    elif data == "stock_numbers":
        # Service অনুযায়ী → কোন country-তে কতটা number stock আছে
        _stock = {}   # service_key -> {"name": str, "countries": {ckey: {"name","count","first"}}}
        for _b in number_batches.values():
            _nums = _b.get("numbers", [])
            if not _nums:
                continue
            _sname = str(_b.get("service") or "Unknown").strip() or "Unknown"
            _cname = str(_b.get("country_label") or _b.get("country") or "Unknown").strip() or "Unknown"
            _sd = _stock.setdefault(_sname.upper(), {"name": _sname, "countries": {}})
            _cd = _sd["countries"].setdefault(_cname.upper(), {"name": _cname, "count": 0, "first": str(_nums[0].get("num", ""))})
            _cd["count"] += len(_nums)
        _grand = sum(c["count"] for sv in _stock.values() for c in sv["countries"].values())
        _blocks, _used_len, _hidden = [], 0, 0
        for _sv in sorted(_stock.values(), key=lambda x: sum(c["count"] for c in x["countries"].values()), reverse=True):
            _stot = sum(c["count"] for c in _sv["countries"].values())
            try: _, _sicon = get_service_info_html(_sv["name"])
            except Exception: _sicon = ""
            _rows = [f"{_sicon} <b>{_sv['name']}</b> — <b>{_stot}</b>"]
            for _c in sorted(_sv["countries"].values(), key=lambda x: x["count"], reverse=True):
                try: _flag = get_flag_info_html(_c["first"])
                except Exception: _flag = "🌍"
                _rows.append(f"   {_flag} {_c['name']} ➜ <b>{_c['count']}</b>")
            _blk = "\n".join(_rows)
            if _used_len + len(_blk) > 3000:      # Telegram 4096 limit এর ভেতরে থাকার জন্য
                _hidden += 1
                continue
            _blocks.append(_blk)
            _used_len += len(_blk) + 2
        if _blocks:
            _line = "➖➖➖➖➖➖➖➖"
            _txt = f"📦 <b>Stock Number</b>\n{_line}\n" + f"\n{_line}\n".join(_blocks)
            if _hidden:
                _txt += f"\n… আরও {_hidden} টি service (জায়গা কম)"
            _txt += f"\n{_line}\n🔢 <b>Total Numbers:</b> {_grand}"
        else:
            _txt = f"{PEM['no']} Stock-এ কোনো number নেই।"
        edit_message(chat_id, msg_id, render_body_text(_txt), reply_markup={"inline_keyboard": [
            [{"text": "Refresh", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "stock_numbers", "style": "success"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "dl_used":
        if not used_numbers_list:
            answer_callback(call["id"], "❌ No used numbers found!", show_alert=True)
            return
        content = "\n".join(used_numbers_list).encode('utf-8')
        send_document(chat_id, "used_numbers.txt", content)
        answer_callback(call["id"])

    elif data == "dl_unused":
        unused_list = [n["num"] for b in number_batches.values() for n in b["numbers"]]
        if not unused_list:
            answer_callback(call["id"], "❌ No unused numbers found!", show_alert=True)
            return
        content = "\n".join(unused_list).encode('utf-8')
        send_document(chat_id, "unused_numbers.txt", content)
        answer_callback(call["id"])

    elif data == "otpanim_toggle":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        bot_settings["otp_anim_on"] = not otp_anim_enabled()
        save_db()
        edit_message(chat_id, msg_id, get_admin_text(), reply_markup=admin_panel_keyboard())
        answer_callback(call["id"], "✅ OTP Animation ON" if bot_settings["otp_anim_on"] else "⏹ OTP Animation OFF")

    elif data == "uotp_ask":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        warn = ("⚠️ <b>ALL USER OTP RESET</b>\n━━━━━━━━━━━━━━━\n"
                "Sokol user-er <b>Total OTP</b>, <b>Service-wise OTP count/earning (OTP Report)</b>, "
                "<b>Leaderboard OTP count</b> ar <b>Recent OTP list</b> 0 hoye jabe.\n"
                "(User-er balance, referral, profile ar withdrawal ager moto thakbe)\n"
                "Ei kaj ferano jabe na.\n━━━━━━━━━━━━━━━\nApni ki nishchit?")
        kb = [
            [{"text": "Yes, Reset", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "uotp_yes", "style": "danger"},
             {"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "back_to_admin", "style": "primary"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(warn), reply_markup={"inline_keyboard": kb})

    elif data == "uotp_yes":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        global _user_otp_reset_busy
        if _user_otp_reset_busy:
            answer_callback(call["id"], "⌛ Reset already cholche, ektu opekkha korun.", show_alert=True)
            return
        _user_otp_reset_busy = True
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Sokol user-er OTP reset hocche...</i>"))
        def _run_user_otp_reset(_cid=chat_id, _mid=msg_id):
            global _user_otp_reset_busy
            try:
                n, errs = reset_all_user_otps()
                done = (f"✅ <b>All User OTP reset hoyeche.</b>\n━━━━━━━━━━━━━━━\n"
                        f"Mot <b>{n}</b> jon user-er OTP data 0 kora hoyeche.")
                if errs:
                    done += f"\n⚠️ {errs} ta record reset hoy nai (console log dekhun)."
            except Exception as e:
                done = f"❌ <b>Reset fail:</b> {e}"
            finally:
                _user_otp_reset_busy = False
            kb = [[{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]
            try:
                edit_message(_cid, _mid, render_body_text(done), reply_markup={"inline_keyboard": kb})
            except Exception:
                pass
        threading.Thread(target=_run_user_otp_reset, daemon=True).start()

    elif data == "lbrst_ask":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        warn = ("⚠️ <b>RESET LEADERBOARD</b>\n━━━━━━━━━━━━━━━\n"
                "Leaderboard এর <b>OTP count</b> আর <b>Referral count</b> 0 হয়ে যাবে।\n"
                "(User এর balance, profile আর Withdrawal History ঠিক থাকবে)\n"
                "এই কাজ ফেরানো যাবে না।\n━━━━━━━━━━━━━━━\nআপনি কি নিশ্চিত?")
        kb = [
            [{"text": "Yes, Reset", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "lbrst_yes", "style": "danger"},
             {"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "lb_main", "style": "primary"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(warn), reply_markup={"inline_keyboard": kb})

    elif data == "lbrst_yes":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Resetting leaderboard...</i>"))
        n, errs, left = reset_leaderboard()
        done = f"✅ <b>Leaderboard reset হয়েছে।</b>\n━━━━━━━━━━━━━━━\nমোট <b>{n}</b> জন user এর leaderboard count 0 করা হয়েছে।"
        kb = [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
        edit_message(chat_id, msg_id, render_body_text(done), reply_markup={"inline_keyboard": kb})

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": "Reset Leaderboard", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "lbrst_ask", "style": "danger"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data == "pending_withdrawals":
        if not is_admin(chat_id):
            return
        sync_pending_from_fs()
        edit_message(
            chat_id,
            msg_id,
            render_body_text(pending_withdrawal_text()),
            reply_markup=pending_withdrawals_keyboard(),
        )

    elif data.startswith("view_w_"):
        if not is_admin(chat_id):
            return
        req_id = data.replace("view_w_", "", 1)
        req_data = pending_withdrawals.get(req_id)
        if not req_data:
            answer_callback(call["id"], "❌ Request already processed or not found.", show_alert=True)
            handle_callback({"message": call["message"], "data": "pending_withdrawals", "id": call["id"]})
            return
        detail_text = (
            "💸 <b>PENDING WITHDRAWAL</b>\n\n"
            f"🧾 Request: <code>{req_id}</code>\n"
            f"👤 User: <a href='tg://user?id={req_data.get('user_id')}'>{html.escape(str(req_data.get('full_name', 'User')))}</a>\n"
            f"🆔 User ID: <code>{req_data.get('user_id')}</code>\n"
            f"💳 Amount: <b>{req_data.get('amount', 0)} BDT</b>\n"
            f"🏦 Method: <b>{html.escape(str(req_data.get('method', '')))}</b>\n"
            f"📱 Account: <code>{html.escape(str(req_data.get('number', '')))}</code>\n"
            f"🕒 Created: {html.escape(str(req_data.get('created_at', '')))}"
        )
        detail_kb = {
            "inline_keyboard": [
                [
                    {"text": "APPROVE", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"wapp_{req_id}", "style": "success"},
                    {"text": "REJECT", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"wrej_{req_id}", "style": "danger"},
                ],
                [{"text": "Back to Pending", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "pending_withdrawals", "style": "primary"}],
            ]
        }
        edit_message(chat_id, msg_id, render_body_text(detail_text), reply_markup=detail_kb)

    elif data == "service_otp_rates":
        if not is_admin(chat_id):
            return
        rate_text = (
            "⚙️ <b>SERVICE OTP RATES</b>\n\n"
            f"Global default: <b>{float(bot_settings.get('otp_reward', 0.0)):g} BDT/OTP</b>\n"
            "Select a service to set its individual rate."
        )
        edit_message(chat_id, msg_id, render_body_text(rate_text), reply_markup=service_otp_rates_keyboard())

    elif data == "console_fw_menu":
        if not is_admin(chat_id):
            return
        edit_message(chat_id, msg_id, console_fw_text(), reply_markup=console_fw_keyboard())

    elif data == "cfw_master":
        if not is_admin(chat_id):
            return
        bot_settings["console_fw_on"] = not bot_settings.get("console_fw_on", True)
        save_db()
        edit_message(chat_id, msg_id, console_fw_text(), reply_markup=console_fw_keyboard())

    elif data.startswith("cfws_"):
        if not is_admin(chat_id):
            return
        _k = data.replace("cfws_", "", 1)
        if _k not in CONSOLE_SOURCE_NAMES:
            return
        _d = bot_settings.get("console_fw_sources")
        if not isinstance(_d, dict):
            _d = {"s": True, "v": True, "z": True}
            bot_settings["console_fw_sources"] = _d
        _d[_k] = not _d.get(_k, True)
        save_db()
        answer_callback(call["id"], f"{CONSOLE_SOURCE_NAMES[_k]} console forward: {'ON' if _d[_k] else 'OFF'}", show_alert=False)
        edit_message(chat_id, msg_id, console_fw_text(), reply_markup=console_fw_keyboard())

    elif data.startswith("cfw_toggle_"):
        if not is_admin(chat_id):
            return
        try:
            name = sorted(get_console_fw_services())[int(data.replace("cfw_toggle_", "", 1))]
        except (ValueError, IndexError):
            answer_callback(call["id"], "❌ Service not found. Refresh and try again.", show_alert=True)
            return
        svcs = get_console_fw_services()
        svcs[name] = not svcs.get(name, False)
        save_db()
        edit_message(chat_id, msg_id, console_fw_text(), reply_markup=console_fw_keyboard())

    elif data == "cfw_add":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_cfw_service"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the service name to forward (example: TIKTOK):"), reply_markup=get_cancel_kb())

    elif data == "cfw_remove_menu":
        if not is_admin(chat_id):
            return
        kb = [[{"text": f"Remove {n}", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"cfw_del_{i}", "style": "danger"}]
              for i, n in enumerate(sorted(get_console_fw_services()))]
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "console_fw_menu", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 Select a service to remove from the list:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("cfw_del_"):
        if not is_admin(chat_id):
            return
        try:
            name = sorted(get_console_fw_services())[int(data.replace("cfw_del_", "", 1))]
            get_console_fw_services().pop(name, None)
            save_db()
        except (ValueError, IndexError):
            pass
        edit_message(chat_id, msg_id, console_fw_text(), reply_markup=console_fw_keyboard())

    elif data == "country_otp_rates":
        if not is_admin(chat_id):
            return
        user_states.pop(chat_id, None)
        edit_message(chat_id, msg_id, render_body_text(
            "🌍 <b>COUNTRY OTP RATES</b>\n\n"
            "আগে <b>Service</b> বাছাই করুন, তারপর সেই service-এর country-র rate সেট করুন।\n"
            "এক service-এর rate বদলালে অন্য service-এ কোনো পরিবর্তন হবে না।"),
            reply_markup=country_otp_rates_menu_keyboard())

    elif data.startswith("scr_s_") or data.startswith("scr_c_") or data.startswith("scr_add_"):
        if not is_admin(chat_id):
            return
        try:
            if data.startswith("scr_s_"):
                service = get_rate_services()[int(data.replace("scr_s_", "", 1))]
            elif data.startswith("scr_c_"):
                _si, _ci = data.replace("scr_c_", "", 1).split("_")
                service = get_rate_services()[int(_si)]
            else:
                service = get_rate_services()[int(data.replace("scr_add_", "", 1))]
        except (ValueError, IndexError):
            answer_callback(call["id"], "❌ Service not found. Refresh and try again.", show_alert=True)
            return
        if data.startswith("scr_s_"):
            user_states.pop(chat_id, None)
            edit_message(chat_id, msg_id, render_body_text(
                f"🌍 <b>{html.escape(service)}</b> — Country OTP Rates\n\n"
                f"Global default: <b>{float(bot_settings.get('otp_reward', 0.0)):g} BDT/OTP</b>\n"
                "Country select করে শুধু <b>এই service-এর</b> rate সেট করুন।"),
                reply_markup=service_country_rates_keyboard(service))
        elif data.startswith("scr_c_"):
            try:
                country = get_service_rate_countries(service)[int(_ci)]
            except (ValueError, IndexError):
                answer_callback(call["id"], "❌ Country not found. Refresh and try again.", show_alert=True)
                return
            user_states[chat_id] = "wait_for_sc_rate_value"
            temp_data[chat_id] = {"msg_id": msg_id, "service": service, "country": country}
            cur = get_service_country_rate(service, country)
            cur_text = "default (no separate rate)" if cur is None else f"{fmt_bdt(cur)} BDT/OTP"
            edit_message(chat_id, msg_id, render_body_text(
                f"⚙️ Service: <b>{html.escape(service)}</b>\n🌍 Country: <b>{html.escape(country)}</b>\nCurrent rate: <b>{cur_text}</b>\n\n"
                "📝 Send the new rate per OTP (example: <code>0.50</code>), or <code>default</code> to remove it."),
                reply_markup=get_cancel_kb())
        else:
            user_states[chat_id] = "wait_for_sc_rate_name"
            temp_data[chat_id] = {"msg_id": msg_id, "service": service}
            edit_message(chat_id, msg_id, render_body_text(
                f"⚙️ Service: <b>{html.escape(service)}</b>\n\n📝 Send the country name (example: YEMEN):"),
                reply_markup=get_cancel_kb())

    elif data == "country_otp_rates_all":
        if not is_admin(chat_id):
            return
        rate_text = (
            "🌍 <b>COUNTRY OTP RATES</b>\n\n"
            f"Global default: <b>{float(bot_settings.get('otp_reward', 0.0)):g} BDT/OTP</b>\n"
            "Select a country to set its price. Users earn this per OTP for that country\n"
            "and the same price is shown in the country list."
        )
        edit_message(chat_id, msg_id, render_body_text(rate_text), reply_markup=country_otp_rates_keyboard())

    elif data.startswith("set_cty_rate_"):
        if not is_admin(chat_id):
            return
        try:
            cidx = int(data.replace("set_cty_rate_", "", 1))
            country = get_rate_countries()[cidx]
        except (ValueError, IndexError):
            answer_callback(call["id"], "❌ Country not found. Refresh and try again.", show_alert=True)
            return
        user_states[chat_id] = "wait_for_cty_rate_value"
        temp_data[chat_id] = {"msg_id": msg_id, "country": country}
        cur = get_country_rate_by_name(country)
        cur_text = "global default" if cur is None else f"{fmt_bdt(cur)} BDT/OTP"
        edit_message(chat_id, msg_id, render_body_text(
            f"🌍 Country: <b>{html.escape(country)}</b>\nCurrent rate: <b>{cur_text}</b>\n\n"
            "📝 Send the new rate per OTP (example: <code>0.50</code>), or <code>default</code> to remove it."),
            reply_markup=get_cancel_kb())

    elif data == "add_cty_rate":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_cty_rate_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the country name (example: YEMEN):"), reply_markup=get_cancel_kb())

    elif data.startswith("set_srv_rate_"):
        if not is_admin(chat_id):
            return
        try:
            service_idx = int(data.replace("set_srv_rate_", "", 1))
            service = get_rate_services()[service_idx]
        except (ValueError, IndexError):
            answer_callback(call["id"], "❌ Service not found. Refresh and try again.", show_alert=True)
            return
        user_states[chat_id] = "wait_for_service_rate_value"
        temp_data[chat_id] = {"msg_id": msg_id, "service": service}
        current_rate = bot_settings.get("service_otp_rates", {}).get(service)
        current_text = "global default" if current_rate is None else f"{float(current_rate):g} BDT/OTP"
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                f"⚙️ Service: <b>{html.escape(service)}</b>\n"
                f"Current rate: <b>{current_text}</b>\n\n"
                "📝 Send the new rate per OTP, or send <code>default</code> to remove this override."
            ),
            reply_markup=get_cancel_kb(),
        )

    elif data == "add_srv_rate":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_service_rate_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the service name (example: WHATSAPP):"), reply_markup=get_cancel_kb())

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            if sub in ("top_refs", "top_otps"):
                if sub == "top_refs":
                    title, bucket, limit, icon = "TOP 5 REFERRERS", "refs", 5, PEM.get('user', '👥')
                else:
                    title, bucket, limit, icon = "TOP 5 OTP RECEIVERS", "otps", 5, PEM.get('msg', '📩')
                ranked = lb_top(bucket, limit)
                res_txt = ""
                for count, (val, uid) in enumerate(ranked, 1):
                    p = "└" if count == len(ranked) else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{html.escape(leaderboard_data['names'].get(uid) or uid)}</a> ➔ <b>{val}</b>\n"
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "w_history":
                title, limit, icon = "LAST 10 WITHDRAWALS", 10, PEM.get('money', '💸')
                res_txt = ""
                recent = list(reversed(leaderboard_data["w_history"][-limit:]))
                for count, d in enumerate(recent, 1):
                    s_ = str(d.get('status', 'pending')).lower()
                    stat_icon = PEM.get('ok','✅') if s_ in ["approved","success"] else PEM.get('no','❌') if s_ == "rejected" else "⏳"
                    uid = d.get('user_id', 'User')
                    p = "└" if count == len(recent) else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{d.get('amount', 0)} BDT</b> {stat_icon}\n"
                if not res_txt: res_txt = "└ <i>No history found.</i>\n"

            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": "Reset Leaderboard", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "lbrst_ask", "style": "danger"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            if sub in ("top_refs", "top_otps"):
                if sub == "top_refs":
                    title, bucket, limit, icon = "TOP 5 REFERRERS", "refs", 5, PEM.get('user', '👥')
                else:
                    title, bucket, limit, icon = "TOP 5 OTP RECEIVERS", "otps", 5, PEM.get('msg', '📩')
                ranked = lb_top(bucket, limit)
                res_txt = ""
                for count, (val, uid) in enumerate(ranked, 1):
                    p = "└" if count == len(ranked) else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{html.escape(leaderboard_data['names'].get(uid) or uid)}</a> ➔ <b>{val}</b>\n"
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "w_history":
                title, limit, icon = "LAST 10 WITHDRAWALS", 10, PEM.get('money', '💸')
                res_txt = ""
                recent = list(reversed(leaderboard_data["w_history"][-limit:]))
                for count, d in enumerate(recent, 1):
                    s_ = str(d.get('status', 'pending')).lower()
                    stat_icon = PEM.get('ok','✅') if s_ in ["approved","success"] else PEM.get('no','❌') if s_ == "rejected" else "⏳"
                    uid = d.get('user_id', 'User')
                    p = "└" if count == len(recent) else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{d.get('amount', 0)} BDT</b> {stat_icon}\n"
                if not res_txt: res_txt = "└ <i>No history found.</i>\n"

            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data == "active_panels":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        txt, markup = build_active_panels_ui()
        try:
            edit_message(chat_id, msg_id, txt, reply_markup=markup)
        except Exception:
            pass

    elif data.startswith("apr_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        if data == "apr_ask":
            edit_message(chat_id, msg_id, render_body_text(
                "⚠️ <b>Reset Active Panels</b>\n\nসব Active Panel / Stex / Voltx এর OTP count (Total ও Today) 0 হয়ে যাবে। নিশ্চিত?"),
                reply_markup={"inline_keyboard": [[
                    {"text": "Yes, Reset", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "apr_yes", "style": "success"},
                    {"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "active_panels", "style": "danger"}]]})
        elif data == "apr_yes":
            reset_active_panel_counts("all")
            txt, markup = build_active_panels_ui()
            edit_message(chat_id, msg_id, txt, reply_markup=markup)
            answer_callback(call["id"], "✅ সব Panel count reset হয়েছে।")
        elif data == "apr_menu":
            items = _active_panel_reset_items()
            kb = [[{"text": name, "icon_custom_emoji_id": "5336972142066047577", "callback_data": f"apr_one_{n}", "style": "primary"}]
                  for n, (_k, _r, name) in enumerate(items)]
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "active_panels", "style": "danger"}])
            edit_message(chat_id, msg_id, render_body_text(
                "♻️ <b>Reset One</b>\n\nযে Panel-এর count 0 করতে চান সেটি বেছে নিন।" if items else "<i>No active panel found.</i>"),
                reply_markup={"inline_keyboard": kb})
        elif data.startswith("apr_one_"):
            items = _active_panel_reset_items()
            try:
                kind, ref, name = items[int(data.replace("apr_one_", "", 1))]
            except Exception:
                answer_callback(call["id"], "❌ Panel not found.", show_alert=True)
                return
            reset_active_panel_counts(kind, ref)
            txt, markup = build_active_panels_ui()
            edit_message(chat_id, msg_id, txt, reply_markup=markup)
            answer_callback(call["id"], f"✅ {name} reset হয়েছে।")

    elif data == "payout_menu":
        if not is_admin(chat_id):
            return
        if chat_id in user_states: del user_states[chat_id]
        temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, render_body_text(payout_menu_text()), reply_markup=payout_menu_keyboard())

    elif data == "payout_add":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_payout_service"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("➕ <b>ADD PAYOUT SERVICE</b>\n\nনিচের list থেকে service বেছে নিন, অথবা service-এর নাম লিখে পাঠান (যেমন: WHATSAPP):"), reply_markup=payout_add_keyboard())

    elif data.startswith("pay_pick_"):
        if not is_admin(chat_id):
            return
        key = _otp_service_count_key(data.replace("pay_pick_", "", 1))
        lst = payout_services_list()
        if key not in lst:
            lst.append(key)
            save_db()
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, render_body_text(payout_menu_text()), reply_markup=payout_menu_keyboard())

    elif data.startswith("pay_srv_"):
        if not is_admin(chat_id):
            return
        try:
            key = payout_services_list()[int(data.replace("pay_srv_", "", 1))]
        except Exception:
            edit_message(chat_id, msg_id, render_body_text(payout_menu_text()), reply_markup=payout_menu_keyboard())
            return
        idx = payout_services_list().index(key)
        kb = {"inline_keyboard": [
            [{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"pay_srv_{idx}", "style": "primary"},
             {"text": "Remove Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"pay_del_{idx}", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "payout_menu", "style": "primary"}]]}
        edit_message(chat_id, msg_id, render_body_text(build_payout_service_text(key)), reply_markup=kb)

    elif data.startswith("pay_del_"):
        if not is_admin(chat_id):
            return
        try:
            key = payout_services_list().pop(int(data.replace("pay_del_", "", 1)))
            save_db()
        except Exception:
            pass
        edit_message(chat_id, msg_id, render_body_text(payout_menu_text()), reply_markup=payout_menu_keyboard())

    elif data == "payout_user":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_payout_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("🆔 Send the <b>User ID</b> to check service-wise income, withdraw & payout:"), reply_markup=get_cancel_kb())

    elif data == "back_to_admin":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, get_admin_text(), reply_markup=admin_panel_keyboard())
        
    elif data == "otpw_menu" or data.startswith("otpw_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        if data in ("otpw_dec", "otpw_inc", "otpw_reset"):
            _w = get_otp_card_width()
            if data == "otpw_dec":
                _w -= 1
            elif data == "otpw_inc":
                _w += 1
            else:
                _w = OTP_CARD_VALUE_WIDTH
            _w = max(10, min(40, _w))
            if _w == OTP_CARD_VALUE_WIDTH:
                bot_settings.pop("otp_card_width", None)
            else:
                bot_settings["otp_card_width"] = _w
            save_db()
        if data == "otpw_preview":
            _rich, _plain = _otp_table_html(
                _otp_article_emoji("service", "📱"), "+880 17XXXX1234",
                _otp_article_emoji("country", "🌐"), "Bangladesh", "123456", "EN", "0.1 Tk", "SAMPLE FILE")
            _ok = _send_rich_otp(chat_id, _rich, build_inbox_kb("123456", 0), _plain)
            answer_callback(call["id"], "👁 Preview sent" if _ok else "⚠️ Preview failed")
        else:
            edit_message(chat_id, msg_id, render_body_text(
                "📐 <b>OTP Table Size</b>\n\n"
                f"এখন width: <b>{get_otp_card_width()}</b> (10–40, default {OTP_CARD_VALUE_WIDTH})\n\n"
                "Table-এর নিচের বাটনগুলো Telegram নিজেই message-এর পুরো প্রস্থে বসায়। তাই Table ছোট/বড় করে বাটনের সাথে মিলিয়ে নিন। "
                "প্রতিবার বদলে Preview দিয়ে দেখুন। এই setting Group, Console ও Inbox, সব card-এ লাগে।"),
                reply_markup={"inline_keyboard": [
                    [{"text": "Smaller", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "otpw_dec", "style": "danger"},
                     {"text": "Bigger", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "otpw_inc", "style": "success"}],
                    [{"text": "Preview", "icon_custom_emoji_id": "5463352748751753567", "callback_data": "otpw_preview", "style": "primary"},
                     {"text": "Default", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "otpw_reset", "style": "danger"}],
                    [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}],
                ]})
            if data != "otpw_menu":
                answer_callback(call["id"], f"Width: {get_otp_card_width()}")

    elif data == "otpe_menu" or data.startswith("otpe_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        _head = ("✨ <b>OTP Template Emoji</b>\n\n"
                 "OTP Group, Console আর User Inbox-এর OTP card-এ যে custom emoji গুলো দেখায় সেগুলো এখান থেকে বদলান।\n"
                 "যে emoji বদলাতে চান তার বাটনে ক্লিক করুন, Preview দিয়ে দেখে নিন।")
        if data == "otpe_menu":
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            edit_message(chat_id, msg_id, render_body_text(_head), reply_markup=otp_tpl_emoji_menu_keyboard())
        elif data == "otpe_preview":
            _rich, _plain = _otp_table_html(
                _otp_article_emoji("service", "📱"), "+880 17XXXX1234",
                _otp_article_emoji("country", "🌐"), "Bangladesh", "123456", "EN", "0.1 Tk", "SAMPLE FILE")
            _ok = _send_rich_otp(chat_id, _rich, build_inbox_kb("123456", 0), _plain)
            _anim = get_inbox_anim_id()
            if _anim:
                _flash_anim_async(chat_id, _anim)
            answer_callback(call["id"], "👁 Preview sent" if _ok else "⚠️ Preview failed")
        elif data == "otpe_reset":
            bot_settings.pop("otp_tpl_emoji", None)
            save_db()
            edit_message(chat_id, msg_id, render_body_text("✅ সব emoji default এ ফিরেছে।\n\n" + _head), reply_markup=otp_tpl_emoji_menu_keyboard())
        else:
            _rest = data[len("otpe_"):]
            _action, _, _key = _rest.partition("_")   # otpe_<action>_<key> (key-তে _ থাকতে পারে)
            if _key not in OTP_TPL_EMOJI_INFO:
                answer_callback(call["id"], "❌ Emoji slot not found.", show_alert=True)
                return
            _label = OTP_TPL_EMOJI_INFO[_key][0]
            _conf = bot_settings.setdefault("otp_tpl_emoji", {})
            if _action == "sel":
                edit_message(chat_id, msg_id, render_body_text(f"✨ <b>{html.escape(_label)}</b> এর emoji সেটিং:"), reply_markup=otp_tpl_emoji_item_keyboard(_key))
            elif _action == "set":
                user_states[chat_id] = "wait_otp_tpl_emoji"
                temp_data[chat_id] = {"msg_id": msg_id, "otpe_key": _key}
                edit_message(chat_id, msg_id, render_body_text(f"✨ <b>{html.escape(_label)}</b> এর জন্য একটি Premium custom emoji পাঠান।"), reply_markup=get_cancel_kb())
            elif _action == "rm":
                _conf[_key] = "none"
                save_db()
                edit_message(chat_id, msg_id, render_body_text(f"✅ Custom emoji সরানো হয়েছে (সাধারণ emoji দেখাবে)।\n\n✨ <b>{html.escape(_label)}</b> এর emoji সেটিং:"), reply_markup=otp_tpl_emoji_item_keyboard(_key))
            elif _action == "rst":
                _conf.pop(_key, None)
                save_db()
                edit_message(chat_id, msg_id, render_body_text(f"✅ Default emoji ফিরেছে।\n\n✨ <b>{html.escape(_label)}</b> এর emoji সেটিং:"), reply_markup=otp_tpl_emoji_item_keyboard(_key))

    elif data == "cbtn_menu" or data.startswith("cbtn_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        if data == "cbtn_menu":
            user_states.pop(chat_id, None)
            edit_message(chat_id, msg_id, console_btn_text(), reply_markup=console_btn_keyboard())
        elif data.startswith("cbtn_col_"):
            _col = data.replace("cbtn_col_", "", 1)
            if _col in CONSOLE_COLOR_NAMES:
                bot_settings.setdefault("console_btn", {}).setdefault("new", {})["style"] = _col
                save_db()
            edit_message(chat_id, msg_id, console_btn_text(), reply_markup=console_btn_keyboard())
        elif data == "cbtn_noemo":
            bot_settings.setdefault("console_btn", {}).setdefault("new", {})["emoji"] = "none"
            save_db()
            edit_message(chat_id, msg_id, console_btn_text(), reply_markup=console_btn_keyboard())
        elif data == "cbtn_reset":
            (bot_settings.get("console_btn") or {}).pop("new", None)
            save_db()
            edit_message(chat_id, msg_id, console_btn_text(), reply_markup=console_btn_keyboard())
        elif data == "cbtn_name":
            user_states[chat_id] = "wait_console_btn_name"
            temp_data[chat_id] = {"msg_id": msg_id}
            edit_message(chat_id, msg_id, render_body_text("✏️ বাটনের নতুন নাম পাঠান (সর্বোচ্চ ৩২ অক্ষর):"), reply_markup=get_cancel_kb())
        elif data == "cbtn_emo":
            user_states[chat_id] = "wait_console_btn_emoji"
            temp_data[chat_id] = {"msg_id": msg_id}
            edit_message(chat_id, msg_id, render_body_text("✨ বাটনের জন্য একটি Premium custom emoji পাঠান।"), reply_markup=get_cancel_kb())
        elif data == "cbtn_preview":
            _otp = "123456"
            _new = apply_console_btn_style("new", {"text": "New Number", "url": f"https://t.me/{str(BOT_USERNAME or 'telegram').lstrip('@')}"})
            _rows = [[{"text": _otp, "copy_text": {"text": _otp}}]]
            _rows += build_console_button_rows({"buttons": [{"text": "Main Channel", "url": "https://t.me/telegram"}]}, _new)
            send_message(chat_id, render_body_text("👁 <b>Preview</b> (console OTP মেসেজে এভাবে দেখাবে)"), reply_markup={"inline_keyboard": _rows})

    elif data == "inbox_btn_menu" or data.startswith("ibtn_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        _head = ("🔘 <b>Inbox OTP Button</b>\n\n"
                 "User inbox এ OTP এলে যে বাটনগুলো যায় সেগুলোর রং, emoji ও layout এখান থেকে বদলান।\n"
                 "বাটনে ক্লিক করে সেটিং বদলান, Preview দিয়ে দেখে নিন।")
        if data == "inbox_btn_menu":
            user_states.pop(chat_id, None)
            edit_message(chat_id, msg_id, render_body_text(_head), reply_markup=inbox_btn_menu_keyboard())
        elif data == "ibtn_preview":
            send_message(chat_id, render_body_text("👁 <b>Preview</b> (user inbox এ এভাবে দেখাবে)"), reply_markup={"inline_keyboard": build_inbox_kb("123456", 5, 10, 15)})
        elif data == "ibtn_reset":
            bot_settings.pop("inbox_btn", None)
            save_db()
            edit_message(chat_id, msg_id, render_body_text("✅ Reset to default.\n\n" + _head), reply_markup=inbox_btn_menu_keyboard())
        else:
            parts = data.split("_")   # ibtn_<action>_<key>[_<value>]
            action = parts[1] if len(parts) > 1 else ""
            key = parts[2] if len(parts) > 2 else ""
            if key not in INBOX_BTN_DEFAULTS:
                answer_callback(call["id"], "❌ Button not found.", show_alert=True)
                return
            conf = bot_settings.setdefault("inbox_btn", {}).setdefault(key, {})
            if action == "sel":
                edit_message(chat_id, msg_id, render_body_text(f"🔘 <b>{INBOX_BTN_DEFAULTS[key]['label']}</b> এর সেটিং:"), reply_markup=inbox_btn_item_keyboard(key))
            elif action == "col" and len(parts) > 3 and parts[3] in INBOX_COLOR_NAMES:
                conf["style"] = parts[3]
                save_db()
                edit_message(chat_id, msg_id, render_body_text(f"✅ Color saved.\n\n🔘 <b>{INBOX_BTN_DEFAULTS[key]['label']}</b> এর সেটিং:"), reply_markup=inbox_btn_item_keyboard(key))
            elif action == "lay":
                conf["layout"] = "single" if get_inbox_btn(key).get("layout") == "side" else "side"
                save_db()
                edit_message(chat_id, msg_id, render_body_text("✅ Layout saved. Side দিলে উপরের/পরের Side বাটনের সাথে পাশাপাশি বসবে।\n\n" + f"🔘 <b>{INBOX_BTN_DEFAULTS[key]['label']}</b> এর সেটিং:"), reply_markup=inbox_btn_item_keyboard(key))
            elif action == "noemo":
                conf["emoji"] = "none"
                save_db()
                edit_message(chat_id, msg_id, render_body_text(f"✅ Emoji removed.\n\n🔘 <b>{INBOX_BTN_DEFAULTS[key]['label']}</b> এর সেটিং:"), reply_markup=inbox_btn_item_keyboard(key))
            elif action == "emo":
                user_states[chat_id] = "wait_inbox_btn_emoji"
                temp_data[chat_id] = {"msg_id": msg_id, "ibtn_key": key}
                edit_message(chat_id, msg_id, render_body_text(f"✨ <b>{INBOX_BTN_DEFAULTS[key]['label']}</b> এর জন্য একটি Premium custom emoji পাঠান।"), reply_markup=get_cancel_kb())

    elif data == "button_color":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "🎨 <b>Button Color Setup</b>\n\n"
                "যে button-এর color পরিবর্তন করবেন সেটিতে click করুন।"
            ),
            reply_markup=main_menu_button_select_keyboard("color"),
        )

    elif data.startswith("select_btn_color_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        button_key = data.replace("select_btn_color_", "", 1)
        button = get_main_menu_button(button_key)
        if not button:
            answer_callback(call["id"], "❌ Button not found.", show_alert=True)
            return
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                f"🎨 <b>{html.escape(button['text'])}</b> এর জন্য color select করুন:"
            ),
            reply_markup={
                "inline_keyboard": [
                    [
                        {"text": "Green", "callback_data": f"set_btn_color_{button_key}_green", "style": "success"},
                        {"text": "Red", "callback_data": f"set_btn_color_{button_key}_red", "style": "danger"},
                    ],
                    [
                        {"text": "Blue", "callback_data": f"set_btn_color_{button_key}_blue", "style": "primary"},
                        {"text": "Normal", "callback_data": f"set_btn_color_{button_key}_normal", "style": "primary"},
                    ],
                    [
                        {"text": "Back", "callback_data": "button_color", "style": "danger"}
                    ],
                ]
            },
        )

    elif data.startswith("set_btn_color_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        parts = data.split("_")
        if len(parts) < 5:
            answer_callback(call["id"], "❌ Invalid color selection.", show_alert=True)
            return
        button_key = "_".join(parts[3:-1])
        color_key = parts[-1]
        button = get_main_menu_button(button_key)
        style_map = {
            "green": "success",
            "red": "danger",
            "blue": "primary",
            "normal": "normal",
        }
        if not button or color_key not in style_map:
            answer_callback(call["id"], "❌ Invalid button or color.", show_alert=True)
            return
        save_button_config(button["text"], style=style_map[color_key])
        answer_callback(call["id"], "✅ Color saved.", show_alert=False)
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                f"✅ <b>{html.escape(button['text'])}</b> color "
                f"<b>{color_key.title()}</b> করা হয়েছে।"
            ),
            reply_markup=system_settings_keyboard(),
        )

    elif data == "button_rename" or data.startswith("brn_pg_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "\U0001f6ab Admin access required.", show_alert=True)
            return
        try:
            page = int(data.replace("brn_pg_", "", 1)) if data.startswith("brn_pg_") else 0
        except ValueError:
            page = 0
        edit_message(
            chat_id,
            msg_id,
            render_body_text("\u270f\ufe0f <b>Button Name Setup</b>\n\nTap the button whose name you want to change."),
            reply_markup=button_rename_keyboard(page),
        )

    elif data.startswith("brn_sel_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "\U0001f6ab Admin access required.", show_alert=True)
            return
        names = get_rename_registry()
        try:
            original = names[int(data.replace("brn_sel_", "", 1))]
        except (ValueError, IndexError):
            answer_callback(call["id"], "\u274c Button not found.", show_alert=True)
            return
        user_states[chat_id] = "wait_button_new_name"
        temp_data[chat_id] = {"msg_id": msg_id, "button_name": original}
        edit_message(
            chat_id,
            msg_id,
            render_body_text(f"\u270f\ufe0f Send the <b>new name</b> for <b>{html.escape(original)}</b>.\nSend <code>reset</code> to restore the original name."),
            reply_markup=get_cancel_kb(),
        )

    elif data == "brn_type":
        if not is_admin(chat_id):
            answer_callback(call["id"], "\U0001f6ab Admin access required.", show_alert=True)
            return
        user_states[chat_id] = "wait_button_rename_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(
            chat_id,
            msg_id,
            render_body_text("\u270f\ufe0f Send the <b>current name</b> of the button exactly as users see it (example: <code>GET NUMBER</code>)."),
            reply_markup=get_cancel_kb(),
        )

    elif data == "button_emoji":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "✨ <b>Button Emoji Setup</b>\n\n"
                "যে button-এ emoji বসাবেন সেটিতে click করুন।"
            ),
            reply_markup=main_menu_button_select_keyboard("emoji"),
        )

    elif data.startswith("select_btn_emoji_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        button_key = data.replace("select_btn_emoji_", "", 1)
        button = get_main_menu_button(button_key)
        if not button:
            answer_callback(call["id"], "❌ Button not found.", show_alert=True)
            return
        user_states[chat_id] = "wait_button_emoji"
        temp_data[chat_id] = {
            "msg_id": msg_id,
            "button_name": button["text"],
        }
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                f"✨ <b>{html.escape(button['text'])}</b> select করা হয়েছে।\n\n"
                "এখন একটি Premium custom emoji পাঠান।"
            ),
            reply_markup=get_cancel_kb(),
        )

    elif data == "menu_button_layout":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "↕↔ <b>Button Layout Setup</b>\n\n"
                "Single করলে button একা থাকবে।\n"
                "Side করলে পরের Side button-এর সাথে পাশাপাশি থাকবে।"
            ),
            reply_markup=menu_button_layout_keyboard(),
        )

    elif data.startswith("toggle_menu_layout_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        button_key = data.replace("toggle_menu_layout_", "", 1)
        button = get_main_menu_button(button_key)
        if not button:
            answer_callback(call["id"], "❌ Button not found.", show_alert=True)
            return

        if button in MAIN_MENU_BUTTONS:
            main_layout = get_main_menu_layout()
            new_layout = "single" if main_layout.get(button_key) != "single" else "side"
            main_layout[button_key] = new_layout
        else:
            current_config = BUTTON_CACHE.get(_button_cache_key(button["text"]), {})
            current_layout = current_config.get("layout") or button.get("default_layout", "single")
            new_layout = "single" if current_layout != "single" else "side"

        save_button_config(button["text"], layout=new_layout)
        save_db()
        answer_callback(
            call["id"],
            "✅ Single line" if new_layout == "single" else "✅ Side-by-side",
            show_alert=False,
        )
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "↕↔ <b>Button Layout Setup</b>\n\n"
                "Single করলে button একা থাকবে।\n"
                "Side করলে পরের Side button-এর সাথে পাশাপাশি থাকবে।"
            ),
            reply_markup=menu_button_layout_keyboard(),
        )

    elif data == "main_menu_buttons":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "🧩 <b>Main Menu Button Control</b>\n\n"
                "ON করলে button main menu-তে থাকবে, OFF করলে remove হবে।\n"
                "↕ Single দিলে button একা থাকবে, ↔ Side দিলে পরের Side button-এর সাথে পাশাপাশি থাকবে।"
            ),
            reply_markup=main_menu_button_settings_keyboard(),
        )

    elif data.startswith("toggle_main_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        button_key = data.replace("toggle_main_", "", 1)
        settings = get_main_menu_button_settings()
        if button_key not in settings:
            answer_callback(call["id"], "❌ Button not found.", show_alert=True)
            return
        settings[button_key] = not bool(settings.get(button_key, True))
        save_db()
        answer_callback(
            call["id"],
            f"✅ {'Enabled' if settings[button_key] else 'Disabled'}",
            show_alert=False,
        )
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "🧩 <b>Main Menu Button Control</b>\n\n"
                "ON করলে button main menu-তে থাকবে, OFF করলে remove হবে।\n"
                "↕ Single দিলে button একা থাকবে, ↔ Side দিলে পরের Side button-এর সাথে পাশাপাশি থাকবে।"
            ),
            reply_markup=main_menu_button_settings_keyboard(),
        )

    elif data.startswith("layout_main_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        button_key = data.replace("layout_main_", "", 1)
        layout = get_main_menu_layout()
        if button_key not in layout:
            answer_callback(call["id"], "❌ Button not found.", show_alert=True)
            return
        layout[button_key] = "single" if layout.get(button_key) != "single" else "side"
        button = get_main_menu_button(button_key)
        if button:
            save_button_config(button["text"], layout=layout[button_key])
        save_db()
        answer_callback(
            call["id"],
            "✅ Set to single line" if layout[button_key] == "single" else "✅ Set side-by-side",
            show_alert=False,
        )
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "🧩 <b>Main Menu Button Control</b>\n\n"
                "ON/OFF দিয়ে button দেখানো বা সরানো যাবে।\n"
                "↕ Single = এক লাইনে একাই থাকবে\n"
                "↔ Side = পরের Side button-এর সাথে পাশাপাশি থাকবে।"
            ),
            reply_markup=main_menu_button_settings_keyboard(),
        )

    elif data == "reset_main_buttons":
        if not is_admin(chat_id):
            answer_callback(call["id"], "🚫 Admin access required.", show_alert=True)
            return
        settings = get_main_menu_button_settings()
        layout = get_main_menu_layout()
        for button in MAIN_MENU_BUTTONS:
            settings[button["key"]] = True
            layout[button["key"]] = "single" if button.get("admin_only") else "side"
        save_db()
        edit_message(
            chat_id,
            msg_id,
            render_body_text(
                "🧩 <b>Main Menu Button Control</b>\n\n"
                "All main menu buttons are enabled again."
            ),
            reply_markup=main_menu_button_settings_keyboard(),
        )

    elif data == "system_settings":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard())

    elif data == "stex_control":
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())

    elif data == "toggle_stex_auto":
        bot_settings["stex_auto"] = not bot_settings.get("stex_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())
        answer_callback(call["id"], f"✅ Stex Auto Range is now {'ON' if bot_settings['stex_auto'] else 'OFF'}!", show_alert=False)

    elif data == "add_stex_key":
        user_states[chat_id] = "wait_for_add_stex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new StexSMS API Key (e.g. nxa_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}]]})

    elif data == "view_stex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("stex_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_nxa_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select StexSMS Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_nxa_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("stex_keys", [])):
            del bot_settings["stex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ StexSMS Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_stex_keys", "id": call["id"]})

    elif data == "stex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_sc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_search_country":
        user_states[chat_id] = "wait_for_add_sc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Country Code (e.g. 880 or 92):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_search_country", "style": "danger"}]]})

    elif data.startswith("del_sc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("search_countries", [])):
            del bot_settings["search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Country Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "stex_search_country", "id": call["id"]})

    elif data == "manage_stex_srv":
        kb = []
        srvs = bot_settings.get("stex_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data:
                        emoji_id = app_data["id"]
                        break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "nx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("📦 <b>StexSMS Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "nx_add_srv":
        user_states[chat_id] = "wait_nx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("nx_srv_"):
        srv = data.replace("nx_srv_", "")
        kb = []
        countries = bot_settings["stex_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                        break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"nx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"nx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_stex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nx_add_cnt_"):
        srv = data.replace("nx_add_cnt_", "")
        user_states[chat_id] = "wait_nx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("nx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["stex_services"][srv].get(cnt, [])
        
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"nx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"nx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"nx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n<i>Click on a range below to delete it, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_nx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 88017):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("nx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["stex_services"].get(srv, {}).get(cnt, []):
            bot_settings["stex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("nx_del_srv_"):
        srv = data.replace("nx_del_srv_", "")
        if srv in bot_settings["stex_services"]: del bot_settings["stex_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_stex_srv", "id": call["id"]})

    elif data.startswith("nx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["stex_services"].get(srv, {}): del bot_settings["stex_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_srv_{srv}", "id": call["id"]})

    elif data == "voltx_control":
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())

    elif data == "toggle_voltx_auto":
        bot_settings["voltx_auto"] = not bot_settings.get("voltx_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())
        answer_callback(call["id"], f"✅ Voltx Auto Range is now {'ON' if bot_settings['voltx_auto'] else 'OFF'}!", show_alert=False)

    elif data == "add_voltx_key":
        user_states[chat_id] = "wait_for_add_voltx_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Voltx API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}]]})

    elif data == "view_voltx_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("voltx_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_vtx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Voltx Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_vtx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_keys", [])):
            del bot_settings["voltx_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_voltx_keys", "id": call["id"]})

    elif data == "voltx_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("voltx_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_vsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Voltx Allowed Ranges:</b>\nOnly these ranges/codes will be allowed in Voltx Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_voltx_search_country":
        user_states[chat_id] = "wait_for_add_vsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Voltx Range Code (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_search_country", "style": "danger"}]]})

    elif data.startswith("del_vsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_search_countries", [])):
            del bot_settings["voltx_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "voltx_search_country", "id": call["id"]})

    elif data == "manage_voltx_srv":
        kb = []
        srvs = bot_settings.get("voltx_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data: emoji_id = app_data["id"]; break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "vx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("⚡ <b>Voltx Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "vx_add_srv":
        user_states[chat_id] = "wait_vx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("vx_srv_"):
        srv = data.replace("vx_srv_", "")
        kb = []
        countries = bot_settings["voltx_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"vx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"vx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_voltx_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("vx_add_cnt_"):
        srv = data.replace("vx_add_cnt_", "")
        user_states[chat_id] = "wait_vx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("vx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["voltx_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"vx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"vx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"vx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n<i>Click on a range below to delete it, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("vx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_vx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("vx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["voltx_services"].get(srv, {}).get(cnt, []):
            bot_settings["voltx_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("vx_del_srv_"):
        srv = data.replace("vx_del_srv_", "")
        if srv in bot_settings["voltx_services"]: del bot_settings["voltx_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_voltx_srv", "id": call["id"]})

    elif data.startswith("vx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["voltx_services"].get(srv, {}): del bot_settings["voltx_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_srv_{srv}", "id": call["id"]})

    elif data == "univ_control":
        edit_message(chat_id, msg_id, univ_control_text(), reply_markup=univ_control_keyboard())

    elif data == "add_univ_key":
        user_states[chat_id] = "wait_for_add_univ_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Universal API Token (or the full <code>viewstats?token=...</code> URL):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "univ_control", "style": "danger"}]]})

    elif data == "view_univ_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("univ_keys", [])):
            safe_name = key[:6] + "..." + key[-4:] if len(key) > 12 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_unk_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "univ_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Universal Token to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_unk_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("univ_keys", [])):
            del bot_settings["univ_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Universal Token Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_univ_keys", "id": call["id"]})

    elif data == "ivas_control":
        edit_message(chat_id, msg_id, ivas_control_text(), reply_markup=ivas_control_keyboard())

    elif data == "add_ivas_key":
        user_states[chat_id] = "wait_for_add_ivas_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new IVAS API Key (used as <code>Authorization: Bearer</code>):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ivas_control", "style": "danger"}]]})

    elif data == "view_ivas_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("ivas_keys", [])):
            safe_name = key[:10] + "..." if len(key) > 10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_ivk_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ivas_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select IVAS Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_ivk_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("ivas_keys", [])):
            del bot_settings["ivas_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ IVAS Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_ivas_keys", "id": call["id"]})

    elif data == "ivas_pool_info":
        edit_message(chat_id, msg_id, ivas_pool_info_text(), reply_markup={"inline_keyboard": [
            [{"text": "Refresh Pool", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "ivas_pool_refresh", "style": "success"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ivas_control", "style": "primary"}]]})

    elif data == "ivas_pool_refresh":
        answer_callback(call["id"], "🔄 Refreshing IVAS pool, please wait...", show_alert=False)
        ivas_refresh_pool_blocking(90)
        edit_message(chat_id, msg_id, ivas_pool_info_text(), reply_markup={"inline_keyboard": [
            [{"text": "Refresh Pool", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "ivas_pool_refresh", "style": "success"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ivas_control", "style": "primary"}]]})

    elif data == "ivas_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("ivas_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_ivsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_ivas_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ivas_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>IVAS Allowed Ranges:</b>\nOnly these number prefixes will be allowed in IVAS Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_ivas_search_country":
        user_states[chat_id] = "wait_for_add_ivsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the number prefix (e.g. 25884):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ivas_search_country", "style": "danger"}]]})

    elif data.startswith("del_ivsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("ivas_search_countries", [])):
            del bot_settings["ivas_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ IVAS Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "ivas_search_country", "id": call["id"]})

    elif data == "manage_ivas_srv":
        kb = []
        srvs = bot_settings.get("ivas_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data: emoji_id = app_data["id"]; break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"iv_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "iv_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ivas_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("📶 <b>IVAS Services Manager</b>\nManage your IVAS number services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "iv_add_srv":
        user_states[chat_id] = "wait_iv_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("iv_srv_"):
        srv = data[len("iv_srv_"):]
        kb = []
        countries = bot_settings.setdefault("ivas_services", {}).get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"iv_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add from IVAS Pool", "icon_custom_emoji_id": "5336972142066047577", "callback_data": f"iv_pool_{srv}_0", "style": "success"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"iv_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"iv_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_ivas_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("iv_pool_"):
        srv, page = data[len("iv_pool_"):].rsplit("_", 1)
        page = max(0, int(page))
        _rc = ivas_pool_ranges()
        if not _rc and bot_settings.get("ivas_keys"):
            answer_callback(call["id"], "⏳ Loading IVAS pool, please wait...", show_alert=False)
            ivas_refresh_pool_blocking(90)
            _rc = ivas_pool_ranges()
        if not _rc:
            edit_message(chat_id, msg_id, render_body_text("⚠️ No ranges found in the IVAS pool.\nAdd an IVAS key and check <b>Numbers Pool</b> for errors (wrong key, API disabled...)."), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"iv_srv_{srv}", "style": "danger"}]]})
        else:
            temp_data.setdefault(chat_id, {})["ivas_ranges"] = _rc
            _added = set()
            for _lst in bot_settings.get("ivas_services", {}).get(srv, {}).values():
                _added.update(_lst)
            _PER = 8
            _pages = max(1, -(-len(_rc) // _PER))
            page = min(page, _pages - 1)
            kb = []
            for i in range(page * _PER, min(len(_rc), (page + 1) * _PER)):
                rn, cnt_n, country = _rc[i]
                mark = "✅ " if rn in _added else ""
                kb.append([{"text": f"{mark}{rn} ({cnt_n})", "callback_data": f"iv_pick_{srv}_{i}", "style": "success" if rn in _added else "primary"}])
            nav = []
            if page > 0: nav.append({"text": "Prev", "callback_data": f"iv_pool_{srv}_{page - 1}", "style": "primary"})
            if page < _pages - 1: nav.append({"text": "Next", "callback_data": f"iv_pool_{srv}_{page + 1}", "style": "primary"})
            if nav: kb.append(nav)
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"iv_srv_{srv}", "style": "danger"}])
            txt = f"📶 <b>IVAS Pool Ranges → {srv}</b>\n\nTap a range to add it to <b>{srv}</b> (country is detected automatically).\n✅ = already added, tap again to remove.\nPage {page + 1}/{_pages} | {len(_rc)} ranges"
            edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("iv_pick_"):
        srv, idx = data[len("iv_pick_"):].rsplit("_", 1)
        idx = int(idx)
        _rc = (temp_data.get(chat_id) or {}).get("ivas_ranges") or ivas_pool_ranges()
        if 0 <= idx < len(_rc):
            rn, cnt_n, country = _rc[idx]
            svc = bot_settings.setdefault("ivas_services", {}).setdefault(srv, {})
            _found = next((c for c, lst in svc.items() if rn in lst), None)
            if _found:
                svc[_found].remove(rn)
                _note = f"➖ {rn} removed from {srv}"
            else:
                svc.setdefault(country, []).append(rn)
                if rn.isdigit():
                    _sc = bot_settings.setdefault("ivas_search_countries", [])
                    if rn not in _sc: _sc.append(rn)
                _note = f"✅ {rn} added to {srv} ({country})"
            save_db()
            answer_callback(call["id"], _note, show_alert=False)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"iv_pool_{srv}_{idx // 8}", "id": call["id"]})

    elif data.startswith("iv_add_cnt_"):
        srv = data[len("iv_add_cnt_"):]
        user_states[chat_id] = "wait_iv_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("iv_cnt_"):
        srv, cnt = data[len("iv_cnt_"):].split("_", 1)
        ranges = bot_settings.setdefault("ivas_services", {}).get(srv, {}).get(cnt, [])
        kb = []
        row = []
        for ridx, r in enumerate(ranges):
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"iv_dr_{srv}_{cnt}_{ridx}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"iv_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"iv_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"iv_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n<i>Click on a range below to delete it, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("iv_addr_"):
        srv, cnt = data[len("iv_addr_"):].split("_", 1)
        user_states[chat_id] = "wait_iv_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b>\nNumber prefix (e.g. 25884) or IVAS range name (e.g. MOZAMBIQUE 2950):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"iv_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("iv_dr_"):
        srv, cnt, ridx = data[len("iv_dr_"):].split("_", 2)
        _lst = bot_settings.get("ivas_services", {}).get(srv, {}).get(cnt, [])
        if 0 <= int(ridx) < len(_lst):
            _removed = _lst.pop(int(ridx))
            save_db()
            answer_callback(call["id"], f"✅ Range {_removed} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"iv_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("iv_del_srv_"):
        srv = data[len("iv_del_srv_"):]
        if srv in bot_settings.get("ivas_services", {}): del bot_settings["ivas_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_ivas_srv", "id": call["id"]})

    elif data.startswith("iv_del_cnt_"):
        srv, cnt = data[len("iv_del_cnt_"):].split("_", 1)
        if cnt in bot_settings.get("ivas_services", {}).get(srv, {}): del bot_settings["ivas_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"iv_srv_{srv}", "id": call["id"]})

    elif data == "zenex_control":
        edit_message(chat_id, msg_id, zenex_control_text(), reply_markup=zenex_control_keyboard())

    elif data == "toggle_zenex_auto":
        bot_settings["zenex_auto"] = not bot_settings.get("zenex_auto", False)
        save_db()
        edit_message(chat_id, msg_id, zenex_control_text(), reply_markup=zenex_control_keyboard())
        answer_callback(call["id"], f"✅ Zenex Auto Range is now {'ON' if bot_settings['zenex_auto'] else 'OFF'}!", show_alert=False)

    elif data == "add_zenex_key":
        user_states[chat_id] = "wait_for_add_zenex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Zenex API Key (sent as <code>mapikey</code> header):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}]]})

    elif data == "view_zenex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("zenex_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_znx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Zenex Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_znx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_keys", [])):
            del bot_settings["zenex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_zenex_keys", "id": call["id"]})

    elif data == "zenex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("zenex_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_zsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zenex_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Zenex Allowed Ranges:</b>\nOnly these ranges/codes will be allowed in Zenex Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_zenex_search_country":
        user_states[chat_id] = "wait_for_add_zsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Zenex Range Code (e.g. 44738):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_search_country", "style": "danger"}]]})

    elif data.startswith("del_zsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_search_countries", [])):
            del bot_settings["zenex_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "zenex_search_country", "id": call["id"]})

    elif data == "manage_zenex_srv":
        kb = []
        srvs = bot_settings.get("zenex_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data: emoji_id = app_data["id"]; break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"zx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "zx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🛰 <b>Zenex Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "zx_add_srv":
        user_states[chat_id] = "wait_zx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("zx_srv_"):
        srv = data.replace("zx_srv_", "")
        kb = []
        countries = bot_settings["zenex_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"zx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_zenex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("zx_add_cnt_"):
        srv = data.replace("zx_add_cnt_", "")
        user_states[chat_id] = "wait_zx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("zx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["zenex_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"zx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n<i>Click on a range below to delete it, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("zx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_zx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 44738):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("zx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["zenex_services"].get(srv, {}).get(cnt, []):
            bot_settings["zenex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("zx_del_srv_"):
        srv = data.replace("zx_del_srv_", "")
        if srv in bot_settings["zenex_services"]: del bot_settings["zenex_services"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_zenex_srv", "id": call["id"]})

    elif data.startswith("zx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["zenex_services"].get(srv, {}): del bot_settings["zenex_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zx_srv_{srv}", "id": call["id"]})

    elif data == "manage_fj":
        if not is_admin(chat_id):
            return
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "toggle_fj":
        if not is_admin(chat_id):
            return
        bot_settings["fj_on"] = not bot_settings["fj_on"]
        save_db()
        _warn = ""
        if bot_settings["fj_on"] and not bot_settings["fj_channels"]:
            _warn = "\n⚠️ কোনো channel যোগ করা নেই — channel না দিলে force join চালু হবে না।"
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:{_warn}"), reply_markup=fj_settings_keyboard())

    elif data == "fj_alert_toggle":
        if not is_admin(chat_id):
            return
        bot_settings["fj_alert_on"] = not fj_alert_enabled()
        save_db()
        answer_callback(call["id"], f"Join alert {'ON' if bot_settings['fj_alert_on'] else 'OFF'}")
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "fj_report":
        if not is_admin(chat_id):
            return
        answer_callback(call["id"])
        _rich, _plain, _mk = build_fj_report_card()
        if not edit_rich_card(chat_id, msg_id, _rich, _mk):
            edit_message(chat_id, msg_id, _plain, reply_markup=_mk)

    elif data == "test_fj":
        if not is_admin(chat_id):
            return
        _bid = get_bot_id()
        _lines = [f"{PEM['link']} <b>FORCE JOIN TEST</b>", f"Status: <b>{'ON' if bot_settings['fj_on'] else 'OFF'}</b>", ""]
        if not bot_settings["fj_channels"]:
            _lines.append("⚠️ কোনো channel যোগ করা নেই।")
        for _ch in bot_settings["fj_channels"]:
            _r = api_call("getChatMember", {"chat_id": _ch, "user_id": _bid}) if _bid else {}
            _st = ((_r.get("result") or {}).get("status") if isinstance(_r, dict) and _r.get("ok") else None)
            _url = fj_join_url(_ch)
            if _st in ("administrator", "creator"):
                _res = "✅ bot admin আছে"
            else:
                _res = "❌ " + html.escape(str((_r.get("description") if isinstance(_r, dict) else "") or "bot admin নেই")[:100])
            _lines.append(f"• <code>{html.escape(str(_ch))}</code> — {_res}")
            _lines.append(f"   Join link: {'✅' if _url else '❌ পাওয়া যায়নি (ID + link দিয়ে আবার যোগ করুন)'}")
        _lines.append("\n<i>Admin-রা force join থেকে বাদ, তাই test অন্য account দিয়ে করুন।</i>")
        edit_message(chat_id, msg_id, render_body_text("\n".join(_lines)), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "primary"}]]})

    elif data == "add_fj":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_add_fj"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Channel Username or ID:\n<code>@mychannel</code>\n<code>-1001234567890</code>\n\nPrivate channel হলে ID + invite link একসাথে:\n<code>-1001234567890 https://t.me/+AbCdEf</code>\n<i>(Bot-কে channel-এর Admin বানাতে হবে)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})

    elif data.startswith("del_fj_"):
        if not is_admin(chat_id):
            return
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]):
            _gone = bot_settings["fj_channels"][idx]
            del bot_settings["fj_channels"][idx]
            (bot_settings.get("fj_links") or {}).pop(_gone, None)
            _fj_url_cache.pop(_gone, None)
            save_db()
            answer_callback(call["id"], "✅ Channel deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "manage_admins":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "add_adm":
        user_states[chat_id] = "wait_for_add_adm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID of the new Admin:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_admins", "style": "danger"}]]})

    elif data.startswith("del_adm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["admins"]):
            del bot_settings["admins"][idx]
            save_db()
            answer_callback(call["id"], "✅ Admin deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "manage_otp_groups":
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "add_fw":
        user_states[chat_id] = "wait_for_add_fw_id"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Group ID/Username to forward messages to:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data.startswith("manage_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            grp_id = bot_settings["fw_groups"][idx]["chat_id"]
            edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {grp_id}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("add_fwbtn_"):
        idx = int(data.split("_")[2])
        user_states[chat_id] = "wait_for_add_fw_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "fw_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Custom Inline Button format:\n<code>Button Text - https://link.com</code>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_fw_{idx}", "style": "danger"}]]})

    elif data.startswith("del_fwbtn_"):
        parts = data.split("_")
        idx, b_idx = int(parts[2]), int(parts[3])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            if 0 <= b_idx < len(bot_settings["fw_groups"][idx]["buttons"]):
                del bot_settings["fw_groups"][idx]["buttons"][b_idx]
                save_db()
                answer_callback(call["id"], "✅ Button deleted!", show_alert=True)
                edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("del_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            del bot_settings["fw_groups"][idx]
            save_db()
            answer_callback(call["id"], "✅ Group deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "edit_otp_link":
        user_states[chat_id] = "wait_for_otp_link"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new OTP Group Link:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data == "manage_panels":
        api_count = len([p for p in bot_settings["panels"] if p.get("type") == "API Panel"])
        cpt_count = len([p for p in bot_settings["panels"] if p.get("type", "API Panel") == "Auto Captcha Panel"])
        text = f"{PEM['gear']} <b>Panel Management</b>\n\nSelect which type of panel system you want to manage:"
        kb = {"inline_keyboard": [
            [{"text": f"Manage API Panels ({api_count})", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "manage_api_panels", "style": "primary"}],
            [{"text": f"Manage Auto Captcha Panels ({cpt_count})", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "manage_cpt_panels", "style": "primary"}],
            [{"text": "Back to System", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=kb)

    elif data in ["manage_api_panels", "manage_cpt_panels"]:
        p_type = "API Panel" if data == "manage_api_panels" else "Auto Captcha Panel"
        p_list = [p for p in bot_settings["panels"] if p.get("type", "API Panel") == p_type]
        icon = f"{PEM['world']} API" if p_type == 'API Panel' else f"{PEM['lock']} Auto Captcha"
        
        text = f"{icon} <b>{p_type}s Management</b>\n\n👀 <b>Active Monitors:</b> {len(p_list)}\n\n🟢 <b>Available Providers:</b>\n"
        for p in p_list:
            status = "Monitoring" if p['status'] == 'ON' else "Stopped"
            login_state = p.get('login_status', '')
            if p['type'] == 'Auto Captcha Panel':
                conf = f" {login_state}" if login_state else f"{PEM['ok']} Configured"
            else:
                conf = f"{PEM['ok']} Configured" if p.get('api_url') else f"{PEM['no']} Not Configured"
            text += f"• {p['name']}: {PEM['ok'] if p['status']=='ON' else PEM['no']} {status} | {conf}\n"
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=typed_panels_list_keyboard(p_type))

    elif data in ["add_api_panel", "add_cpt_panel"]:
        user_states[chat_id] = "wait_for_panel_name"
        p_type = "api" if data == "add_api_panel" else "logc"
        temp_data[chat_id] = {"msg_id": msg_id, "add_type": p_type}
        edit_message(chat_id, msg_id, render_body_text("📝 Please send the name of the New Provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{'api' if p_type=='api' else 'cpt'}_panels", "style": "danger"}]]})

    elif data.startswith("add_ptype_"):
        pass

    elif data in ["list_del_api", "list_del_cpt"]:
        p_type = "API Panel" if data == "list_del_api" else "Auto Captcha Panel"
        kb = []
        for idx, p in enumerate(bot_settings["panels"]):
            if p.get("type", "API Panel") == p_type:
                kb.append([{"text": f"Delete {p['name']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"do_del_pnl_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{'api' if p_type=='API Panel' else 'cpt'}_panels", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['trash']} <b>Select a Provider to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("do_del_pnl_"):
        idx = int(data.split("_")[3])
        if 0 <= idx < len(bot_settings["panels"]):
            p_type = bot_settings["panels"][idx].get("type", "API Panel")
            del bot_settings["panels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Provider Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"manage_{'api' if p_type=='API Panel' else 'cpt'}_panels", "id": "internal"})

    elif data.startswith("tog_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            
            p["status"] = "ON" if p["status"] == "OFF" else "OFF"
            save_db()
            
            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))

    elif data.startswith("conf_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>\n<b>Num Col:</b> {p.get('num_col_name')} (Idx: {p.get('num_col_idx')})\n<b>Msg Col:</b> {p.get('msg_col_name')} (Idx: {p.get('msg_col_idx')})"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))

    elif data.startswith("set_p_api_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_api"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the API URL for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_tok_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_tok"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Token for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_fapi_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_fapi"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the FULL API URL (Example: http://api.com/get?key=YOUR_TOKEN&start=0):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_rec_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_rec"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the number of records to fetch (e.g. 10).\nType <code>0</code> for Unlimited:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("test_p_conn_"):
        idx = int(data.split("_")[3])
        p = bot_settings["panels"][idx]
        wait_msg = send_message(chat_id, render_body_text("⏳ Testing connection. Please wait..."))
        wait_msg_id = wait_msg.get("result", {}).get("message_id") if wait_msg else None
        answer_callback(call["id"])
        
        try:
            parsed = []
            raw_text = ""
            
            if p["type"] == "Auto Captcha Panel":
                sess = panel_sessions.get(idx)
                if not sess:
                    success = attempt_auto_login(p, idx)
                    if not success:
                        if wait_msg_id: delete_message(chat_id, wait_msg_id)
                        send_message(chat_id, render_body_text(f"❌ <b>Auto Login Failed!</b>\nReason: {html.escape(str(p.get('login_status', 'Unknown')))}"))
                        return
                    sess = panel_sessions.get(idx)
                    
                login_url = p.get("login_url", "").strip()
                if not login_url.startswith("http"): login_url = "http://" + login_url
                msg_link = p.get("msg_link", "").strip()
                if not msg_link.startswith("http") and msg_link != "": msg_link = "http://" + msg_link
                check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"
                
                # 🌟 test connection supports sAjaxSource & HTML table parser
                parsed, raw_text = fetch_cpt_panel_cdrs(p, sess, check_url)
                
            else:
                full_url = p.get("full_api_url", "").strip()
                url = p.get("api_url", "").strip()
                token = p.get("token", "").strip()
                if not full_url and not url:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ Please Set API URL or Full API URL first!"))
                    return
                
                urls_to_try = []
                if full_url:
                    urls_to_try.append(full_url)
                else:
                    if "{token}" in url or "{key}" in url:
                        urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                    elif "token=" in url or "key=" in url:
                        urls_to_try.append(url)
                    else:
                        sep = '&' if '?' in url else '?'
                        urls_to_try.append(f"{url}{sep}token={token}")
                        urls_to_try.append(f"{url}{sep}key={token}&start=0")
                        urls_to_try.append(f"{url}{sep}key={token}")
                    
                parsed = []
                raw_text = ""
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                for try_url in urls_to_try:
                    try:
                        res = requests.get(try_url, headers=headers, timeout=10)
                        raw_text = res.text
                        parsed = parse_panel_response(raw_text, p)
                        if parsed:
                            if not full_url and try_url != url and token:
                                p["api_url"] = try_url.replace(token, "{token}")
                                save_db()
                            break
                    except: pass
                 
            if wait_msg_id: delete_message(chat_id, wait_msg_id)
                 
            if parsed:
                txt = f"✅ <b>Connection Successful!</b>\n\n🎯 <b>Parsed Data Sample (Max 3):</b>\n\n"
                
                for i, sample in enumerate(parsed[:3]):
                    num = sample['number']
                    msg = sample['message']
                    otp = sample['otp']
                    
                    detected_app = detect_service(msg)
                    app_name = detected_app if detected_app else p.get("name", "Unknown")
                    app_full_name, prem_app_html = get_service_info_html(app_name, msg)
                    
                    txt += f"<b>{i+1}.</b> {prem_app_html} <b>{app_full_name}</b>\n"
                    txt += f"📱 Number: <code>{num}</code>\n"
                    txt += f"📝 Full Msg: <code>{html.escape(msg)}</code>\n"
                    txt += f"🔐 OTP: <code>{otp}</code>\n"
                    txt += "➖" * 12 + "\n"
                    
                send_message(chat_id, render_body_text(txt))
            else:
                if p["type"] == "Auto Captcha Panel":
                    try:
                        soup = BeautifulSoup(raw_text, 'html.parser')
                        tables = soup.find_all('table')
                        if tables:
                            full_table_data = "🔍 FULL TABLE DATA (A-Z)\n" + "="*50 + "\n\n"
                            for t_idx, table in enumerate(tables):
                                full_table_data += f"--- Table {t_idx+1} ---\n"
                                rows = table.find_all('tr')
                                for r_idx, row in enumerate(rows):
                                    cols = row.find_all(['th', 'td'])
                                    col_texts = [f"[{c_idx+1}] {c.get_text(separator=' ', strip=True)}" for c_idx, c in enumerate(cols)]
                                    full_table_data += f"Row {r_idx+1}: {' | '.join(col_texts)}\n"
                                full_table_data += "\n" + "="*50 + "\n"
                            
                            send_document(chat_id, f"Full_Panel_Data_{idx}.txt", full_table_data.encode('utf-8'))
                            fail_txt = f"⚠️ <b>Connected, but couldn't parse OTP data!</b>\n\n<i>আমি ওই লিংকের সম্পূর্ণ (A-Z) ডাটা একটি Text File এ পাঠিয়েছি। ফাইলটি ওপেন করে সঠিক Column Number (যেমন: [1], [3]) চেক করে প্যানেলে আপডেট করে নাও।</i>"
                            send_message(chat_id, render_body_text(fail_txt))
                        else:
                            send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but no HTML Table found!</b>\nMake sure the message link is correct."))
                    except Exception as e:
                        send_message(chat_id, render_body_text(f"❌ <b>Error parsing HTML:</b> {html.escape(str(e))}"))
                else:
                    safe_html = html.escape(str(raw_text)[:300])
                    send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but couldn't find/parse OTP data.</b>\n\n<i>Make sure your API config is correct.</i>\n\nRaw HTML/Data (excerpt):\n<code>{safe_html}...</code>"))
        except Exception as e:
            if wait_msg_id: delete_message(chat_id, wait_msg_id)
            send_message(chat_id, render_body_text(f"❌ <b>Connection Failed!</b>\nError: {html.escape(str(e))}"))

    elif data == "rm_control":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>RM CONTROL PANEL</b>"), reply_markup=rm_control_keyboard())

    elif data == "rm_toggle_w":
        bot_settings["withdraw_on"] = not bot_settings["withdraw_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>RM CONTROL PANEL</b>"), reply_markup=rm_control_keyboard())

    elif data == "manage_w_methods":
        edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())

    elif data == "add_wm":
        user_states[chat_id] = "wait_for_add_wm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the name of the new Withdrawal Method:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_w_methods", "style": "danger"}]]})

    elif data.startswith("del_wm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["w_methods"]):
            del bot_settings["w_methods"][idx]
            save_db()
            answer_callback(call["id"], "✅ Method deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())

    elif data == "rm_reset_cnt":
        with _num_otp_lock:
            bot_settings["number_otp_counts"] = {}
        save_db()
        answer_callback(call["id"], "✅ Number OTP counts reset!", show_alert=True)

    elif data.startswith("rm_"):
        key = data[len("rm_"):]
        key_map = {"min_w": "min_withdraw", "otp_r": "otp_reward", "ref_r": "refer_reward", "cool": "cooldown", "num_req": "num_req", "num_share": "num_share", "num_otp_lim": "otp_per_number_limit", "sup_link": "support_link", "w_group": "w_group"}
        if key in key_map:
            temp_data[chat_id] = {"msg_id": msg_id, "key": key_map[key]}
            user_states[chat_id] = "set_rm"
            cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_rm_edit", "style": "danger"}]]}
            _hint = ""
            if key_map[key] == "otp_per_number_limit":
                _hint = "\n\nEkta number e koyta OTP porjonto revenue dibe? (0 = unlimited)\nEkhon: <b>" + _otp_limit_label() + "</b>"
            edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>{key_map[key]}</code>:{_hint}"), reply_markup=cancel_kb)
            answer_callback(call["id"])

    elif data == "back_to_services":
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        ivas_srvs = set(bot_settings.get("ivas_services", {}).keys())
        all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zenex_srvs).union(ivas_srvs)
        
        if not all_services:
            answer_callback(call["id"], "❌ No numbers or services available!", show_alert=True)
            return
            
        c_msg = bot_settings["custom_messages"].get("get_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))
        
        kb = build_service_rows(all_services)
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data.startswith("g_s_"):
        service = data.split("g_s_")[1]
        local_cnts = set([b["country"] for b in number_batches.values() if b["service"] == service and b["numbers"]])
        stex_cnts = set(bot_settings.get("stex_services", {}).get(service, {}).keys())
        voltx_cnts = set(bot_settings.get("voltx_services", {}).get(service, {}).keys())
        zenex_cnts = set(bot_settings.get("zenex_services", {}).get(service, {}).keys())
        ivas_cnts = set(bot_settings.get("ivas_services", {}).get(service, {}).keys())
        all_countries = local_cnts.union(stex_cnts).union(voltx_cnts).union(zenex_cnts).union(ivas_cnts)
        
        c_msg = bot_settings["custom_messages"].get("select_country", {})
        raw_txt = c_msg.get("text", "📌 Select a country for {service}:").replace("{service}", service)
        txt = render_body_text(raw_txt)
        
        kb = []
        for c in sorted(all_countries):
            flag_char, flag_id = find_country_flag(c, service)
            otp_price = get_otp_reward(chat_id, service, None, c)
            btn = {"text": f"{c} - {fmt_bdt(otp_price)} BDT/OTP", "callback_data": f"g_c_{service}_{c}", "style": "success"}
            if flag_id: btn["icon_custom_emoji_id"] = flag_id
            else: btn["text"] = f"{flag_char} {btn['text']}"
            kb.append([btn])
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_services", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data == "recent_otp":
        if not get_recent_otps(chat_id):
            answer_callback(call["id"], "📭 No OTP received yet.", show_alert=True)
        else:
            answer_callback(call["id"])
            open_recent_otp_table(chat_id)

    elif data == "recent_otp_close":
        _view = _recent_otp_views.pop(str(chat_id), None) or {}
        delete_message(chat_id, msg_id)
        try:
            restore_number_card(chat_id, _view.get("snap"))
        except Exception as _exc:
            import traceback
            traceback.print_exc()
            print(f"⚠️ [Recent OTP] close/restore error: {_exc}")

    elif data in ("cc_add", "cc_rm"):
        try:
            ok = apply_cc_mode(chat_id, msg_id, with_cc=(data == "cc_add"))
            if not ok:
                answer_callback(call["id"], "⌛ This number session has expired.", show_alert=True)
        except Exception as e:
            print(f"[CC] error: {e}")

    elif data.startswith("g_c_") or data.startswith("c_n_"):
        # ১. গ্লোবাল কুলডাউন চেক (সকল নাম্বার মেথডের জন্য)
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Please wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s.", show_alert=True)
            return
        
        # কুলডাউন আপডেট
        user_cooldowns[chat_id] = now
        
        # আগের নাম্বার এক্সপায়ার করা
        expire_previous_number(chat_id)

        # যদি সার্চ নাম্বার থেকে আসে
        if data.startswith("c_n_s_"):
            is_voltx_req = data.endswith("_vtx")
            is_stex_req = data.endswith("_stx")   # console deep-link / Change Number for a Stex range
            is_zenex_req = data.endswith("_zen")  # console deep-link / Change Number for a Zenex range
            is_ivas_req = data.endswith("_ivs")   # Change Number / service range for an IVAS number
            clean_data = data[:-4] if (is_voltx_req or is_stex_req or is_zenex_req or is_ivas_req) else data
            parts_s = clean_data.split("_", 4)
            
            query = parts_s[3] if len(parts_s) > 3 else ""
            service_from_cb = parts_s[4] if len(parts_s) > 4 else None
            
            allowed_countries = bot_settings.get("search_countries", [])
            voltx_allowed = bot_settings.get("voltx_search_countries", [])
            
            is_stex_allowed = any(query.startswith(c) for c in allowed_countries) if allowed_countries else False
            is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
            zenex_allowed = bot_settings.get("zenex_search_countries", [])
            is_zenex_allowed = any(query.startswith(c) for c in zenex_allowed) if zenex_allowed else False
            ivas_allowed = bot_settings.get("ivas_search_countries", [])
            is_ivas_allowed = any(query.startswith(c) for c in ivas_allowed) if ivas_allowed else False
            if call.get("console_btn") or is_stex_req or is_voltx_req or is_zenex_req or is_ivas_req:
                # Range comes from a console SMS forwarded by the bot itself -> always allowed (also for Change Number)
                is_stex_allowed = not is_voltx_req and not is_zenex_req and not is_ivas_req
                is_voltx_allowed = is_voltx_req
                is_zenex_allowed = is_zenex_req
                is_ivas_allowed = is_ivas_req
            
            if not is_voltx_req and not is_zenex_req and not is_ivas_req and not is_stex_allowed and not is_voltx_allowed and not is_zenex_allowed and not is_ivas_allowed:
                answer_callback(call["id"], "❌ This country code is not allowed for search!", show_alert=True)
                return
                
            edit_message(chat_id, msg_id, render_body_text('<tg-emoji emoji-id="5341498088408234504">⌛</tg-emoji> <i>Processing... Finding Number...</i>'))
            wait_msg_id = msg_id
            
            found_indices = []
            for b_id, b_data in number_batches.items():
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))
            
            fetched_nums = []
            assigned_rate_context = {}
            if not found_indices:
                api_found = False
                req_count = bot_settings.get("num_req", 1)
                
                # প্রথমে Voltx চেক করবে
                if (is_voltx_allowed or is_voltx_req) and not is_stex_req:
                    voltx_keys = bot_settings.get("voltx_keys", [])
                    for _ in range(req_count):
                        if len(fetched_nums) >= req_count: break
                        for api_key in voltx_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                payload = {"rid": query}
                                res = requests.post(f"{VOLTX_BASE_URL}/getnum", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                note_getnum_result(chat_id, "VOLTX", query, resp_data)
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    voltx_assigned_numbers[num_str] = chat_id 
                                    api_found = True
                                    global total_assigned_stats
                                    total_assigned_stats += 1
                                    is_voltx_req = True # মার্ক করে দিলাম যাতে পরবর্তীতে Voltx রিকোয়েস্ট হিসেবে কাজ করে
                                    break
                            except: continue

                # Voltx এ না পেলে বা আরও নাম্বার লাগলে StexSMS তে চেক করবে
                if len(fetched_nums) < req_count and (is_stex_allowed and not is_voltx_req):
                    stex_keys = bot_settings.get("stex_keys", [])
                    for _ in range(req_count - len(fetched_nums)):
                        for api_key in stex_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = requests.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                note_getnum_result(chat_id, "STEX", query, resp_data)
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    stex_assigned_numbers[num_str] = chat_id 
                                    api_found = True
                                    total_assigned_stats += 1
                                    break
                            except: continue

                # Stex এ না পেলে (বা Zenex range হলে) Zenex এ চেক করবে
                if len(fetched_nums) < req_count and is_zenex_allowed and not is_voltx_req and not is_stex_req:
                    for _ in range(req_count - len(fetched_nums)):
                        _zn = zenex_get_number(query, chat_id=chat_id)
                        if not _zn:
                            break
                        fetched_nums.append(_zn)
                        zenex_assigned_numbers[_zn] = chat_id
                        api_found = True
                        total_assigned_stats += 1
                        is_zenex_req = True   # Change Number -> Zenex আবার

                # IVAS (number pool) - only when Stex/Voltx/Zenex did not serve this range
                if len(fetched_nums) < req_count and is_ivas_allowed and not is_voltx_req and not is_stex_req and not is_zenex_req:
                    for _ in range(req_count - len(fetched_nums)):
                        _in = ivas_get_number(query, chat_id=chat_id)
                        if not _in:
                            break
                        fetched_nums.append(_in)
                        api_found = True
                        total_assigned_stats += 1
                        is_ivas_req = True   # Change Number -> IVAS again

                if not api_found:
                    answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
                    delete_message(chat_id, wait_msg_id)
                    return
                save_db()
            else:
                random.shuffle(found_indices)
                for b_id, idx in found_indices:
                    if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                    n_obj = number_batches[b_id]["numbers"][idx]
                    num_str = n_obj["num"]
                    fetched_nums.append(num_str)
                    _batch = number_batches[b_id]
                    assigned_rate_context[normalize_phone_number(num_str)] = {
                        "service": _batch.get("service", ""),
                        "country": _batch.get("country", ""),
                        "rate": _batch.get("rate"),
                    }
                    n_obj["shares"] += 1
                    n_obj["used_by"].append(chat_id)
                    total_assigned_stats += 1
                    if n_obj["shares"] >= bot_settings.get("num_share", 1):
                        n_obj["to_remove"] = True
                        used_numbers_list.append(num_str)
                for b_id in number_batches:
                    number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
                save_db()
                
            kb = []

            flags_db = bot_settings.get("premium_flags", {})
            country_emoji_html = ""
            for num in fetched_nums:
                char_flag, iso = get_flag_and_code(num)
                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                flag_emoji_id = "5780471598922337683"
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data: 
                            flag_emoji_id = flag_data["id"]
                            country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                        break
                if not country_emoji_html: country_emoji_html = char_flag
                kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "primary"}])
            
            vtx_ext = "_vtx" if is_voltx_req else ("_zen" if is_zenex_req else ("_ivs" if is_ivas_req else ("_stx" if is_stex_req else "")))
            srv_ext = f"_{service_from_cb}" if service_from_cb else ""
            kb.append(recent_otp_button_row())
            kb.append(cc_button_row())
            kb.append([{"text": "Change Number", "icon_custom_emoji_id": "6078127456898785994", "callback_data": f"c_n_s_{query}{srv_ext}{vtx_ext}", "style": "danger"}])
            
            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns: 
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
                
            if service_from_cb:
                kb.append([{"text": "BACK COUNTRY", "icon_custom_emoji_id": "6079955034202708951", "callback_data": f"g_s_{service_from_cb}", "style": "danger"}])
                
            kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "6147489559526513603", "url": bot_settings["otp_link"], "style": "primary"}])
            
            text_numbers = render_body_text(f"{country_emoji_html} NEW NUMBER\n")
            _rsess = try_rich_number_card(chat_id, wait_msg_id, fetched_nums, country_emoji_html, kb, service_name=service_from_cb, rate_ctx=assigned_rate_context, text=text_numbers)
            if _rsess:
                user_active_sessions[chat_id] = _rsess
                return
            play_number_animation(chat_id, wait_msg_id)
            final_msg_id = safe_edit_message(chat_id, wait_msg_id, text_numbers, kb)
            if final_msg_id: wait_msg_id = final_msg_id
            user_active_sessions[chat_id] = {
                "msg_id": wait_msg_id,
                "nums": fetched_nums,
                "number_rate_context": assigned_rate_context,
                "text": text_numbers,
                "reply_markup": {"inline_keyboard": copy.deepcopy(kb)},
            }
            return

        # যদি আপলোড করা বা সার্ভিস থেকে আসে
        parts = data.split("_")
        service = parts[2]
        country = parts[3]

        available_indices = []
        # Check Local Stock First
        for b_id, b_data in number_batches.items():
            if b_data["service"] == service and b_data["country"] == country:
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if chat_id not in n_obj.get("used_by", []):
                        available_indices.append((b_id, idx))

        # IF NO LOCAL STOCK, Check StexSMS & Voltx Services
        if not available_indices:
            stex_srv_data = bot_settings.get("stex_services", {}).get(service, {}).get(country)
            voltx_srv_data = bot_settings.get("voltx_services", {}).get(service, {}).get(country)
            zenex_srv_data = bot_settings.get("zenex_services", {}).get(service, {}).get(country)
            ivas_srv_data = bot_settings.get("ivas_services", {}).get(service, {}).get(country)
            is_ivas = False
            
            target_range = None
            is_voltx = False
            is_zenex = False
            
            if stex_srv_data and len(stex_srv_data) > 0:
                target_range = random.choice(stex_srv_data)
            elif voltx_srv_data and len(voltx_srv_data) > 0:
                target_range = random.choice(voltx_srv_data)
                is_voltx = True
            elif zenex_srv_data and len(zenex_srv_data) > 0:
                target_range = random.choice(zenex_srv_data)
                is_zenex = True
            elif ivas_srv_data and len(ivas_srv_data) > 0:
                target_range = random.choice(ivas_srv_data)
                is_ivas = True
                
            if target_range:
                user_cooldowns[chat_id] = 0
                vtx_flag = "_ivs" if is_ivas else ("_zen" if is_zenex else ("_vtx" if is_voltx else ""))
                handle_callback({"message": call["message"], "data": f"c_n_s_{target_range}_{service}{vtx_flag}", "id": call["id"]})
                return
            else:
                answer_callback(call["id"], "❌ Number out of stock or range missing!", show_alert=True)
                if data.startswith("c_n_"): delete_message(chat_id, msg_id)
                return

        random.shuffle(available_indices)
        
        fetched_nums = []
        assigned_rate_context = {}
        for b_id, idx in available_indices:
            if len(fetched_nums) >= bot_settings["num_req"]: break
            n_obj = number_batches[b_id]["numbers"][idx]
            
            fetched_nums.append(n_obj["num"])
            _batch = number_batches[b_id]
            assigned_rate_context[normalize_phone_number(n_obj["num"])] = {
                "service": _batch.get("service", ""),
                "country": _batch.get("country", ""),
                "rate": _batch.get("rate"),
            }
            n_obj["shares"] += 1
            n_obj["used_by"].append(chat_id)
            total_assigned_stats += 1
            
            if n_obj["shares"] >= bot_settings.get("num_share", 1):
                n_obj["to_remove"] = True
                used_numbers_list.append(n_obj["num"])

        for b_id in number_batches:
            number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
        save_db()

        if not fetched_nums:
            answer_callback(call["id"], "❌ You have already taken all numbers or stock is empty!", show_alert=True)
            if data.startswith("c_n_"): delete_message(chat_id, msg_id)
            return

        kb = []
        
        flags_db = bot_settings.get("premium_flags", {})
        country_emoji_html = ""
        for num in fetched_nums:
            char_flag, iso = get_flag_and_code(num)
            display_num = f"+{num}" if not num.startswith("+") else num
            
            flag_emoji_id = "5780471598922337683" # Default Flag
            for flag_code, flag_data in flags_db.items():
                if iso == flag_data.get("iso"):
                    if "id" in flag_data: 
                        flag_emoji_id = flag_data["id"]
                        country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                    break
            
            if not country_emoji_html: country_emoji_html = char_flag
            kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "primary"}])
            
        kb.append(recent_otp_button_row())
            
        kb.append(cc_button_row())
        kb.append([{"text": "Change Number", "icon_custom_emoji_id": "6078127456898785994", "callback_data": f"c_n_{service}_{country}", "style": "danger"}])
                   
        c_btns = bot_settings["custom_messages"].get("get_number", {}).get("buttons", [])
        for c_b in c_btns: 
            b_copy = c_b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([{"text": "BACK COUNTRY", "icon_custom_emoji_id": "6079955034202708951", "callback_data": f"g_s_{service}", "style": "danger"}])
        kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "6147489559526513603", "url": bot_settings["otp_link"], "style": "primary"}])
        
        text_numbers = render_body_text(f"{country_emoji_html} NEW NUMBER\n")
        _rsess = try_rich_number_card(chat_id, msg_id, fetched_nums, country_emoji_html, kb, service_name=service, rate_ctx=assigned_rate_context, text=text_numbers)
        if _rsess:
            user_active_sessions[chat_id] = _rsess
        else:
            # সবসময় মেসেজ ইডিট করবে (Change Number করলেও নতুন মেসেজ আসবে না)
            try:
                play_number_animation(chat_id, msg_id)
                edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
                user_active_sessions[chat_id] = {
                    "msg_id": msg_id,
                    "nums": fetched_nums,
                    "number_rate_context": assigned_rate_context,
                    "text": text_numbers,
                    "reply_markup": {"inline_keyboard": copy.deepcopy(kb)},
                }
            except:
                # যদি মেসেজ ইডিট করা সম্ভব না হয় (যেমন অনেক আগের মেসেজ), তবে নতুন মেসেজ দিবে
                play_number_animation(chat_id)
                msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
                if msg_res and "result" in msg_res:
                    user_active_sessions[chat_id] = {
                        "msg_id": msg_res["result"]["message_id"],
                        "nums": fetched_nums,
                        "number_rate_context": assigned_rate_context,
                        "text": text_numbers,
                        "reply_markup": {"inline_keyboard": copy.deepcopy(kb)},
                    }

    elif data.startswith("wapp_") or data.startswith("wrej_"):
        # অ্যাডমিন চেক (User ID চেক করতে হবে)
        user_id_clicked = call["from"]["id"]
        if not is_admin(user_id_clicked):
            answer_callback(call["id"], "🚫 Only Bot Admins can process withdrawals!", show_alert=True)
            return
            
        action = "APPROVE" if data.startswith("wapp_") else "REJECT"
        req_id = data.replace("wapp_", "").replace("wrej_", "")
        
        if req_id in pending_withdrawals:
            req_data = pending_withdrawals[req_id]
            u_id, amt = req_data["user_id"], req_data["amount"]
            num = req_data["number"]
            full_name = req_data.get("full_name", u_id)
            
            if action == "APPROVE" and len(num) >= 7:
                masked_num = f"{num[:4]}❖TOP❖{num[-3:]}"
            else:
                masked_num = num
            
            status_text = "APPROVED" if action == "APPROVE" else "REJECTED"
            emoji_icon_id = "5352694861990501856" if action == "APPROVE" else "5420130255174145507"
            new_text = f"🎙 <b>WITHDRAWAL {status_text}</b>\n\n👤 <b>USER:</b> <a href='tg://user?id={u_id}'>{full_name}</a>\n💳 <b>WITHDRAWAL:</b> {amt} BDT\n🍏 <b>NUMBER:</b> <code>{masked_num}</code>\n🏦 <b>METHOD:</b> {req_data['method']}\n\n🧾 <b>REQ ID:</b> {req_id}\n👨‍⚖️ <b>PROCESSED BY ADMIN</b>"
            
            kb = {"inline_keyboard": [[{"text": status_text, "icon_custom_emoji_id": emoji_icon_id, "callback_data": "ignore", "style": "success" if action == "APPROVE" else "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(new_text), reply_markup=kb)
            
            if action == "REJECT":
                update_balance(u_id, amt) 
                send_message(u_id, render_body_text(f"❌ Your {amt} BDT withdrawal request was rejected. Balance refunded."))
            else:
                send_message(u_id, render_body_text(f"{PEM['ok']} Your {amt} BDT withdrawal request has been paid successfully!"))
            
            lb_update_withdrawal(req_id, "approved" if action == "APPROVE" else "rejected")
            payout_log_withdraw_async(req_id, req_data, "paid" if action == "APPROVE" else "rejected", user_id_clicked)
                
            del pending_withdrawals[req_id]
            save_db()
            _fs_pending_delete(req_id)
        else:
            answer_callback(call["id"], "❌ Request already processed!", show_alert=True)

# ==========================================
# Polling Loop
# ==========================================
def poll_otp_with_status(number_id, num_str, owner_id, api_key):
    headers = {"X-API-Key": api_key}
    for _ in range(150): # 150 * 4 seconds = 10 Minutes Polling
        try:
            res = requests.get(f"{STEX_BASE_URL}/api/v1/numbers/{number_id}/sms", headers=headers, timeout=10)
            data = res.json()
            if data.get("success") and data.get("otp"):
                otp = str(data["otp"])
                msg_text = data.get("message", f"Your code is {otp}")
                
                # 🌟 সম্পূর্ণ মেসেজ থেকে ড্যাশসহ বা বড় OTP খোঁজার ফিক্স
                extracted_otp = extract_otp_code(msg_text)
                if extracted_otp and len(extracted_otp) > len(otp):
                    otp = extracted_otp
                    
                # 🌟 সম্পূর্ণ মেসেজ থেকে সার্ভিস/অ্যাপ চেনার ফিক্স
                app_name = data.get("service", "StexSMS Service")
                detected_app = detect_service(msg_text)
                if detected_app:
                    app_name = detected_app
                
                unique_id = f"POLL_{number_id}_{otp}_{msg_hash(msg_text)}"
                if unique_id not in processed_otps:
                    processed_otps.add(unique_id)
                    
                    char, iso = get_flag_and_code(num_str)
                    app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, otp_template=True)
                    
                    global recent_traffic
                    current_time = time.time()
                    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                    recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num_str, "time": current_time})
                    save_local_db_async()
                    
                    display_num = f"+{num_str}" if not str(num_str).startswith("+") else str(num_str)
                    masked = mask_number(display_num)
                    lang = detect_language(msg_text)
                    
                    _fw_send_otp_async(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num, lang, otp)
                    
                    reward = get_otp_reward_limited(owner_id, app_name, num_str)
                    if reward > 0:
                        credit_otp_reward_fast(owner_id, reward)
                    _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward if reward > 0 else 0, reward > 0, lang=lang, service=app_full_name)
                    _post_otp_tasks_async(owner_id, app_name, num_str, reward if reward > 0 else 0)
                    # 🌟 FIX: more OTPs can come on the same number -> keep polling (no break)
        except: pass
        time.sleep(4)

def stex_console_listener():
    global recent_traffic, bot_settings
    seen_console_hits = set()
    last_auto_update = time.time()
    suppress_fw = True  # first fetch only marks old hits as seen (no spam)
    
    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            if stex_keys:
                api_key = stex_keys[0]
                headers = {"mauthapi": api_key}
                res = requests.get(f"{STEX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()
                
                if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                    current_time = time.time()
                    new_hits = False
                    
                    if len(seen_console_hits) > 5000:
                        seen_console_hits.clear()
                        suppress_fw = True   # re-mark everything currently on the console silently
                    for hit in data["data"]["hits"]:
                        range_str = str(hit.get("range", "")).replace("X", "")
                        if len(range_str) > 9:
                            range_str = range_str[:9]
                        sid = str(hit.get("sid", "Unknown"))
                        msg = str(hit.get("message", ""))
                        hit_time = hit.get("time", current_time * 1000) / 1000.0
                        
                        unique_hit = f"STEX_{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)
                            
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX", 
                                "time": hit_time,
                                "real_range": range_str
                            })
                            new_hits = True
                            if not suppress_fw:
                                enqueue_console_forward("s", range_str, sid, msg)
                            
                    suppress_fw = False
                    if new_hits:
                        recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()
                        
                    # 🌟 Auto ADD and DELETE logic for Stex every 2 minutes
                    if bot_settings.get("stex_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False
                        
                        if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
                        if "search_countries" not in bot_settings: bot_settings["search_countries"] = []
                        
                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        top_srvs = [s for s, c in srv_counts.most_common(6)]
                        
                        for srv in top_srvs:
                            if srv not in bot_settings["stex_services"]:
                                bot_settings["stex_services"][srv] = {}
                                changed = True
                                
                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
                            top_isos = [i for i, c in iso_counts.most_common(3)]
                            
                            for iso in top_isos:
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["stex_services"][srv]:
                                    bot_settings["stex_services"][srv][full_country_name] = []
                                    changed = True
                                    
                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
                                top_rngs = [r for r, c in rng_counts.most_common(2)]
                                
                                for rng in top_rngs:
                                    if rng not in bot_settings["stex_services"][srv][full_country_name]:
                                        bot_settings["stex_services"][srv][full_country_name].append(rng)
                                        changed = True
                                        
                                    country_code = rng[:3]
                                    if country_code not in bot_settings["search_countries"]:
                                        bot_settings["search_countries"].append(country_code)
                                        changed = True

                        services_to_remove = []
                        for srv, countries in list(bot_settings["stex_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= 120)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue
                            
                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= 120)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue
                                
                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 120)
                                    if r_hit < 1: 
                                        ranges_to_remove.append(rng)
                                
                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True
                                    
                            for c in countries_to_remove:
                                del bot_settings["stex_services"][srv][c]
                                changed = True
                                
                        for s in services_to_remove:
                            del bot_settings["stex_services"][s]
                            changed = True
                            
                        if changed:
                            save_db()
                            
        except Exception as e:
            pass
        time.sleep(10)

def voltx_console_listener():
    global recent_traffic, bot_settings
    seen_console_hits = set()
    last_auto_update = time.time()
    suppress_fw = True  # first fetch only marks old hits as seen (no spam)
    
    while True:
        try:
            if not bot_settings.get("voltx_on", True):
                time.sleep(5)
                continue
            voltx_keys = bot_settings.get("voltx_keys", [])
            if voltx_keys:
                api_key = voltx_keys[0]
                headers = {"mauthapi": api_key}
                res = requests.get(f"{VOLTX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()
                
                if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                    current_time = time.time()
                    new_hits = False
                    
                    if len(seen_console_hits) > 5000:
                        seen_console_hits.clear()
                        suppress_fw = True   # re-mark everything currently on the console silently
                    for hit in data["data"]["hits"]:
                        range_str = str(hit.get("range", "")).replace("X", "")
                        if len(range_str) > 9:
                            range_str = range_str[:9] # 9 ডিজিটের বেশি হলে প্রথম 9 ডিজিট নেবে
                        sid = str(hit.get("sid", "Unknown"))
                        msg = str(hit.get("message", ""))
                        hit_time = hit.get("time", current_time * 1000) / 1000.0
                        
                        unique_hit = f"{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)
                            
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX", 
                                "time": hit_time,
                                "real_range": range_str
                            })
                            new_hits = True
                            if not suppress_fw:
                                enqueue_console_forward("v", range_str, sid, msg)
                            
                    suppress_fw = False
                    if new_hits:
                        recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()
                        
                    # 🌟 Auto ADD and DELETE logic every 2 minutes (120 seconds)
                    if bot_settings.get("voltx_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False
                        
                        if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
                        if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []
                        
                        # --- ১. Auto ADD Logic ---
                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        top_srvs = [s for s, c in srv_counts.most_common(6)] # Top 6 Services
                        
                        for srv in top_srvs:
                            if srv not in bot_settings["voltx_services"]:
                                bot_settings["voltx_services"][srv] = {}
                                changed = True
                                
                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
                            top_isos = [i for i, c in iso_counts.most_common(3)] # Top 3 Countries
                            
                            for iso in top_isos:
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["voltx_services"][srv]:
                                    bot_settings["voltx_services"][srv][full_country_name] = []
                                    changed = True
                                    
                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
                                top_rngs = [r for r, c in rng_counts.most_common(2)] # Top 2 Ranges
                                
                                for rng in top_rngs:
                                    if rng not in bot_settings["voltx_services"][srv][full_country_name]:
                                        bot_settings["voltx_services"][srv][full_country_name].append(rng)
                                        changed = True
                                        
                                    # 🌟 শুধুমাত্র ৩ ডিজিট কান্ট্রি কোড অ্যাড করবে
                                    country_code = rng[:3]
                                    if country_code not in bot_settings["voltx_search_countries"]:
                                        bot_settings["voltx_search_countries"].append(country_code)
                                        changed = True

                        # --- ২. Auto DELETE Logic (Only if NO traffic in the LAST 120 SECONDS) ---
                        services_to_remove = []
                        for srv, countries in list(bot_settings["voltx_services"].items()):
                            # চেক করবে গত ১২০ সেকেন্ডে কোনো ট্রাফিক আছে কি না
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= 120)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue
                            
                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= 120)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue
                                
                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 120)
                                    if r_hit < 1: 
                                        ranges_to_remove.append(rng)
                                
                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True
                                    
                            for c in countries_to_remove:
                                del bot_settings["voltx_services"][srv][c]
                                changed = True
                                
                        for s in services_to_remove:
                            del bot_settings["voltx_services"][s]
                            changed = True
                            
                        if changed:
                            save_db()
                            
        except Exception as e:
            pass
        time.sleep(10)

def voltx_sms_listener():
    global processed_otps, recent_traffic, voltx_assigned_numbers
    while True:
        try:
            voltx_keys = bot_settings.get("voltx_keys", [])
            for api_key in voltx_keys:
                try:
                    headers = {"mauthapi": api_key}
                    res = requests.get(f"{VOLTX_BASE_URL}/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        _bk = f"sms_{str(api_key)[-8:]}"
                        _first_pass = _bk not in _otp_baseline_done   # first fetch after bot start = OLD otps -> do not forward
                        _otp_baseline_done.add(_bk)
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id") or f"{otp}_{msg_hash(msg_text)}_{item.get('time') or item.get('created_at') or ''}")
                            
                            app_name = "Voltx Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                                
                            unique_id = f"VOLTX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 20000:
                                    processed_otps.clear(); _otp_baseline_done.clear(); _first_pass = True
                                if _first_pass:
                                    continue
                                count_source_otp("Voltx")
                                print(f"⏱ [OTP-LAG] Voltx num={num} provider_time={item.get('time') or item.get('created_at')} bot_time={time.strftime('%H:%M:%S')}")
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, otp_template=True)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db_async()
                                
                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)
                                
                                _fw_send_otp_async(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num, lang, otp)
                                    
                                owners = find_otp_owners(num)
                                owner_id = owners[0] if owners else None
                                        
                                if owner_id:
                                    reward = get_otp_reward_limited(owner_id, app_name, num)
                                    if reward > 0:
                                        credit_otp_reward_fast(owner_id, reward)
                                    _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward if reward > 0 else 0, reward > 0, lang=lang, service=app_full_name)
                                    _post_otp_tasks_async(owner_id, app_name, num, reward if reward > 0 else 0)
                except: pass
        except: pass
        time.sleep(2)   # আগে 5s ছিল — provider rate-limit দিলে আবার 5 করুন

def global_sms_listener():
    global processed_otps, recent_traffic, stex_assigned_numbers
    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            for api_key in stex_keys:
                try:
                    headers = {"mauthapi": api_key}
                    res = requests.get(f"{STEX_BASE_URL}/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        _bk = f"sms_{str(api_key)[-8:]}"
                        _first_pass = _bk not in _otp_baseline_done   # first fetch after bot start = OLD otps -> do not forward
                        _otp_baseline_done.add(_bk)
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id") or f"{otp}_{msg_hash(msg_text)}_{item.get('time') or item.get('created_at') or ''}")
                            
                            app_name = "Stex Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                                
                            unique_id = f"STEX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 20000:
                                    processed_otps.clear(); _otp_baseline_done.clear(); _first_pass = True
                                if _first_pass:
                                    continue
                                count_source_otp("Stex")
                                print(f"⏱ [OTP-LAG] Stex num={num} provider_time={item.get('time') or item.get('created_at')} bot_time={time.strftime('%H:%M:%S')}")
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, otp_template=True)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db_async()
                                
                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                masked = mask_number(display_num)
                                lang = detect_language(msg_text)
                                
                                _fw_send_otp_async(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num, lang, otp)
                                    
                                owners = find_otp_owners(num)
                                owner_id = owners[0] if owners else None
                                        
                                if owner_id:
                                    reward = get_otp_reward_limited(owner_id, app_name, num)
                                    if reward > 0:
                                        credit_otp_reward_fast(owner_id, reward)
                                    _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward if reward > 0 else 0, reward > 0, lang=lang, service=app_full_name)
                                    _post_otp_tasks_async(owner_id, app_name, num, reward if reward > 0 else 0)
                except: pass
        except: pass
        time.sleep(2)   # আগে 5s ছিল — provider rate-limit দিলে আবার 5 করুন

# ==========================================
# ZENEX NETWORK (Core API V4.0)  — same system as Stex / Voltx
#   auth header : mapikey
#   getnum      : POST {ZENEX_BASE_URL}/v1/getnum              {"range": "4473845XXX", "is_national": false, "remove_plus": false}
#   OTP feed    : GET  {ZENEX_BASE_URL}/v1/numsuccess/info      (poll 3-5s, cache-free, multi-OTP via nid _0,_1..)
#   console feed: GET  {ZENEX_WEB_URL}/api/v1/global-broadcast  (public, 10s cache, poll 5-8s)
# ==========================================
def zenex_range_payload(rng):
    """Our saved ranges are plain digits (e.g. 447384). Zenex wants a masked range like 447384XXX."""
    r = re.sub(r"[^0-9Xx]", "", str(rng or ""))
    base = r.rstrip("xX")
    return f"{base}XXX" if base else ""

def zenex_get_number(query, chat_id=None):
    """Try every saved Zenex key until one gives a number. Returns number string (no '+') or None."""
    rng = zenex_range_payload(query)
    if not rng:
        return None
    for api_key in list(bot_settings.get("zenex_keys", [])):
        try:
            headers = {"mapikey": api_key, "Content-Type": "application/json"}
            res = requests.post(f"{ZENEX_BASE_URL}/v1/getnum",
                                json={"range": rng, "is_national": False, "remove_plus": False},
                                headers=headers, timeout=10)
            resp_data = res.json()
            if chat_id is not None:
                note_getnum_result(chat_id, "ZENEX", rng, resp_data)
            if resp_data.get("meta", {}).get("code") == 200 and isinstance(resp_data.get("data"), dict):
                d = resp_data["data"]
                num_str = str(d.get("full_number") or d.get("number") or "").replace("+", "").strip()
                if num_str:
                    return num_str
        except Exception as e:
            print(f"[ZENEX] getnum error: {e}")
            continue
    return None

ZENEX_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
_zenex_log_last = {}

def _zenex_log(kind, text):
    """Throttled (1/min per kind) log so Zenex problems are visible in the console instead of silently ignored."""
    now = time.time()
    if now - _zenex_log_last.get(kind, 0) < 60:
        return
    _zenex_log_last[kind] = now
    print(f"[ZENEX] {kind}: {text}")

def _zenex_get_json(url, api_key=None, label=""):
    headers = {"User-Agent": ZENEX_UA, "Accept": "application/json"}
    if api_key:
        headers["mapikey"] = api_key
    try:
        res = requests.get(url, headers=headers, timeout=10)
    except Exception as e:
        _zenex_log(label, f"request failed: {e}")
        return None
    try:
        return res.json()
    except Exception:
        _zenex_log(label, f"HTTP {res.status_code} but not JSON: {res.text[:150]!r}")
        return None

def _zenex_time(v, now):
    """Accepts ms or seconds epoch; falls back to now."""
    try:
        t = float(v)
    except Exception:
        return now
    if t > 1e11:
        t /= 1000.0
    return t if t > 1e9 else now

def zenex_sms_listener():
    """Polls /v1/numsuccess/info for every Zenex key and forwards new OTPs (group + owner inbox)."""
    global processed_otps, recent_traffic
    while True:
        try:
            for api_key in list(bot_settings.get("zenex_keys", [])):
                try:
                    resp_data = _zenex_get_json(f"{ZENEX_BASE_URL}/v1/numsuccess/info", api_key, "sms")
                    if not isinstance(resp_data, dict):
                        continue
                    d_ = resp_data.get("data")
                    otps = d_.get("otps") if isinstance(d_, dict) else None
                    code = (resp_data.get("meta") or {}).get("code")
                    if code != 200 or not isinstance(otps, list):
                        _zenex_log("sms", f"unexpected response (key ...{str(api_key)[-6:]}): {str(resp_data)[:200]}")
                        continue
                    _bk = f"zsms_{str(api_key)[-8:]}"
                    _first_pass = _bk not in _otp_baseline_done   # first fetch after bot start = OLD otps -> do not forward
                    _otp_baseline_done.add(_bk)
                    for item in otps:
                        num = str(item.get("number", "")).replace("+", "")
                        msg_text = str(item.get("otp", ""))
                        otp = extract_otp_code(msg_text) or "CODE"
                        nid = str(item.get("nid") or f"{otp}_{msg_hash(msg_text)}_{item.get('created_at') or ''}")

                        app_name = "Zenex Service"
                        detected_app = detect_service(msg_text)
                        if detected_app: app_name = detected_app

                        unique_id = f"ZENEX_{num}_{nid}"

                        if unique_id not in processed_otps and num:
                            processed_otps.add(unique_id)
                            if len(processed_otps) > 20000:
                                processed_otps.clear(); _otp_baseline_done.clear(); _first_pass = True
                            if _first_pass:
                                continue
                            count_source_otp("Zenex")
                            print(f"[ZENEX] new OTP num={num} nid={nid} created_at={item.get('created_at')} -> forwarding")

                            char, iso = get_flag_and_code(num)
                            app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, otp_template=True)
                            current_time = time.time()

                            recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                            recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                            save_local_db_async()

                            display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                            lang = detect_language(msg_text)

                            _fw_send_otp_async(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num, lang, otp)

                            owners = find_otp_owners(num)
                            owner_id = owners[0] if owners else None

                            if owner_id:
                                reward = get_otp_reward_limited(owner_id, app_name, num)
                                if reward > 0:
                                    credit_otp_reward_fast(owner_id, reward)
                                _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward if reward > 0 else 0, reward > 0, lang=lang, service=app_full_name)
                                _post_otp_tasks_async(owner_id, app_name, num, reward if reward > 0 else 0)
                except Exception as e:
                    _zenex_log("sms-error", repr(e))
        except Exception as e:
            _zenex_log("sms-loop", repr(e))
        time.sleep(4)   # Zenex docs: suggested polling 3-5s

def _auto_range_sync(services_key, search_key, current_time, window=120):
    """Same auto ADD / DELETE range logic as Stex & Voltx, for any <panel>_services dict. Returns True if changed."""
    changed = False
    if services_key not in bot_settings: bot_settings[services_key] = {}
    if search_key not in bot_settings: bot_settings[search_key] = []

    srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
    top_srvs = [s for s, c in srv_counts.most_common(6)]

    for srv in top_srvs:
        if srv not in bot_settings[services_key]:
            bot_settings[services_key][srv] = {}
            changed = True
        iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
        top_isos = [i for i, c in iso_counts.most_common(3)]
        for iso in top_isos:
            full_country_name = get_flag_info_html(iso, return_full_name=True).title()
            if full_country_name not in bot_settings[services_key][srv]:
                bot_settings[services_key][srv][full_country_name] = []
                changed = True
            rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
            top_rngs = [r for r, c in rng_counts.most_common(2)]
            for rng in top_rngs:
                if rng not in bot_settings[services_key][srv][full_country_name]:
                    bot_settings[services_key][srv][full_country_name].append(rng)
                    changed = True
                country_code = rng[:3]
                if country_code not in bot_settings[search_key]:
                    bot_settings[search_key].append(country_code)
                    changed = True

    services_to_remove = []
    for srv, countries in list(bot_settings[services_key].items()):
        srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= window)
        if srv_hit < 1:
            services_to_remove.append(srv)
            continue
        countries_to_remove = []
        for country, ranges in list(countries.items()):
            c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= window)
            if c_hit < 1:
                countries_to_remove.append(country)
                continue
            ranges_to_remove = []
            for rng in ranges:
                r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= window)
                if r_hit < 1:
                    ranges_to_remove.append(rng)
            for r in ranges_to_remove:
                ranges.remove(r)
                changed = True
        for c in countries_to_remove:
            del bot_settings[services_key][srv][c]
            changed = True
    for s_ in services_to_remove:
        del bot_settings[services_key][s_]
        changed = True
    return changed

def zenex_pull_active_ranges(api_key, now):
    """/v1/active-ranges (live routing matrix) -> fed into recent_traffic so Auto Range can add them."""
    global recent_traffic
    data = _zenex_get_json(f"{ZENEX_BASE_URL}/v1/active-ranges", api_key, "active-ranges")
    if not isinstance(data, dict):
        return 0
    d_ = data.get("data")
    items = d_.get("active_ranges") if isinstance(d_, dict) else None
    if not isinstance(items, list):
        _zenex_log("active-ranges", f"unexpected response: {str(data)[:200]}")
        return 0
    n = 0
    for it in items:
        rng = re.sub(r"[^0-9]", "", str(it.get("range", "")).replace("X", "").replace("x", ""))[:9]
        svc = str(it.get("service", "")).strip()
        if not rng or not svc:
            continue
        char, iso = get_flag_and_code(rng)
        app_full_name, _ = get_service_info_html(svc, "")
        recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char,
                               "number": f"{rng}XXX", "time": now, "real_range": rng})
        n += 1
    return n

def zenex_console_listener():
    """Zenex global live console -> recent traffic + OTP-group console forward; active-ranges -> Auto Range."""
    global recent_traffic, bot_settings
    seen_console_hits = set()
    last_auto_update = time.time() - 100   # first auto-range run ~20s after start
    suppress_fw = True  # first fetch only marks old hits as seen (no spam)

    while True:
        try:
            keys = bot_settings.get("zenex_keys") or []
            if keys:
                api_key = keys[0]
                current_time = time.time()

                # ---- A) live console feed (SMS text) -> console forward
                data = _zenex_get_json(f"{ZENEX_WEB_URL}/api/v1/global-broadcast", api_key, "console")
                hits = data.get("data") if isinstance(data, dict) else None
                if isinstance(hits, list):
                    _zenex_log("console-ok", f"{len(hits)} hits fetched (fw master={bot_settings.get('console_fw_on', True)}, zenex={console_source_on('z')})")
                    new_hits = False
                    if len(seen_console_hits) > 5000:
                        seen_console_hits.clear()
                        suppress_fw = True
                    for hit in hits:
                        if not isinstance(hit, dict):
                            continue
                        range_str = re.sub(r"[^0-9]", "", str(hit.get("number", "")).replace("X", "").replace("x", ""))[:9]
                        sid = str(hit.get("service", "Unknown"))
                        msg = str(hit.get("otp", ""))
                        hit_time = _zenex_time(hit.get("time"), current_time)

                        unique_hit = f"ZENEX_{hit.get('id') or ''}_{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)
                            recent_traffic.append({
                                "service": app_full_name, "iso": iso, "flag": char,
                                "number": f"{range_str}XXX", "time": hit_time, "real_range": range_str
                            })
                            new_hits = True
                            if not suppress_fw:
                                enqueue_console_forward("z", range_str, sid, msg)
                    suppress_fw = False
                    if new_hits:
                        recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()
                elif data is not None:
                    _zenex_log("console", f"unexpected response: {str(data)[:200]}")

                # ---- B) Auto Range (every 2 min): active-ranges feed + live traffic
                if bot_settings.get("zenex_auto", False) and current_time - last_auto_update > 120:
                    last_auto_update = current_time
                    added = zenex_pull_active_ranges(api_key, current_time)
                    changed = _auto_range_sync("zenex_services", "zenex_search_countries", current_time, window=300)
                    print(f"[ZENEX] auto-range run: active-ranges={added}, changed={changed}")
                    if changed:
                        save_db()
        except Exception as e:
            _zenex_log("console-error", repr(e))
        time.sleep(6)   # Zenex docs: console optimal polling 5-8s

# ==========================================
# IVAS SMS  (ivasms.com REST API v1)  — same system as Stex / Voltx / Zenex
#   auth        : Authorization: Bearer <key>
#   numbers     : GET /numbers   numbers assigned to the account (paged, cached; users get numbers from this pool)
#   OTP feed    : GET /messages  polled every IVAS_POLL_INTERVAL s per key
#   rate limit  : 10 requests / minute / account  -> ONE worker thread per key makes every call (never exceeds it)
# ==========================================
IVAS_BASE_URL = "https://www.ivasms.com/api/v1"
IVAS_POLL_INTERVAL = 7          # seconds between API calls per key (7s = ~8.5 req/min, limit is 10/min)
IVAS_POOL_TTL = 600             # numbers list is refreshed every 10 minutes
IVAS_HOLD_SECONDS = 1800        # a number given to a user is not given to someone else for 30 minutes
IVAS_MAX_POOL_PAGES = 60        # safety cap (100 numbers per page)
IVAS_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

_ivas_state = {}
_ivas_state_lock = threading.Lock()
_ivas_assign_lock = threading.Lock()
_ivas_proc_lock = threading.Lock()
_ivas_log_last = {}
_ivas_workers = {}

def _ivas_log(kind, text):
    """Throttled (1/min per kind) log so IVAS problems are visible in the console instead of silently ignored."""
    now = time.time()
    if now - _ivas_log_last.get(kind, 0) < 60:
        return
    _ivas_log_last[kind] = now
    print(f"[IVAS] {kind}: {text}")

def _ivas_st(key):
    import collections as _col
    with _ivas_state_lock:
        st = _ivas_state.get(key)
        if st is None:
            st = {"pool": [], "pool_ts": 0, "pool_tmp": [], "refreshing": False, "refresh_page": 0,
                  "force": False, "stale": False, "fast": False, "polled_once": False, "last_was_pool": True,
                  "blocked_until": 0, "last_err": "", "last_ok": 0, "refresh_seq": 0,
                  "wake": threading.Event(), "call_times": _col.deque()}
            _ivas_state[key] = st
        return st

def _ivas_get(key, path, params):
    """One API call -> (http_status, json_or_None). On 429 the key is paused for retry_after seconds."""
    st = _ivas_st(key)
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": IVAS_UA}
    try:
        res = requests.get(f"{IVAS_BASE_URL}{path}", params=params, headers=headers, timeout=15)
    except Exception as e:
        st["last_err"] = f"request failed: {e}"
        _ivas_log("request", f"{path} failed: {e}")
        return 0, None
    try:
        data = res.json()
    except Exception:
        data = None
    err = data.get("error") if isinstance(data, dict) else None
    if res.status_code == 429:
        try:
            wait = int((err or {}).get("retry_after") or res.headers.get("Retry-After") or 30)
        except Exception:
            wait = 30
        st["blocked_until"] = time.time() + max(wait, 5) + 1
        st["last_err"] = f"429 rate limit (paused {wait}s)"
        _ivas_log("rate-limit", f"key ...{str(key)[-6:]} {st['last_err']}")
    elif res.status_code != 200 or not (isinstance(data, dict) and data.get("success")):
        code = (err or {}).get("code", "") if isinstance(err, dict) else ""
        st["last_err"] = f"HTTP {res.status_code} {code}".strip()
        _ivas_log("api", f"key ...{str(key)[-6:]} {path}: HTTP {res.status_code} {str(data)[:160]}")
    else:
        st["last_err"] = ""
        st["last_ok"] = time.time()
    return res.status_code, data

def _ivas_budget_wait(st, stop, limit=9):
    """Sliding 60s window: never more than `limit` API calls per minute per key (the IVAS limit is 10)."""
    while not stop.is_set():
        now = time.time()
        ct = st["call_times"]
        while ct and now - ct[0] > 60:
            ct.popleft()
        if len(ct) < limit:
            ct.append(now)
            return True
        stop.wait(max(0.2, ct[0] + 60.05 - now))
    return False

def _ivas_pool_step(key, st):
    """Fetch ONE page of /numbers (called by the key's worker; several steps fill the whole pool)."""
    page = st["refresh_page"] or 1
    code, data = _ivas_get(key, "/numbers", {"per_page": 100, "page": page})
    if code == 200 and isinstance(data, dict) and data.get("success"):
        for it in (data.get("data") or []):
            if not isinstance(it, dict):
                continue
            num = re.sub(r"[^0-9]", "", str(it.get("number", "")))
            if num:
                st["pool_tmp"].append({"number": num, "range_name": str(it.get("range_name", "") or "")})
        try:
            last = int((data.get("pagination") or {}).get("last_page") or 1)
        except Exception:
            last = 1
        if page >= last or page >= IVAS_MAX_POOL_PAGES:
            st["pool"] = st["pool_tmp"]
            st["pool_ts"] = time.time()
            st["pool_tmp"] = []; st["refresh_page"] = 0
            st["refreshing"] = False; st["force"] = False; st["stale"] = False; st["fast"] = False
            st["refresh_seq"] += 1
        else:
            st["refresh_page"] = page + 1
    elif code != 429:
        # failed (401 / 403 / 5xx ...): keep the old pool and retry in ~60s instead of hammering the API
        st["pool_tmp"] = []; st["refresh_page"] = 0
        st["refreshing"] = False; st["force"] = False; st["stale"] = False; st["fast"] = False
        st["pool_ts"] = time.time() - IVAS_POOL_TTL + 60
        st["refresh_seq"] += 1

def _ivas_poll_messages(key, st):
    start = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400))   # yesterday + today (UTC): nothing lost around midnight
    code, data = _ivas_get(key, "/messages", {"per_page": 200, "start_date": start})
    if code != 200 or not isinstance(data, dict) or not isinstance(data.get("data"), list):
        return
    _ivas_handle_messages(key, data["data"])

def _ivas_handle_messages(key, items):
    """Forward new OTPs (group + owner inbox). `items` is newest-first like the API returns."""
    global recent_traffic
    import hashlib
    _bk = f"ivsms_{str(key)[-8:]}"
    first_pass = _bk not in _otp_baseline_done    # first fetch after bot start = OLD otps -> do not forward
    _otp_baseline_done.add(_bk)
    for m in reversed(items):                     # oldest first
        try:
            if not isinstance(m, dict):
                continue
            num = re.sub(r"[^0-9]", "", str(m.get("number", "")))
            msg_text = str(m.get("message", "") or "")
            source = str(m.get("source", "") or "").strip()
            if not num or not msg_text:
                continue
            fp = hashlib.md5((str(m.get("received_at", "")) + str(m.get("number", "")) + source + msg_text).encode("utf-8", "ignore")).hexdigest()
            unique_id = f"IVAS_{fp}"
            with _ivas_proc_lock:
                if unique_id in processed_otps:
                    continue
                processed_otps.add(unique_id)
                if len(processed_otps) > 20000:
                    processed_otps.clear(); _otp_baseline_done.clear(); first_pass = True
            if first_pass:
                continue

            otp = extract_otp_code(msg_text) or "CODE"
            app_name = detect_service(msg_text) or source or "Ivas Service"
            count_source_otp("Ivas")
            print(f"[IVAS] new OTP num={num} source={source} -> forwarding")

            char, iso = get_flag_and_code(num)
            app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, otp_template=True)
            current_time = time.time()

            recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
            recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
            save_local_db_async()

            display_num = f"+{num}" if not str(num).startswith("+") else str(num)
            lang = detect_language(msg_text)

            _fw_send_otp_async(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num, lang, otp)

            owners = find_otp_owners(num)
            owner_id = owners[0] if owners else None
            if owner_id:
                reward = get_otp_reward_limited(owner_id, app_name, num)
                if reward > 0:
                    credit_otp_reward_fast(owner_id, reward)
                _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward if reward > 0 else 0, reward > 0, lang=lang, service=app_full_name)
                _post_otp_tasks_async(owner_id, app_name, num, reward if reward > 0 else 0)
        except Exception as e:
            _ivas_log("msg-error", repr(e))

def ivas_key_worker(key, stop):
    """All API calls of ONE key happen here, paced by a 9-calls-per-minute window (limit is 10).
    Normal: every tick polls /messages (OTP feed); a TTL/stale refresh of the numbers list alternates with it.
    FAST mode (first load, or admin pressed Refresh Pool): pages are fetched back-to-back right away."""
    st = _ivas_st(key)
    while not stop.is_set():
        try:
            now = time.time()
            if now >= st["blocked_until"]:
                if not st["polled_once"]:                 # very first call: take the OTP baseline before anything else
                    st["polled_once"] = True
                    if _ivas_budget_wait(st, stop):
                        _ivas_poll_messages(key, st)
                    continue
                if not st["refreshing"] and (st["force"] or st["stale"] or not st["pool_ts"] or now - st["pool_ts"] > IVAS_POOL_TTL):
                    st["refreshing"] = True; st["refresh_page"] = 1; st["pool_tmp"] = []
                    st["fast"] = bool(st["force"] or not st["pool_ts"])
                if st["refreshing"] and (st["fast"] or not st["last_was_pool"]):
                    st["last_was_pool"] = True
                    if _ivas_budget_wait(st, stop):
                        _ivas_pool_step(key, st)
                else:
                    st["last_was_pool"] = False
                    if _ivas_budget_wait(st, stop):
                        _ivas_poll_messages(key, st)
        except Exception as e:
            _ivas_log("worker", repr(e))
        if st["refreshing"] and st["fast"]:
            stop.wait(min(max(st["blocked_until"] - time.time(), 0.05), 1.0))   # keep going, the window limiter paces us
        else:
            st["wake"].wait(IVAS_POLL_INTERVAL)
            st["wake"].clear()

def ivas_manager():
    """Starts a worker thread for every saved IVAS key (also keys added later) and stops removed ones."""
    while True:
        try:
            keys = [str(k).strip() for k in bot_settings.get("ivas_keys", []) if str(k).strip()]
            for k in keys:
                w = _ivas_workers.get(k)
                if not w or not w[0].is_alive():
                    stop = threading.Event()
                    t = threading.Thread(target=ivas_key_worker, args=(k, stop), daemon=True)
                    _ivas_workers[k] = (t, stop)
                    t.start()
            for k in list(_ivas_workers):
                if k not in keys:
                    _ivas_workers[k][1].set()
                    del _ivas_workers[k]
                    with _ivas_state_lock:
                        _old = _ivas_state.pop(k, None)
                    if _old:
                        _old["wake"].set()
        except Exception as e:
            _ivas_log("manager", repr(e))
        time.sleep(5)

def ivas_refresh_pool_blocking(timeout=45):
    """Admin 'Refresh Pool' / empty-pool picker: ask every key's worker to reload the numbers list NOW (fast mode)
    and WAIT until it is finished, so one button press is enough. Returns True if all keys finished in time."""
    keys = [str(k).strip() for k in bot_settings.get("ivas_keys", []) if str(k).strip()]
    seq0 = {}
    for k in keys:
        st = _ivas_st(k)
        seq0[k] = st["refresh_seq"]
        st["force"] = True
        st["wake"].set()
    deadline = time.time() + timeout
    while time.time() < deadline:
        if all(_ivas_st(k)["refresh_seq"] > seq0[k] for k in keys):
            return True
        time.sleep(0.4)
    return False

def _ivas_is_free(num, now=None):
    now = now or time.time()
    if num not in ivas_assigned_numbers:
        return True
    return now - ivas_assigned_ts.get(num, 0) > IVAS_HOLD_SECONDS

def ivas_get_number(query, chat_id=None):
    """Give the user a free number from the cached IVAS pool. `query` = number prefix (digits, e.g. 25884)
    or a range name (text, e.g. MOZAMBIQUE 2950). The number is reserved for chat_id. Returns number (no '+') or None."""
    q = str(query or "").strip()
    if not q:
        return None
    compact = re.sub(r"[\s+]", "", q)
    is_prefix = compact.isdigit()
    keys = [str(k).strip() for k in bot_settings.get("ivas_keys", []) if str(k).strip()]
    for key in keys:
        st = _ivas_st(key)
        if not st["pool_ts"]:                       # first load of this key not finished yet -> fast-load it and wait
            st["force"] = True
            st["wake"].set()
            for _ in range(90):
                if st["pool_ts"]:
                    break
                time.sleep(0.5)
        pool = st["pool"]
        if is_prefix:
            cands = [n["number"] for n in pool if n["number"].startswith(compact)]
        else:
            ql = q.lower().replace("_", " ")
            cands = [n["number"] for n in pool if ql in n["range_name"].lower().replace("_", " ")]
        now = time.time()
        with _ivas_assign_lock:
            free = [n for n in cands if _ivas_is_free(n, now)]
            if free:
                num = random.choice(free)
                ivas_assigned_numbers[num] = chat_id
                ivas_assigned_ts[num] = now
                return num
        if cands and now - st["pool_ts"] > 60:
            st["stale"] = True                      # everything busy; maybe the list is stale -> refresh in the background (<=1/min)
    return None

def ivas_pool_ranges():
    """Ranges that exist in the IVAS pool(s): [(range_name, number_count, country_name)], sorted by name.
    The country is detected from the numbers of that range (most common wins)."""
    counts = Counter()
    isos = {}
    for k in bot_settings.get("ivas_keys", []):
        for n in _ivas_st(str(k).strip())["pool"]:
            rn = (n.get("range_name") or "").strip()
            if not rn:
                continue
            counts[rn] += 1
            try:
                isos.setdefault(rn, Counter())[get_flag_and_code(n["number"])[1]] += 1
            except Exception:
                pass
    out = []
    for rn in sorted(counts, key=lambda x: x.lower()):
        iso = isos.get(rn, Counter()).most_common(1)[0][0] if isos.get(rn) else ""
        try:
            country = get_flag_info_html(iso, return_full_name=True).title() if iso else ""
        except Exception:
            country = ""
        out.append((rn, counts[rn], country or iso or "Unknown"))
    return out

def ivas_pool_info_text():
    keys = bot_settings.get("ivas_keys", [])
    if not keys:
        return render_body_text("📶 <b>IVAS Numbers Pool</b>\n\nNo API key added yet.")
    now = time.time()
    lines = ["📶 <b>IVAS Numbers Pool</b>\n"]
    for k in keys:
        st = _ivas_st(str(k).strip())
        pool = st["pool"]
        free = sum(1 for n in pool if _ivas_is_free(n["number"], now))
        age = f"{int(now - st['pool_ts'])}s ago" if st["pool_ts"] else "not loaded yet"
        rc = Counter(n["range_name"] for n in pool)
        top = ", ".join(f"{html.escape(r or '-')} ({c})" for r, c in rc.most_common(8))
        err = f"\n⚠️ {html.escape(st['last_err'])}" if st["last_err"] else ""
        lines.append(f"🔑 <code>...{html.escape(str(k)[-6:])}</code>\nNumbers: {len(pool)} | Free: {free} | Updated: {age}\nRanges: {top or '-'}{err}\n")
    return render_body_text("\n".join(lines))


# ==========================================
# UNIVERSAL SMS  (universalp.cc CR API)  — OTP feed, same forwarding system as Stex / Voltx / Zenex / IVAS
#   GET https://universalp.cc/crapi/viewstats?token=TOKEN&records=50
#   returns only YOUR numbers' inbound SMS: {"status":"success","data":[{"dt","num","cli","message","payout"}]}
#   limit: 1 call / 5 s per IP per token  -> one worker thread per token, polled every UNIV_POLL_INTERVAL s
#   NOTE: this API has no "get number" endpoint, so numbers come from the bot's uploaded stock / existing
#   assigned numbers; OTPs for those numbers are matched to their owner through find_otp_owners().
# ==========================================
UNIV_BASE_URL = "https://universalp.cc/crapi/viewstats"
UNIV_POLL_INTERVAL = 6          # seconds (API allows one call every 5 s per IP)
UNIV_RECORDS = 50               # 1..200
_univ_state = {}
_univ_state_lock = threading.Lock()
_univ_proc_lock = threading.Lock()
_univ_log_last = {}
_univ_workers = {}

def _univ_log(kind, text):
    now = time.time()
    if now - _univ_log_last.get(kind, 0) < 60:
        return
    _univ_log_last[kind] = now
    print(f"[UNIVERSAL] {kind}: {text}")

def _univ_st(key):
    with _univ_state_lock:
        st = _univ_state.get(key)
        if st is None:
            st = {"blocked_until": 0, "last_err": "", "last_ok": 0, "wake": threading.Event()}
            _univ_state[key] = st
        return st

def _univ_clean_err(text, key):
    """Never leak the token (it is part of the request URL) into logs / admin messages."""
    return str(text).replace(key, "..." + str(key)[-6:])

def _univ_fetch(key, st):
    try:
        res = requests.get(UNIV_BASE_URL, params={"token": key, "records": UNIV_RECORDS}, timeout=15,
                           headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0"})
    except Exception as e:
        st["last_err"] = "request failed"
        _univ_log("request", _univ_clean_err(repr(e), key)[:200])
        return None
    try:
        data = res.json()
    except Exception:
        st["last_err"] = f"HTTP {res.status_code} (not JSON)"
        _univ_log("api", f"token ...{str(key)[-6:]} HTTP {res.status_code}")
        return None
    if not isinstance(data, dict) or data.get("status") != "success" or not isinstance(data.get("data"), list):
        msg = str((data or {}).get("message", "")) if isinstance(data, dict) else ""
        try:
            wait = int((data or {}).get("retry_after") or 0) if isinstance(data, dict) else 0
        except Exception:
            wait = 0
        if wait:
            st["blocked_until"] = time.time() + wait + 1
            st["last_err"] = f"rate limit (retry {wait}s)"
        else:
            st["last_err"] = msg[:80] or "API error"
        _univ_log("api", f"token ...{str(key)[-6:]}: {msg[:160]}")
        return None
    st["last_err"] = ""
    st["last_ok"] = time.time()
    return data["data"]

def _univ_handle_messages(key, items):
    """Forward new OTPs (group + owner inbox). API returns newest first -> process oldest first."""
    global recent_traffic
    import hashlib
    _bk = f"univ_{str(key)[-8:]}"
    first_pass = _bk not in _otp_baseline_done      # first fetch after bot start = OLD otps -> do not forward
    _otp_baseline_done.add(_bk)
    for m in reversed(items):
        try:
            if not isinstance(m, dict):
                continue
            num = re.sub(r"[^0-9]", "", str(m.get("num", "")))
            msg_text = str(m.get("message", "") or "")
            cli = str(m.get("cli", "") or "").strip()
            if not num or not msg_text:
                continue
            fp = hashlib.md5((str(m.get("dt", "")) + num + cli + msg_text).encode("utf-8", "ignore")).hexdigest()
            unique_id = f"UNIV_{fp}"
            with _univ_proc_lock:
                if unique_id in processed_otps:
                    continue
                processed_otps.add(unique_id)
                if len(processed_otps) > 20000:
                    processed_otps.clear(); _otp_baseline_done.clear(); first_pass = True
            if first_pass:
                continue

            otp = extract_otp_code(msg_text) or "CODE"
            app_name = detect_service(msg_text) or cli or "Universal Service"
            count_source_otp("Universal")
            print(f"[UNIVERSAL] new OTP num={num} cli={cli} -> forwarding")

            char, iso = get_flag_and_code(num)
            app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, otp_template=True)
            current_time = time.time()

            recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
            recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
            save_local_db_async()

            display_num = f"+{num}"
            lang = detect_language(msg_text)

            _fw_send_otp_async(bot_settings.get("fw_groups", []), app_full_name, prem_app_html, char, iso, display_num, lang, otp)

            owners = find_otp_owners(num)
            owner_id = owners[0] if owners else None
            if owner_id:
                reward = get_otp_reward_limited(owner_id, app_name, num)
                if reward > 0:
                    credit_otp_reward_fast(owner_id, reward)
                _user_send_otp(owner_id, char, iso, prem_app_html, display_num, otp, reward if reward > 0 else 0, reward > 0, lang=lang, service=app_full_name)
                _post_otp_tasks_async(owner_id, app_name, num, reward if reward > 0 else 0)
        except Exception as e:
            _univ_log("msg-error", _univ_clean_err(repr(e), key))

def univ_key_worker(key, stop):
    st = _univ_st(key)
    while not stop.is_set():
        try:
            if time.time() >= st["blocked_until"]:
                items = _univ_fetch(key, st)
                if items is not None:
                    _univ_handle_messages(key, items)
        except Exception as e:
            _univ_log("worker", _univ_clean_err(repr(e), key))
        stop.wait(UNIV_POLL_INTERVAL)

def univ_manager():
    """Starts a worker thread for every saved Universal token (also tokens added later) and stops removed ones."""
    while True:
        try:
            keys = [str(k).strip() for k in bot_settings.get("univ_keys", []) if str(k).strip()]
            for k in keys:
                w = _univ_workers.get(k)
                if not w or not w[0].is_alive():
                    stop = threading.Event()
                    t = threading.Thread(target=univ_key_worker, args=(k, stop), daemon=True)
                    _univ_workers[k] = (t, stop)
                    t.start()
            for k in list(_univ_workers):
                if k not in keys:
                    _univ_workers[k][1].set()
                    del _univ_workers[k]
                    with _univ_state_lock:
                        _univ_state.pop(k, None)
        except Exception as e:
            _univ_log("manager", repr(e))
        time.sleep(5)


def main():
    global BOT_USERNAME
    res = api_call("getMe")
    if res.get("ok"): BOT_USERNAME = res["result"]["username"]
    print(f"🤖 Bot is starting... @{BOT_USERNAME}")
    
    threading.Thread(target=panel_monitor_thread, daemon=True).start()
    threading.Thread(target=check_app_emoji_ids, daemon=True).start()
    threading.Thread(target=global_sms_listener, daemon=True).start()
    threading.Thread(target=stex_console_listener, daemon=True).start()
    threading.Thread(target=voltx_sms_listener, daemon=True).start()
    threading.Thread(target=voltx_console_listener, daemon=True).start()
    threading.Thread(target=zenex_sms_listener, daemon=True).start()
    threading.Thread(target=zenex_console_listener, daemon=True).start()
    threading.Thread(target=ivas_manager, daemon=True).start()
    threading.Thread(target=univ_manager, daemon=True).start()
    threading.Thread(target=console_forward_worker, daemon=True).start()
    print("📡 Background APIs & Global SMS Listener Started!")
    
    # 🌟 PRO-LEVEL FAST SYSTEM: 500 Workers Pool
    executor = ThreadPoolExecutor(max_workers=500)
    
    offset = None
    while True:
        try:
            updates = api_call(f"getUpdates?timeout=50&offset={offset}")
            if updates and "result" in updates:
                for update in updates["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update: 
                        executor.submit(handle_message, update["message"])
                    elif "callback_query" in update: 
                        executor.submit(handle_callback, update["callback_query"])
        except Exception as e:
            time.sleep(2)

if __name__ == "__main__":
    main()
