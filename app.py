import os
import sys
import json
import time
import threading
import subprocess
import requests
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

DATA_DIR = os.environ.get("DATA_DIR", ".")
os.makedirs(DATA_DIR, exist_ok=True)
CONFIG_FILE = os.path.join(DATA_DIR, "zen_host.json")
KEEPALIVE_URL = os.environ.get("KEEPALIVE_URL", "")
KEEPALIVE_INTERVAL = int(os.environ.get("KEEPALIVE_INTERVAL", "600"))
BOT_FILE = os.environ.get("BOT_FILE", "zen_runtime.py")

BOT_CODE = r'''
import os
import sys
import json
import time
import random
import threading
import tempfile
import subprocess
import struct
import socket
import base64
import hashlib
import re
import secrets
import string
import uuid as _uuid_mod
import urllib.parse as _urlparse
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor

import requests
import websocket

try:
    threading.stack_size(512 * 1024)
except Exception:
    pass

BOT_TOKEN = os.environ.get("LEWIS_BOT_TOKEN", "").strip()
OWNER_ID = os.environ.get("LEWIS_OWNER_ID", "").strip()
ZEN = os.environ.get("LEWIS_BOT_NAME", "𝐙ᴇɴ").strip() or "𝐙ᴇɴ"
USER_NAME = ZEN
AUTO_ADD_USER_ID = OWNER_ID
OWNER_USERNAME = os.environ.get("LEWIS_OWNER_USERNAME", "iloves3xworkers").strip().lower()

if not BOT_TOKEN:
    print("[!] LEWIS_BOT_TOKEN env var is required.")
    sys.exit(1)
if not OWNER_ID:
    print("[!] LEWIS_OWNER_ID env var is required.")
    sys.exit(1)

TOKENS = [BOT_TOKEN]
PREFIX = "!"
ALT_PREFIX = "•"
USE_PREFIX = {"enabled": True}
LAST_HELP_MSG = {}

CONFIG_FILE = os.environ.get("CONFIG_FILE", "zen_config.json")
SUDO_FILE = "sudo_users.json"
BOT_ACCESS_FILE = "bot_access.json"
OWO_DATA_FILE = "owo_data.json"
OWO_TRIVIA_FILE = "owo_trivia.json"
IMAGE_FILE = "image_slots.json"
AI_ACCESS_FILE = "ai_access.json"
STATS_FILE = "bot_stats.json"
KEEPALIVE_URL = os.environ.get("KEEPALIVE_URL", "").strip()
KEEPALIVE_INTERVAL = int(os.environ.get("KEEPALIVE_INTERVAL", "600"))

AUDIO_1 = os.environ.get("ZEN_AUDIO_1", "https://cdn.discordapp.com/attachments/1573750377046736948/1579848440811102238/nonstop-gali-6.mp3")
AUDIO_2 = os.environ.get("ZEN_AUDIO_2", "https://cdn.discordapp.com/attachments/1573750377046736948/1579848441197101056/non-stop-gali-in-hindi-echo.mp3")

GIF_STOP = "https://klipy.com/gifs/akabane-karma-assassination-classroom"
GIF_FUGA = "https://klipy.com/gifs/kai-parker-fire-ball"
GIF_GAMEOVER = "https://klipy.com/gifs/gameover-1"
GIF_LEAVE = "https://klipy.com/gifs/obito-kamui-2"

AUTO_REACT_TARGETS = {}
VALID_TOKENS = set()
ACTIVE_JOBS = {}
CALL_LOUD = {}
CALL_KEYS = {}
QUEST_STATE = {}
QUEST_RUNNING = {}

STOP_EVENTS = {}
for _f in ["nc","customnc","stylenc","stylenc2","timenc","gcnc","gcnc1","gcnc2","gcnc3","gcnc4","gcnc5",
           "emojinc","textnc","flagnc","moonnc","cloudnc","carnc","animalnc","srvrnc",
           "ncglitch","racenc","randomrename","reverserename","fliprename","cursedrename",
           "spamrename","allnc","fruitnc","smartnc","spam","spam1","spam2","spam3",
           "smallspam","customspam","picspam","longspam","longspam2","longspam3","fancyspam",
           "slide","picchanger","bigspam","heartspam","newsnc","supernc","weathernc","cleanspam",
           "zodiacnc","moodnc","spamnc","breakingnc","wordnc","metrospam","littlenc",
           "freezenc","extraspam","utspam","fuga","fckrnc","fckrspam","largespam","fastspam",
           "lordspam","rhymespam","profanity","copycat","multimention","zalgo","vapor",
           "mtspam","emojiwall","roast","autoreply","trigger","webhook","faketyping",
           "autorps","rolespam","tokenraid","massdm","statusrotator","massspam","gifspam",
           "swipe","destroy","gcpfp","srvrpfp","pfpspam","mtnc","breakingspam","wordspam","fruitspam"]:
    STOP_EVENTS[_f] = {}

_EMOJI_RE = re.compile(
    "["
    "\U0001F1E0-\U0001F1FF"
    "\U0001F300-\U0001F5FF"
    "\U0001F600-\U0001F64F"
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\U00002600-\U000026FF"
    "\U00002700-\U000027BF"
    "\U00002B00-\U00002BFF"
    "\U0001F000-\U0001F0FF"
    "\U0001F100-\U0001F1FF"
    "\U00002190-\U000021FF"
    "\U0000FE00-\U0000FE0F"
    "\U0001F3FB-\U0001F3FF"
    "\U0000200D"
    "]+",
    flags=re.UNICODE,
)
_CUSTOM_EMOJI_RE = re.compile(r"<a?:[A-Za-z0-9_~]+:\d{15,21}>")

def extract_emojis(text):
    if not text:
        return []
    out = []
    for m in _CUSTOM_EMOJI_RE.finditer(text):
        out.append(m.group(0))
    stripped = _CUSTOM_EMOJI_RE.sub("", text or "")
    for m in _EMOJI_RE.finditer(stripped):
        out.append(m.group(0))
    return out

AUTOREPLY_TARGETS = {}
AUTOREACT_EMOJIS = {}
autoreact_users = {}
TRIGGERS = {}
ECHO_TARGETS = {}
SNIPE_CACHE = {}
COPYCAT_TARGETS = {}
TRIGGER_WORDS = {}
START_TIME = time.time()

JITTER_MAX = 0.05
TOKEN_VALIDATION_CACHE = {}
DEAD_TOKENS = set()
TOKEN_RETRY_AFTER = {}
TOKEN_403_COUNT = {}

TOKEN_MAX_RPS = 80
TOKEN_MAX_CONCURRENT = 24
WORKER_MAX_TRIES = 20
BUCKET_SAFETY_MARGIN = 0.02
FANOUT_STAGGER_BATCH = 30
FANOUT_STAGGER_SLEEP = 0.03

GLOBAL_MAX_RPS = 100
GLOBAL_MAX_INFLIGHT = 60
GLOBAL_429_WINDOW = 10.0
GLOBAL_429_PENALTY = 2.5
GLOBAL_RECOVERY_STEP = 0.85
GLOBAL_429_MAX_FREEZE = 8

LOOP_MIN_INTERVAL = 0.003
RENAME_CHANNEL_BUDGET = 40
RENAME_CHANNEL_WINDOW = 60.0
RENAME_FAIL_SLEEP_MIN = 0.04
RENAME_FAIL_SLEEP_MAX = 0.10

FRIEND_REQ_PARALLEL = 10
ACCEPT_REQ_PARALLEL = 12

_CLIENT_UA = "Discord-Android/315100;RNA;Android;14;google sdk_gphone64_x86_64)"
_X_SUPER_PROPS = "eyJvcyI6IkFuZHJvaWQiLCJicm93c2VyIjoiRGlzY29yZCBBbmRyb2lkIiwiZGV2aWNlIjoiZ29vZ2xlIHNka19ncGhvbmU2NF94ODZfNjQiLCJzeXN0ZW1fbG9jYWxlIjoiZW4tVVMiLCJjbGllbnRfdmVyc2lvbiI6IjMxNS4xMCIsInJlbGVhc2VfY2hhbm5lbCI6InN0YWJsZSIsImRldmljZV92ZW5kb3JfaWQiOiJ1bmtub3duIiwiZGVzaWduX2lkIjowLCJjbGllbnRfYnVpbGRfbnVtYmVyIjozMTUxMDAsImNsaWVudF9ldmVudF9zb3VyY2UiOm51bGwsInJlZmVycmVyIjoiIiwicmVmZXJyaW5nX2RvbWFpbiI6IiJ9"

_HTTP_SESSIONS = {}
_HTTP_SESSIONS_LOCK = threading.Lock()

def _get_session(token):
    key = token[:16]
    s = _HTTP_SESSIONS.get(key)
    if s is not None:
        return s
    with _HTTP_SESSIONS_LOCK:
        s = _HTTP_SESSIONS.get(key)
        if s is None:
            s = requests.Session()
            adapter = requests.adapters.HTTPAdapter(pool_connections=64, pool_maxsize=128, max_retries=0, pool_block=False)
            s.mount("https://", adapter)
            s.mount("http://", adapter)
            _HTTP_SESSIONS[key] = s
        return s

def _client_headers(token, json_body=False):
    h = {
        "Authorization": token,
        "User-Agent": _CLIENT_UA,
        "X-Super-Properties": _X_SUPER_PROPS,
        "X-Discord-Locale": "en-US",
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate",
        "X-Debug-Options": "bugReporterEnabled",
    }
    if json_body:
        h["Content-Type"] = "application/json"
    return h

CHANNEL_RETRY_AFTER = {}
CHANNEL_LOCK = threading.Lock()
_GC_CACHE = {}
_GC_CACHE_LOCK = threading.Lock()

current_delay = 0.03
pfp_delay_val = 10
pfp_spam_delay = 0.3
domain_delay_val = 0.05
global_nc_delay = 0.01
PIC_CHANGE_DELAY = 0.3

RATE_LIMIT_BREACHES = {}
LAST_REQUEST_TIME = {}
ALL_BOTS = []
BOT_USER_IDS = set()
BOT_ID_MAP = {}
LIVE_TOKENS = []
_TOKEN_ROTATE_LOCK = threading.Lock()
_TOKEN_ROTATE_IDX = [0]

IMAGE_SLOTS = {}
saved_slots = {}
server_locks = {}

USER_BALANCES = {}
USER_DAILY = {}
USER_LEVELS = {}
USER_XP = {}
USER_ACHIEVEMENTS = {}
GAME_TOURNAMENTS = {}
STORY_DATA = {}
TIC_TAC_TOE_GAMES = {}
KINGDOM_DATA = {}
RPS_GAMES = {}
co_keng_users = set()

SMALLSPAM_RUNNING = {}
SPAM1_RUNNING = {}
SPAM2_RUNNING = {}
SPAM3_RUNNING = {}
MASSSPAM_RUNNING = {}
GIFSPAM_RUNNING = {}
SWIPE_RUNNING = {}
DESTROY_RUNNING = {}
GCPFP_RUNNING = {}
SRVRPFP_RUNNING = {}
PFSPAM_RUNNING = {}
LORDSPAM_RUNNING = {}
RHYMESPAM_RUNNING = {}
LONGSPAM_RUNNING = {}
PROFANITY_RUNNING = {}
GCNC1_RUNNING = {}
MTNC_RUNNING = {}
ALLNC_RUNNING = {}
LEAVEALLGC_RUNNING = {}
STATUS_ROTATOR_RUNNING = {}
JOINALL_RUNNING = {}
TOKENRAID_RUNNING = {}
MULTIMENTION_RUNNING = {}
ZALGOSPAM_RUNNING = {}
VAPORSPAM_RUNNING = {}
MTSPAM_RUNNING = {}
EMOJIWALL_RUNNING = {}
ROAST_RUNNING = {}
AUTOREPLY_RUNNING = {}
ROLESPAM_RUNNING = {}
WEBHOOKSPAM_RUNNING = {}
FAKETYPING_RUNNING = {}
AUTORPS_RUNNING = {}
FROSTY_NCS = ["gcnc", "gcnc2", "gcnc3", "gcnc4", "gcnc5", "emojinc", "textnc", "flagnc", "timenc",
              "moonnc", "cloudnc", "carnc", "animalnc", "srvrnc"]
NC_RUNNING = {n: {} for n in FROSTY_NCS}

ANTIBAN = {
    "enabled": True,
    "session_start": {},
    "msg_counts": {},
    "last_msg_time": {},
    "cooldown_until": {},
    "presence_idx": {},
    "typing_pauses": True,
    "content_entropy": True,
    "warmup_messages": 3,
    "cooldown_every_n": 40,
    "cooldown_duration": (8, 20),
    "presence_rotate_sec": 180,
    "jitter_min": 0.85,
    "jitter_max": 1.35,
    "typing_min": 0.6,
    "typing_max": 2.8,
    "typing_per_char": 0.028,
}
_ANTIBAN_LOCK = threading.Lock()
_PRESENCE_POOL = [
    ("online", f"{ZEN} 𝘹 𝐄ɴɢɪɴᴇ  ★| واسع"),
    ("online", f"{ZEN} 𝘹 𝐄ɴɢɪɴᴇ"),
    ("online", f"{ZEN} 🪽"),
    ("idle", f"{ZEN} 𝘹 𝐄ɴɢɪɴᴇ  ★| واسع"),
    ("dnd", f"{ZEN} 𝘹 𝐄ɴɢɪɴᴇ"),
    ("online", None),
]
TO_BOLD_MAP = {'A':'𝐀','B':'𝐁','C':'𝐂','D':'𝐃','E':'𝐄','F':'𝐅','G':'𝐆','H':'𝐇','I':'𝐈','J':'𝐉','K':'𝐊','L':'𝐋','M':'𝐌','N':'𝐍','O':'𝐎','P':'𝐏','Q':'𝐐','R':'𝐑','S':'𝐒','T':'𝐓','U':'𝐔','V':'𝐕','W':'𝐖','X':'𝐗','Y':'𝐘','Z':'𝐙','a':'𝐚','b':'𝐛','c':'𝐜','d':'𝐝','e':'𝐞','f':'𝐟','g':'𝐠','h':'𝐡','i':'𝐢','j':'𝐣','k':'𝐤','l':'𝐥','m':'𝐦','n':'𝐧','o':'𝐨','p':'𝐩','q':'𝐪','r':'𝐫','s':'𝐬','t':'𝐭','u':'𝐮','v':'𝐯','w':'𝐰','x':'𝐱','y':'𝐲','z':'𝐳','0':'𝟎','1':'𝟏','2':'𝟐','3':'𝟑','4':'𝟒','5':'𝟓','6':'𝟔','7':'𝟕','8':'𝟖','9':'𝟗'}
SMALL_MAP = {'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ','k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'Q','r':'ʀ','s':'ꜱ','t':'ᴛ','u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ','A':'ᴀ','B':'ʙ','C':'ᴄ','D':'ᴅ','E':'ᴇ','F':'ꜰ','G':'ɢ','H':'ʜ','I':'ɪ','J':'ᴊ','K':'ᴋ','L':'ʟ','M':'ᴍ','N':'ɴ','O':'ᴏ','P':'ᴘ','Q':'Q','R':'ʀ','S':'ꜱ','T':'ᴛ','U':'ᴜ','V':'ᴠ','W':'ᴡ','X':'x','Y':'ʏ','Z':'ᴢ'}
GLITCH_MAP = {'a':'α','b':'Ⴆ','c':'ƈ','d':'ԃ','e':'ҽ','f':'ϝ','g':'ɠ','h':'ԋ','i':'ι','j':'ʝ','k':'ƙ','l':'ʅ','m':'ɱ','n':'ɳ','o':'σ','p':'ρ','q':'ϙ','r':'ɾ','s':'ʂ','t':'ƚ','u':'υ','v':'ʋ','w':'ɯ','x':'x','y':'ყ','z':'ȥ','A':'Α','B':'Ⴆ','C':'Ƈ','D':'Ԁ','E':'Ҽ','F':'Ϝ','G':'ԍ','H':'Ҥ','I':'Ⅰ','J':'J','K':'Ƙ','L':'Ⅼ','M':'Ⅿ','N':'ℕ','O':'Ơ','P':'Ƥ','Q':'Ԛ','R':'Ʀ','S':'Տ','T':'Ƭ','U':'Ʋ','V':'Ɣ','W':'Ԝ','X':'X','Y':'Ƴ','Z':'Ȥ'}
ZALGO = ["̖","̗","̘","̙","̜","̝","̞","̟","̠","̤","̥","̦","̩","̪","̫","̬","̭","̮","̯","̰","̱","̲","̳","̹","̺","̻","̼","̽","̾","̿","̀","́","͂","̓","̈́","ͅ","͆","͇","͈","͉","͊","͋","͌","͍","͎","͏","͐","͑","͒","͓","͔","͕","͖","͗","͘","͙","͚","͛","͜","͝","͞","͟","͠","͡","͢","ͣ"]
MONO_MAP = {
    'a':'𝚊','b':'𝚋','c':'𝚌','d':'𝚍','e':'𝚎','f':'𝚏','g':'𝚐','h':'𝚑','i':'𝚒','j':'𝚓','k':'𝚔','l':'𝚕','m':'𝚖','n':'𝚗','o':'𝚘','p':'𝚙','q':'𝚚','r':'𝚛','s':'𝚜','t':'𝚝','u':'𝚞','v':'𝚟','w':'𝚠','x':'𝚡','y':'𝚢','z':'𝚣',
    'A':'𝙰','B':'𝙱','C':'𝙲','D':'𝙳','E':'𝙴','F':'𝙵','G':'𝙶','H':'𝙷','I':'𝙸','J':'𝙹','K':'𝙺','L':'𝙻','M':'𝙼','N':'𝙽','O':'𝙾','P':'𝙿','Q':'𝚀','R':'𝚁','S':'𝚂','T':'𝚃','U':'𝚄','V':'𝚅','W':'𝚆','X':'𝚇','Y':'𝚈','Z':'𝚉',
    '0':'𝟶','1':'𝟷','2':'𝟸','3':'𝟹','4':'𝟺','5':'𝟻','6':'𝟼','7':'𝟽','8':'𝟾','9':'𝟿',
}

def to_bold_math(text):
    return ''.join(TO_BOLD_MAP.get(c, c) for c in text)

def to_small_caps(text):
    return ''.join(SMALL_MAP.get(c, c) for c in text)

def apply_glitch(text):
    return text.translate(str.maketrans(GLITCH_MAP))

def zalgoify(text):
    result = []
    for char in text:
        if char.strip():
            result.append(char + ''.join(random.choice(ZALGO) for _ in range(random.randint(1, 3))))
        else:
            result.append(char)
    return ''.join(result)

def to_zalgo(text):
    return zalgoify(text)

def to_vaporwave(text):
    result = []
    for c in text:
        code = ord(c)
        if 65 <= code <= 90:
            result.append(chr(code + 65248))
        elif 97 <= code <= 122:
            result.append(chr(code - 32 + 65248))
        elif 48 <= code <= 57:
            result.append(chr(code + 65248))
        elif c == ' ':
            result.append('　')
        else:
            result.append(c)
    return ''.join(result)

def to_bubble(text):
    lower = 'ⓐⓑⓒⓓⓔⓕⓖⓗⓘⓙⓚⓛⓜⓝⓞⓟⓠⓡⓢⓣⓤⓥⓦⓧⓨⓩ'
    upper = 'ⒶⒷⒸⒹⒺⒻⒼⒽⒾⒿⓀⓁⓂⓃⓄⓅⓆⓇⓈⓉⓊⓋⓌⓍⓎⓏ'
    digits = '⓪①②③④⑤⑥⑦⑧⑨'
    r = []
    for c in text:
        if 'a' <= c <= 'z': r.append(lower[ord(c) - ord('a')])
        elif 'A' <= c <= 'Z': r.append(upper[ord(c) - ord('A')])
        elif '0' <= c <= '9': r.append(digits[ord(c) - ord('0')])
        else: r.append(c)
    return ''.join(r)

def to_fancy_bold(text):
    r = []
    for c in text:
        code = ord(c)
        if 65 <= code <= 90: r.append(chr(code - 65 + 0x1D5D4))
        elif 97 <= code <= 122: r.append(chr(code - 97 + 0x1D5EE))
        elif 48 <= code <= 57: r.append(chr(code - 48 + 0x1D7EC))
        else: r.append(c)
    return ''.join(r)

BAD_WORDS = ["बेहेनचोद", "मादरचोद", "भोसडीवाला", "गांडू", "लवडे", "चूतिये", "हरामी", "कमीने", "चक्का", "हिजड़ा", "पताका", "भड़वे", "साला", "कुत्ता", "सुअर", "बिल्ली", "रंडी", "कुतिया", "हरामज़ादा", "बदतमीज़", "बेवकूफ", "पागल", "झंडू", "चोर", "डाकू", "लुच्चा", "बदमाश", "शैतान", "भूत", "पिशाच", "काला", "भैंस", "गधा", "ऊंट", "साँप", "मेंढक", "तोता", "मोर", "गिद्ध", "चील", "बाज", "उल्लू", "चमगादड़", "भालू", "शेर", "चीता", "हाथी", "गैंडा", "भेड़िया", "लोमड़ी", "सियार", "नीलगाय", "जंगली", "भिखारी", "निगोडा", "झोला", "कंगाल", "फकीर", "चूद", "पिल", "किलास", "लौंड", "भोसरी", "चमार", "डोम", "बंजारा", "मल्लाह", "ख़ान", "पठान", "मुग़ल", "तरकी", "मुल्ला", "पंडित", "भट्ट", "शर्मा", "वर्मा", "गुप्ता", "अग्रवाल", "जैन", "सिंह", "यादव", "कुमार"]

BREAKING_ABUSES = ["KI MA CUD GYI", "KI BEHEN CUD GYI", "KI MA CHOD DIYA", "KI BEHEN CHOD DIYA", "KI MA RANDI BAN GYI", "KI BEHEN RANDI BAN GYI", "KI MA KA BHOSDA", "KI BEHEN KA BHOSDA", "KI MA HARAMI HAI", "KI BEHEN HARAMI HAI"]

WORDNC_WORDS = ["GULAM", "TATTE", "BHOSDI", "LAND", "GAANDU", "CHUTIYA", "HARAMI", "KAMINE", "RANDI", "BHENCHOD", "MADARCHOD", "LAVDA", "CHAKKA", "KUCH BHI", "BAKCHODI", "PHAT PHAT", "CHAMAR", "DOM"]

GCNC_WORDS = ["भिखारी", "चूद", "पिल", "किलास", "रंडी", "भोसडी", "लवडा", "गांड", "चमार", "डोम", "कंगाल", "झोला", "फकीर", "निगोडा", "हरामी", "लुच्चा", "बदमाश"]

MOON_EMOJIS = ["🌕", "🌖", "🌗", "🌘", "🌑", "🌒", "🌓", "🌔"]
FULL_MOON = ["🌕", "🌝", "🌙", "🌚", "🌛", "🌜"]
STYLENC_SYMBOLS = ["𒐫", "𒐬", "𒐭", "𒐮", "𒐯", "𒐰", "𒐱", "𒐲", "𒐳", "𒐴", "𒐵", "𒐶", "𒐷", "𒐸", "𒐹"]
CUNEIFORM_BLOCK = "𒅒𒈔𒅒𒇫𒄆" * 20
WING_EMOJIS = ["⚡", "🔥", "💀", "👑", "🦅", "🐉", "🌪", "🌈", "✨", "🌟", "💫", "⚔", "🛡", "🏹", "🌀", "🌊"]
HEART_EMOJIS = ["💖", "❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "🤍", "🤎", "💗", "💓", "💕", "💞", "💘"]
NEWS_LOCATIONS = ["Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Ahmedabad", "Pune", "Lucknow", "Jaipur", "Chandigarh", "Bhopal", "Nagpur", "Surat", "Patna"]
NEWS_EVENTS = ["protest over price hike", "flood in low-lying areas", "power grid failure", "major accident on highway", "political rally turns violent", "school bus accident", "terror alert in city", "bank robbery", "building collapse", "communal tensions", "water shortage", "strike by municipal workers", "cyber attack on govt servers", "celebrity visit", "international summit"]
WEATHER_LOCATIONS = ["Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata", "Hyderabad", "Ahmedabad", "Pune", "Lucknow", "Jaipur", "Chandigarh", "Bhopal", "Nagpur", "Surat", "Patna", "London", "Tokyo", "Dubai", "Sydney", "New York", "Paris", "Berlin"]
WEATHER_CONDITIONS = [("☀️ Sunny", 20, 45), ("🌧️ Rainy", 5, 25), ("⛅ Cloudy", 10, 30), ("❄️ Snowy", -10, 5), ("🌪️ Stormy", 15, 35), ("🌤️ Partly Cloudy", 15, 35), ("🌦️ Light Rain", 10, 28), ("🌥️ Overcast", 12, 30)]
ZODIAC_SIGNS = [("♈ Aries", "bold & energetic"), ("♉ Taurus", "patient & reliable"), ("♊ Gemini", "curious & adaptable"), ("♋ Cancer", "emotional & protective"), ("♌ Leo", "confident & generous"), ("♍ Virgo", "analytical & kind"), ("♎ Libra", "balanced & charming"), ("♏ Scorpio", "intense & mysterious"), ("♐ Sagittarius", "adventurous & optimistic"), ("♑ Capricorn", "disciplined & ambitious"), ("♒ Aquarius", "innovative & humanitarian"), ("♓ Pisces", "artistic & empathetic")]
MOODS = [("😊 Happy", "joyful vibes"), ("😢 Sad", "need a hug"), ("😡 Angry", "watch out"), ("🤪 Crazy", "wild energy"), ("🥳 Party", "celebrate mode"), ("😴 Sleepy", "take a nap"), ("🤔 Thinking", "deep thoughts"), ("😎 Cool", "chill mode"), ("😂 Laughing", "funny moments"), ("😍 Love", "crushing hard"), ("😱 Scared", "spooked"), ("🥺 Pleading", "begging for mercy")]
VEHICLE_EMOJIS = ["🚗", "🚕", "🚙", "🚌", "🚎", "🏎️", "🚓", "🚑", "🚒", "🚐", "🚚", "🚛", "🚜", "🏍️", "🛵", "🚲", "🚨", "🚔", "🚍", "🚘", "🚖", "🚡", "🚠", "🚟", "🚃", "🚋", "🚞", "🚝", "🚄", "🚅", "🚈", "🚂", "✈️", "🚀", "🛸", "🚁", "🛶", "⛵", "🚤", "🛥️", "🛳️", "⛴️", "🚢"]
LODA_VARIANTS = ["𝐋𝚘𝐃ᴀ", "𝐁ʜ𝐎ꜱ𝐃ᴀ", "𝐋ᴜ𝐍ᴅ", "𝐂ʜ𝐔ᴛ"]
FACE_EMOJIS = ["😀","😁","😂","🤣","😃","😄","😅","😆","😉","😊","😋","😎","😍","🥰","😘","😗","😙","😚","🥲","😜","🤪","😝","🤑","🤗","🤭","🤫","🤔","🤐","🤨","😐","😑","😶","😏","😒","🙄","😬","🤥","😌","😔","😪","🤤","😴","😷","🤒","🤕","🤢","🤮","🥴","😵","🤯","🤠","🥳","🥸","😎","🤓","🧐","😕","😟","🙁","☹️","😮","😯","😲","😳","🥺","😦","😧","😨","😰","😥","😢","😭","😱","😖","😣","😞","😓","😩","😫","🥱","😤","😡","😠","🤬","😈","👿","💀","☠️","👻","👽","👾","🤖","💩","😺","😸","😹","😻","😼","😽","🙀","😿","😾"]
LITTLENC_ABUSES = ["𝐒ʟ𝐔ᴛ", "𝐅ᴀ𝐓ʜ𝐄ʀ𝐋ᴇ𝐒ꜱ", "ꪑᴀ𝐃ᴀ𝐑ᴄ𝐇⭕ᴅ", "𝐖ʜ⭕𝐑ᴇ", "𝐌ᴀᴅ𝐑ᴄ𝐇⭕ᴅ"]
CURSE_WORDS = ["Bhenchod", "Bhikarchod", "Betichod", "Dadichod", "Madarchod"]
LONGSPAM2_TEMPLATE = "# 🎞️ {target} 𝐓ᴇʀᴇ 𝐊ʜᴀɴ𝐃ᴀɴ 𝐊ᴇ 𝐂ʜᴜ𝐓 ᴋᴀ 𝐂ᴏʟ𝐋ᴇᴄ𝐓ɪᴏɴ 𝐃ɪᴋʜ𝐀ᴜ {cursed} 💗🗞️"
LONGSPAM3_TEMPLATE = "# ᯓᡣ𐭩 𝐍ᴀᴅɪ 𝐊ɪɴᴀʀᴇ 𝐒ᴀɴᴘ 🐍𝐇ᴀɪ {target} 𝐊ɪ 𝐌ᴀ 𝐂ᴏᴅɴᴀ 𝐏ᴀᴀᴘ 𝐇ᴀɪ ᯓᡣ𐭩"
FREEZENC_ABUSES = ["𝐒ʟᴜᴛ🤡", "𝐃❗ᴄᴋ 𝐒ᴜᴄᴋᴇʀ🤢", "𝐅ᴀᴛʜᴇʀʟᴇss🥶", "𝐑ᴇᴛᴀʀᴅ🤮", "𝐌⭕ʀ⭕ɴ💩", "𝐁❗ᴛᴄʜ🥵"]
EXTRASPAM_WORDS = ["𝐀ʙᴇ 𝐎ʏᴇ 𝐓ᴇʀɪ 𝐉ɢʜᴀ 𝐓ʀᴀɪɴ 𝐌ᴇ 𝐓ᴀʟɪ 𝐓ʜᴏᴋɴᴇ 𝐊ɪ 𝐇ᴀɪ 𝐃ᴄ 𝐏ᴇ 𝐁ᴀᴀᴘ 𝐒ᴇ 𝐅ʏᴛ 𝐊ʀɴᴇ 𝐊ɪ 𝐍ɪ 😂👑🤣", "𝐂ᴜ𝐝 𝐂ᴜ𝐝 𝐊ᴇ 𝐌ᴀʀ 𝐆ʏᴀ 𝐊ʏ 𝐀ᴘɴɪ 𝐌ᴀᴀ 𝐊ɪ 𝐓ʀᴀʜ 🤣💋🎀", "𝐂ʜᴀʟ 𝐁ᴇ 𝐀ᴀɢᴇ 𝐁ᴀᴅʜ 𝐏ᴇsᴇ 𝐍ɪ 𝐇ᴇ 𝐀ʙ 🤢😴"]
FREEZE_BLOCK = "𓆩⃟" * 60
UTSPAM_TEMPLATE = ("ᴄʜ⭕ᴅ 𝐊ᴇ 𝐋ᴀᴅᴋᴇ 𝐁ᴀɴᴀᴜ 𝐓ᴜᴊʜᴇ 𝐒ᴘ△ᴍᴍᴇʀ 🤢🔥₊ ⊹ . ݁˖ . ݁𓂃. ݁₊ ⊹ . ݁˖ . ⊹ . ݁˖ . ݁𓂃『 {target}  』𝐎ʏᴇ 𝐌ᴀᴅᴀʀᴄʜ⭕ᴅ 𝐊ᴇ 𝐋ᴀᴅᴋᴇ 𝐁ᴀɴᴀᴜ 𝐓ᴜᴊʜᴇ 𝐒ᴘ△ᴍᴍᴇʀ 🤢🔥")
FUGA_WORDS = ["{target} bald penguin", "{target} unemployed", "{target} live in hell cuz that is where u belong", "{target} has 0 rizz", "{target} is a walking L", "{target} got no bitches", "{target}'s existence is a mistake", "{target} is the final boss of cringe", "{target} eats glue", "{target} failed life", "{target} is a bot", "{target} is the reason why shampoo has instructions", "{target} got negative aura", "{target} is a fraud", "{target} is the side character in his own story", "{target} is a clown 🤡"]
LEFT_WING = "𓆩"
RIGHT_WING = "𓆪"
NC_LIST = ["𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🌵᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍈᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->ᥬ🌶️᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🥭᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍆᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍌᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->ᥬ🥒᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍓᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🌽᭄", "𝐇𝐀𝐓𝐄𝐑𝐒  𝑻𝑴𝑲𝑪 𝑴𝑬𝑰-->-ᥬ🍇᭄"]
FRUIT_EMOJIS_NC = ["🍎", "🍏", "🍊", "🍋", "🍌", "🍉", "🍇", "🍓", "🍑", "🍒", "🍍", "🥝", "🍈", "🍐", "🥭", "🫐", "🥥", "🍅", "🫒", "🥑"]
SPAM2_SYMBOLS = ["🇦🇨", "🇦🇩", "🇦🇪", "🇦🇫", "🇦🇬", "🇦🇮", "🇦🇱", "🇦🇲", "🇦🇴", "🇦🇶", "🇦🇷", "🇦🇸", "🇦🇹", "🇦🇺", "🇦🇼", "🇧🇱", "🏴‍☠️", "🇧🇻", "🇯🇵", "🇨🇦", "🇱🇷", "🇧🇳", "🇵🇰", "🇰🇷", "🇬🇧"]
FRUIT_EMOJIS = ["🤘", "🍎", "🍏", "🍊", "🍋", "🍌", "🍉", "🍇", "🍓", "🍑", "🍒", "🍍", "🥝", "🍈", "🍐", "🥭"]
SUPERNC_SYMBOLS = "𒐫" * 42
REPLY_TEXTS = ["𝐖ᴏ ʙʜɪ ᴋʏᴀ ᴅɪɴ ᴛʜᴇ ᴊᴀʙ ᴛʀʏ ᴍᴀᴀ ᴍᴜᴊʜᴇ 𝐀ᴘɴᴀ 𝐂ʜᴜ𝐓 𝐃ᴇᴛɪ ᴛʜɪ ʏᴀᴀʀ 💔🥀👌🏻", "𝐀ᴡᴀᴢ 𝐍ɪᴄʜᴇ 𝐆ᴜʟᴀᴀᴍ 👇🏻", "𝐓ʀʏ 𝐌ᴀᴀ ɴᴇ 𝐂ʜᴜᴅɴᴇ 𝐌ᴀɪ ɢᴏʟᴅ 𝐌ᴇᴅᴀʟ 𝐉ᴇᴇᴛᴀ ᴇʏ 𝐃ᴏꜱᴛ 🤩👑", "𝐓ᴇʀɪ 𝐌ᴀᴀ ᴋɪ 𝐂ʜᴜ𝐓 𝐌ᴇ 𝐌ᴇʀᴀ 𝐋ᴜɴᴅ 🖕🏻😈"]
CAT_EMOJIS = ["🐱", "😺", "😸", "😹", "😻", "😼", "😽", "🙀", "😿", "😾"]
SWIPE_TEXTS = ["YOUR MOM LOOKS SO DAMMMN SEXY 💀🥀", "I Like To Fuck You Sis+Mom Together Mix 🌚🥀", "You Retard fucking Bitch 💀", "Faggot MF 💀🥀", "Pussy Kid I'll Make Your Pussy More deeper 🌚🥀", "Sybau Bitch 💀🌚", "Stfu or else I'll Make your mom My Baby 🥀"]
SPAM2_LINES = ["TERI MAA KA BUR PHAD DUNGA HAHHAHA", "RANDY KE BACHE SALLE", "CHUD GAYE HO SAB", "𝐙ᴇɴ IS HERE", "BHAGO SALLO"]
MASSSPAM_LINES = ["I will put motorcyle inside your mom pussy", "get a life kiddo", "Faggot", "I will cum inside your mom", "I will fuck your mom at 4am", "messing with dad? awww noo", "you deserve a cumshot baby", "yo shitty face", "yo mom getting fucked so bad", "You look like frog", "kidd yk this is how i got yo mom", "Get fucked bitch", "sybauu kidddd", "get the fuck off", "ride on my dick i enjoy it a lot", "enough ? now get of my dick", "Stfu nigger", "I fucked your mom bitch", "bullshits", "Nigga", "Bitch shut your nasty ass up", "Stay down bitch", "dickhead suck my cock"]
GIF_SPAM_LINKS = ["https://tenor.com/view/idleglance-amv-anime-edit-bleach-ichigo-gif-26343607", "https://tenor.com/view/cartenon-temple-sung-jin-woo-solo-leveling-god-smile-gif-88420222071333923", "https://tenor.com/view/sungjinwoo-sung-jin-woo-aura-solo-leveling-solo-leveling-season-2-gif-16949607708403842969", "https://tenor.com/view/mui-goku-manga-aura-gif-27646920", "https://tenor.com/view/mob-psycho-season3-mob-psycho-shigeo-shigeo-kageyama-mob-gif-26873452"]
DESTROY_ROASTS = ["Faggot Ranned away", "Nigger Get Your Fuck Bitch ass Up", "you shitty bitch", "Fuck up Niggr", "You're done retard bitch"]
LORD_LINES = ["『 {text} 』էҽɾì ցąąղժ ʍąɾցվì ҍհąցʝą 🦋⃟💗᪲᪲᪲\n" * 20 + "\n❕ Ͳհҽ ㄥ口尺ｄ 𝐙ᴇɴ  ❕",
              "『 {text} 』Ͳҽɾì çհմէ քҽ ƒąէէҽ ʍąąɾմ 🖤⃝🪐\n" * 20 + "\n❕   Ͳհҽ ㄥ口尺ｄ 𝐙ᴇɴ  ❕",
              "『 {text} 』 ҍąąք ҍօӀ çհօɾժ ժմղցą  🗽⃢⃢🗿\n" * 20 + "\n❕    Ͳհҽ ㄥ口尺ｄ 𝐙ᴇɴ   ❕"]
RHYME_LINES = ["╰── {text} ──╮ σԋ ɱҽɾι ɾαααɳι ɾααɳι  🖤⃝🦋𓍯𓂃𓏧♡🫵🏻🫶🏻  ɳιƙααʅυ ƚҽɾҽ ƈԋυƚ ƙα ρααɳι ִֶָ. ..𓂃 ࣪ ִֶָ🌊་༘࿐\n" * 18,
               "「{text}」ҟҍհì էմʍհҽ քҽӀմ ղհì ҽʂą ҟօì ժìղ ղąհì ₊˚ʚ💋₊. ąմɾ էմʍ ąąէҽ հì ʍҽɾą Ӏմղժ ղąհ ҟհąժą հօ ҽʂą ʍմʍҟҽҽղ ղհì  🫴 💔\n" * 18]
LONG_LINES = ["[ {text} ] çհմժ ցվą メ 😺 メ\n" * 70,
              "[ {text} ]  ƒąէì çհմʍէ  メ 😿 メ\n" * 70,
              "[ {text} ]  ʂąʂէì ɾʍժ  メ 😾  メ\n" * 70,
              "[ {text} ]  ղҽացҽղ  メ 😸   メ\n" * 70,
              "[ {text} ]  ʍժɾçհժ քìӀӀҽ  メ 🙀    メ\n" * 50]
PROFANITY_LINES = ["[ @user ]  ҍմէէ հҽąժ\n[ @user ]  ʝҽɾҟ\n[ @user ]  ցօօƒҍąӀӀ\n[ @user ]  ʍօɾօղ\n[ @user ]  ɠօ ɮʀąìղ\n[ @user ]  քíɖíօէ\n[ @user ]  ʂէմքíɖ\n[ @user ]  ժìɾէɮąɠ\n[ @user ]  ąʂʂհąէ\n[ @user ]  ɮąʂէąɾժ\n[ @user ]  ƒìɾҽէɾմçƙ",
                   "[ @user ]  ąʂʂհօӀҽ\n[ @user ]  ժìçƙհҽąժ\n[ @user ]  ɱօɾօղ\n[ @user ]  íɖíօէ\n[ @user ]  ʍօɾօղíç\n[ @user ]  ɠօօƒ\n[ @user ]  ҍմʍҍӀҽƒմçƙ\n[ @user ]  ʂíʍք\n[ @user ]  քɾíçƙ\n[ @user ]  ժօօƒմʂ\n[ @user ]  ąʂʂ\n[ @user ]  ҍąʂէąɾժ\n[ @user ]  ɮìէçհ\n[ @user ]  ժąʍղ\n[ @user ]  ƒմçƙҽɾ"]
def _ab_state(token):
    with _ANTIBAN_LOCK:
        if token not in ANTIBAN["session_start"]:
            ANTIBAN["session_start"][token] = time.time()
        if token not in ANTIBAN["msg_counts"]:
            ANTIBAN["msg_counts"][token] = 0
        if token not in ANTIBAN["last_msg_time"]:
            ANTIBAN["last_msg_time"][token] = 0.0
        if token not in ANTIBAN["cooldown_until"]:
            ANTIBAN["cooldown_until"][token] = 0.0
        if token not in ANTIBAN["presence_idx"]:
            ANTIBAN["presence_idx"][token] = random.randint(0, len(_PRESENCE_POOL) - 1)
        return (ANTIBAN["session_start"][token], ANTIBAN["msg_counts"][token],
                ANTIBAN["last_msg_time"][token], ANTIBAN["cooldown_until"][token],
                ANTIBAN["presence_idx"][token])

def ab_jitter(base):
    if not ANTIBAN["enabled"]: return base
    return base * random.uniform(ANTIBAN["jitter_min"], ANTIBAN["jitter_max"])

def ab_sleep_jitter(base):
    time.sleep(ab_jitter(base) + random.uniform(0, 0.012))

def ab_typing_pause(token, text_len=40):
    if not ANTIBAN["enabled"] or not ANTIBAN["typing_pauses"]: return
    base = random.uniform(ANTIBAN["typing_min"], ANTIBAN["typing_max"])
    base += text_len * ANTIBAN["typing_per_char"]
    time.sleep(base + random.uniform(0, 0.4))

def ab_record_send(token):
    if not ANTIBAN["enabled"]: return
    with _ANTIBAN_LOCK:
        ANTIBAN["msg_counts"][token] = ANTIBAN["msg_counts"].get(token, 0) + 1
        ANTIBAN["last_msg_time"][token] = time.time()
        n = ANTIBAN["msg_counts"][token]
        if n > 0 and n % ANTIBAN["cooldown_every_n"] == 0:
            cd = random.uniform(*ANTIBAN["cooldown_duration"])
            ANTIBAN["cooldown_until"][token] = time.time() + cd
            print(f"[ANTIBAN] {token[:10]} cooldown {cd:.1f}s after {n} msgs", flush=True)

def ab_cooldown_check(token):
    if not ANTIBAN["enabled"]: return
    with _ANTIBAN_LOCK:
        until = ANTIBAN["cooldown_until"].get(token, 0.0)
    wait = until - time.time()
    if wait > 0:
        time.sleep(wait)

def ab_entropy(text):
    if not ANTIBAN["enabled"] or not ANTIBAN["content_entropy"]: return text
    if not text: return text
    tail = random.choice([" ", "  ", "   ", "\u200b", "\u200c", ""])
    if random.random() < 0.08:
        tail = "\u200b" + random.choice(["", " "])
    return text + tail

def ab_presence_rotate(bot):
    if not ANTIBAN["enabled"]: return
    if not bot or not bot.ws: return
    idx = ANTIBAN["presence_idx"].get(bot.token, 0)
    idx = (idx + random.randint(1, 2)) % len(_PRESENCE_POOL)
    ANTIBAN["presence_idx"][bot.token] = idx
    status, activity = _PRESENCE_POOL[idx]
    payload = {"op": 3, "d": {"since": 0, "activities": [], "status": status, "afk": False}}
    if activity:
        payload["d"]["activities"].append({"name": activity, "type": 0})
    try:
        bot.ws.send(json.dumps(payload))
    except Exception: pass

def ab_presence_rotator_loop():
    while True:
        if ANTIBAN["enabled"]:
            for b in list(ALL_BOTS):
                try: ab_presence_rotate(b)
                except Exception: pass
        time.sleep(ANTIBAN["presence_rotate_sec"] + random.uniform(-20, 20))

def ab_delete_delay():
    if not ANTIBAN["enabled"]: return 2.0
    return random.uniform(1.4, 4.8)

class TokenPacer:
    def __init__(self, max_rps):
        self.base_interval = 1.0 / max(1, max_rps)
        self._lock = threading.Lock()
        self._next_slot = 0.0
        self._frozen_until = 0.0
        self._speed_factor = 1.0
        self._consec_429 = 0
        self._last_429 = 0.0

    def _interval(self):
        return self.base_interval * self._speed_factor

    def frozen(self):
        return self._frozen_until > time.time()

    def wait(self):
        while True:
            with self._lock:
                now = time.time()
                if self._frozen_until > now:
                    sleep_for = min(self._frozen_until - now, 0.5)
                else:
                    if self._next_slot < now:
                        self._next_slot = now
                    sleep_for = self._next_slot - now
                    if sleep_for <= 0:
                        self._next_slot = now + self._interval() * random.uniform(0.85, 1.20)
                        return
                    sleep_for = min(sleep_for, 0.5)
            time.sleep(sleep_for)

    def freeze(self, seconds):
        with self._lock:
            self._frozen_until = max(self._frozen_until, time.time() + seconds)

    def on_429(self, is_global=False):
        with self._lock:
            self._consec_429 += 1
            self._last_429 = time.time()
            mul = 2.0 if is_global else 1.25
            self._speed_factor = min(self._speed_factor * mul, 8.0)

    def on_success(self):
        with self._lock:
            now = time.time()
            if now - self._last_429 > 8.0 and self._speed_factor > 1.0:
                self._speed_factor = max(1.0, self._speed_factor * 0.90)
                if self._speed_factor <= 1.01:
                    self._speed_factor = 1.0
                    self._consec_429 = 0

_PACERS = {}
_PACER_LOCK = threading.Lock()

def get_pacer(tok):
    key = tok[:10]
    p = _PACERS.get(key)
    if p is not None:
        return p
    with _PACER_LOCK:
        p = _PACERS.get(key)
        if p is None:
            p = TokenPacer(TOKEN_MAX_RPS)
            _PACERS[key] = p
        return p

_SEMS = {}
_SEM_LOCK = threading.Lock()

def get_token_sem(tok):
    key = tok[:10]
    s = _SEMS.get(key)
    if s is not None:
        return s
    with _SEM_LOCK:
        s = _SEMS.get(key)
        if s is None:
            s = threading.Semaphore(TOKEN_MAX_CONCURRENT)
            _SEMS[key] = s
        return s

class GlobalRateGate:
    def __init__(self, base_rps, max_inflight):
        self.base_rps = float(base_rps)
        self.current_rps = float(base_rps)
        self._next_slot = 0.0
        self._lock = threading.Lock()
        self._sem = threading.Semaphore(max_inflight)
        self._last_429 = 0.0
        self._consec_429 = 0

    def acquire(self):
        self._sem.acquire()
        while True:
            with self._lock:
                now = time.time()
                if self._next_slot < now:
                    self._next_slot = now
                wait = self._next_slot - now
                if wait <= 0:
                    interval = 1.0 / max(1.0, self.current_rps)
                    self._next_slot = now + interval * random.uniform(0.85, 1.15)
                    return
                wait = min(wait, 0.5)
            time.sleep(wait)

    def release(self):
        try:
            self._sem.release()
        except ValueError:
            pass

    def on_429(self, global_scope=False):
        with self._lock:
            self._last_429 = time.time()
            self._consec_429 += 1
            mul = GLOBAL_429_PENALTY if global_scope else 1.15
            self.current_rps = max(3.0, self.current_rps / mul)

    def on_success(self):
        with self._lock:
            now = time.time()
            if now - self._last_429 > GLOBAL_429_WINDOW and self.current_rps < self.base_rps:
                self.current_rps = min(self.base_rps, self.current_rps / GLOBAL_RECOVERY_STEP)
                if self.current_rps >= self.base_rps * 0.98:
                    self.current_rps = self.base_rps
                    self._consec_429 = 0

_GLOBAL_GATE = GlobalRateGate(GLOBAL_MAX_RPS, GLOBAL_MAX_INFLIGHT)

_RENAME_CHANNEL_LOCK = threading.Lock()
_RENAME_CHANNEL_LOG = {}

def rename_channel_budget_ok(g_id):
    with _RENAME_CHANNEL_LOCK:
        now = time.time()
        hist = _RENAME_CHANNEL_LOG.get(g_id, [])
        hist = [t for t in hist if now - t < RENAME_CHANNEL_WINDOW]
        if len(hist) >= RENAME_CHANNEL_BUDGET:
            _RENAME_CHANNEL_LOG[g_id] = hist
            return False
        hist.append(now)
        _RENAME_CHANNEL_LOG[g_id] = hist
        return True

_ROUTE_ID_RE = re.compile(r"\d{15,21}")
_MAJOR_ID_RE = re.compile(r"/(?:channels|guilds|webhooks)/(\d{15,21})")

def _route_key(method, url):
    path = url.split("discord.com", 1)[-1]
    path = path.split("?", 1)[0]
    return f"{method}:{_ROUTE_ID_RE.sub(':id', path)}"

def _major_id(url):
    m = _MAJOR_ID_RE.search(url)
    return m.group(1) if m else "_"

class Bucket:
    __slots__ = ("lock", "remaining", "reset_at", "limit", "consec_429", "last_429", "frozen_until")
    def __init__(self):
        self.lock = threading.Lock()
        self.remaining = 1
        self.reset_at = 0.0
        self.limit = 1
        self.consec_429 = 0
        self.last_429 = 0.0
        self.frozen_until = 0.0

    def try_consume(self):
        with self.lock:
            now = time.time()
            if now < self.frozen_until:
                return self.frozen_until - now
            if now >= self.reset_at:
                self.remaining = max(0, self.limit - 1)
                return 0.0
            if self.remaining > 0:
                self.remaining -= 1
                return 0.0
            return self.reset_at - now

    def update_headers(self, headers):
        with self.lock:
            try:
                rem = headers.get("X-RateLimit-Remaining")
                if rem is not None:
                    self.remaining = int(rem)
                lim = headers.get("X-RateLimit-Limit")
                if lim is not None:
                    self.limit = max(1, int(lim))
                reset = headers.get("X-RateLimit-Reset-After")
                if reset is not None:
                    self.reset_at = time.time() + float(reset)
            except (ValueError, TypeError):
                pass

    def on_429(self, retry_after):
        with self.lock:
            self.consec_429 += 1
            self.last_429 = time.time()
            self.remaining = 0
            self.reset_at = time.time() + retry_after + BUCKET_SAFETY_MARGIN
            self.frozen_until = self.reset_at + min(0.15 * (self.consec_429 - 1), 1.0)

    def on_success(self):
        with self.lock:
            if time.time() - self.last_429 > 10.0:
                self.consec_429 = 0

_BUCKETS = {}
_BUCKETS_LOCK = threading.Lock()

def _bucket_for(token, method, url):
    key = (token[:16], _route_key(method, url), _major_id(url))
    b = _BUCKETS.get(key)
    if b is not None:
        return b
    with _BUCKETS_LOCK:
        b = _BUCKETS.get(key)
        if b is None:
            b = Bucket()
            _BUCKETS[key] = b
        return b

def _parse_retry_after(r):
    body_ra = 0.0
    try:
        body = r.json()
        body_ra = float(body.get("retry_after", 0) or 0)
    except Exception:
        pass
    hdr_ra = 0.0
    try:
        hdr_ra = float(r.headers.get("Retry-After", 0) or 0)
    except (ValueError, TypeError):
        pass
    return max(body_ra, hdr_ra)

def _fire_request(method, url, tok, fast_path=False, **kwargs):
    if not tok or tok in DEAD_TOKENS:
        return None
    ab_cooldown_check(tok)
    pacer = get_pacer(tok)
    sem = get_token_sem(tok)
    if not fast_path:
        bucket = _bucket_for(tok, method, url)
        wait = bucket.try_consume()
        if wait > 0:
            time.sleep(min(wait, 5.0) + random.uniform(0, 0.01))
    session = _get_session(tok)
    caller_headers = kwargs.pop("headers", None) or {}
    merged = _client_headers(tok, json_body=("json" in kwargs))
    merged.update(caller_headers)
    kwargs["headers"] = merged
    _GLOBAL_GATE.acquire()
    try:
        with sem:
            if not fast_path:
                pacer.wait()
            try:
                r = session.request(method, url, timeout=8, **kwargs)
            except requests.exceptions.RequestException:
                return None
            except Exception:
                return None
    finally:
        _GLOBAL_GATE.release()
    if r is None:
        return None
    bucket = _bucket_for(tok, method, url)
    bucket.update_headers(r.headers)
    if r.status_code == 429:
        retry = _parse_retry_after(r) or 0.5
        is_global = (
            r.headers.get("X-RateLimit-Global", "").lower() == "true"
            or r.headers.get("X-RateLimit-Scope", "").lower() == "global"
        )
        bucket.on_429(retry)
        pacer.on_429(is_global)
        _GLOBAL_GATE.on_429(is_global)
        if is_global:
            pacer.freeze(min(retry + 0.5, GLOBAL_429_MAX_FREEZE))
        if ANTIBAN["enabled"]:
            ab_sleep_jitter(min(retry, 2.0) + 0.4)
    elif r.status_code in (200, 201, 204):
        bucket.on_success()
        pacer.on_success()
        _GLOBAL_GATE.on_success()
        if method == "POST" and "/messages" in url:
            ab_record_send(tok)
    return r

def get_live_token(preferred=None):
    now = time.time()
    if preferred and preferred not in DEAD_TOKENS:
        ra = TOKEN_RETRY_AFTER.get(preferred)
        p = _PACERS.get(preferred[:10])
        frozen = (p is not None and p._frozen_until > now)
        if (not ra or now >= ra) and not frozen:
            return preferred
    with _TOKEN_ROTATE_LOCK:
        n = len(LIVE_TOKENS)
        if n == 0:
            return preferred
        for _ in range(n):
            _TOKEN_ROTATE_IDX[0] = (_TOKEN_ROTATE_IDX[0] + 1) % n
            t = LIVE_TOKENS[_TOKEN_ROTATE_IDX[0]]
            if t in DEAD_TOKENS:
                continue
            ra = TOKEN_RETRY_AFTER.get(t)
            if ra and now < ra:
                continue
            p = _PACERS.get(t[:10])
            if p is not None and p._frozen_until > now:
                continue
            return t
    return preferred

def channel_cooldown_ok(tok, cid):
    with CHANNEL_LOCK:
        return time.time() >= CHANNEL_RETRY_AFTER.get((tok[:10], cid), 0)

def channel_cooldown_set(tok, cid, sec):
    with CHANNEL_LOCK:
        CHANNEL_RETRY_AFTER[(tok[:10], cid)] = time.time() + sec + 0.05

def channel_cooldown_remaining(tok, cid):
    with CHANNEL_LOCK:
        until = CHANNEL_RETRY_AFTER.get((tok[:10], cid), 0)
    return max(0.0, until - time.time())

def load_sudo():
    if os.path.exists(SUDO_FILE):
        try:
            with open(SUDO_FILE, "r") as f: return json.load(f)
        except Exception: return []
    return []

def save_sudo(users):
    try:
        with open(SUDO_FILE, "w") as f: json.dump(users, f)
    except Exception: pass

SUDO_USERS = load_sudo()

def load_bot_access():
    if os.path.exists(BOT_ACCESS_FILE):
        try:
            with open(BOT_ACCESS_FILE) as f: return json.load(f)
        except Exception: return {}
    return {}

def save_bot_access(data):
    try:
        with open(BOT_ACCESS_FILE, "w") as f: json.dump(data, f, indent=2)
    except Exception: pass

BOT_ACCESS = load_bot_access()

def load_owo_data():
    if os.path.exists(OWO_DATA_FILE):
        try:
            with open(OWO_DATA_FILE) as f: return json.load(f)
        except Exception: return {}
    return {}

def save_owo_data(data):
    try:
        with open(OWO_DATA_FILE, "w") as f: json.dump(data, f, indent=2)
    except Exception: pass

OWO_DATA = load_owo_data()

def load_image_slots():
    if os.path.exists(IMAGE_FILE):
        try:
            with open(IMAGE_FILE) as f: return json.load(f)
        except Exception: return {}
    return {}

def save_image_slots(data):
    try:
        with open(IMAGE_FILE, "w") as f: json.dump(data, f, indent=2)
    except Exception: pass

IMAGE_SLOTS = load_image_slots()

AI_ACCESS_LIST = []
AI_MODE = {"enabled": True}
AI_HISTORY = {}
AI_LAST_CALL = {}
AI_RATE_LIMIT = 1
PROTECTED_GCS = {}

def load_ai_access():
    global AI_ACCESS_LIST
    if os.path.exists(AI_ACCESS_FILE):
        try:
            with open(AI_ACCESS_FILE) as f: AI_ACCESS_LIST = json.load(f)
        except Exception: AI_ACCESS_LIST = []
    else:
        AI_ACCESS_LIST = []

def save_ai_access():
    try:
        with open(AI_ACCESS_FILE, "w") as f: json.dump(AI_ACCESS_LIST, f, indent=2)
    except Exception: pass

load_ai_access()

def _ai_has_access(uid):
    uid = str(uid)
    for e in AI_ACCESS_LIST:
        if str(e.get("id")) == uid: return True
    return False

STATS = {"total": 0, "users": {}, "bots": {}, "commands": {}, "started": time.time()}

def load_stats():
    global STATS
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE) as f:
                d = json.load(f)
            STATS.update(d)
        except Exception: pass
    STATS.setdefault("total", 0)
    STATS.setdefault("users", {})
    STATS.setdefault("bots", {})
    STATS.setdefault("commands", {})
    STATS.setdefault("started", time.time())

def save_stats():
    try:
        with open(STATS_FILE, "w") as f: json.dump(STATS, f, indent=2)
    except Exception: pass

CMD_LOG_FILE = "cmd_log.txt"

def cmd_listener(uid, uname, botname, cmd):
    try:
        with open(CMD_LOG_FILE, "a", encoding="utf-8") as f:
            t = time.strftime("%H:%M:%S")
            f.write(f"[{t}] {uname} ({uid}) -> {botname} :: {cmd}\n")
    except Exception: pass

def stats_inc(user_id, bot_name, cmd):
    try:
        uid = str(user_id)
        bn = (bot_name or "unknown").lower()
        STATS["total"] = STATS.get("total", 0) + 1
        STATS.setdefault("users", {})
        STATS.setdefault("bots", {})
        STATS.setdefault("commands", {})
        STATS["users"][uid] = STATS["users"].get(uid, 0) + 1
        STATS["bots"][bn] = STATS["bots"].get(bn, 0) + 1
        cname = (cmd or "unknown").split()[0].lower() if cmd else "unknown"
        STATS["commands"][cname] = STATS["commands"].get(cname, 0) + 1
        save_stats()
    except Exception: pass

load_stats()

_ctx = threading.local()

def set_reply_ctx(uid, uname, bname, mid=None):
    _ctx.uid = uid
    _ctx.uname = uname or "user"
    _ctx.bname = bname or ZEN
    _ctx.mid = mid
    _ctx.on = True
    _ctx.auto_del = False

def clear_reply_ctx():
    _ctx.on = False

def get_reply_hdr():
    if getattr(_ctx, 'on', False):
        dn = getattr(_ctx, 'uname', 'user')
        return f"> **{dn}** used **{ZEN}**\n"
    return ""

def get_reply_mid():
    return getattr(_ctx, 'mid', None)

def _send_msg_once(c_id, text, reply_to, token, fast=False):
    payload = {"content": text}
    if reply_to:
        payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(reply_to)}
    return _fire_request("POST", f"https://discord.com/api/v9/channels/{c_id}/messages",
                         token, fast_path=fast,
                         headers={"Authorization": token, "Content-Type": "application/json"},
                         json=payload)

def _delete_msg_later(c_id, mid, token):
    time.sleep(ab_delete_delay())
    try:
        _fire_request("DELETE", f"https://discord.com/api/v9/channels/{c_id}/messages/{mid}",
                      token, headers={"Authorization": token}, fast_path=True)
    except Exception: pass

def send_msg(c_id, text, reply_to=None, token=None):
    if not token: return None
    if isinstance(text, str) and not text.startswith("> ") and not text.startswith(">**") and not text.startswith("**") and not text.startswith("#"):
        text = "> " + text
    text = ab_entropy(text)
    try:
        _h = get_reply_hdr()
        if _h: text = _h + text
        if reply_to is None:
            _m = get_reply_mid()
            if _m: reply_to = _m
    except Exception: pass
    ab_typing_pause(token, len(text))
    r = _send_msg_once(c_id, text, reply_to, token, fast=True)
    if r is not None and r.status_code in (401, 403):
        rotated = get_live_token(None)
        if rotated and rotated != token:
            r = _send_msg_once(c_id, text, reply_to, rotated, fast=True)
    return r

def send_message(token, channel_id, content):
    return send_msg(channel_id, content, token=token)

def send_message_with_return(token, channel_id, content):
    ab_typing_pause(token, len(content or ""))
    r = _send_msg_once(channel_id, ab_entropy(content), None, token, fast=True)
    if r is not None and r.status_code in (200, 201):
        try: return r.json().get("id")
        except Exception: return None
    return None

def _direct_send(chan, text, tok):
    r = _fire_request("POST", f"https://discord.com/api/v9/channels/{chan}/messages",
                      tok, fast_path=True,
                      headers={"Authorization": tok, "Content-Type": "application/json"},
                      json={"content": text})
    if r is not None and r.status_code in (200, 201):
        try: return r.json().get("id")
        except Exception: return None
    return None

def _direct_edit(chan, mid, text, tok):
    r = _fire_request("PATCH", f"https://discord.com/api/v9/channels/{chan}/messages/{mid}",
                      tok, fast_path=True,
                      headers={"Authorization": tok, "Content-Type": "application/json"},
                      json={"content": text})
    return r is not None and r.status_code in (200, 201)

def _send_msg_quick(c_id, text, reply_to, token):
    payload = {"content": text}
    if reply_to is None:
        try:
            _r_mid = getattr(_ctx, 'mid', None)
            if _r_mid:
                payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(_r_mid), "fail_if_not_exists": False}
        except Exception: pass
    if reply_to:
        payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(reply_to)}
    return _fire_request("POST", f"https://discord.com/api/v9/channels/{c_id}/messages",
                         token, headers={"Authorization": token, "Content-Type": "application/json"},
                         json=payload)

def _rename_quick(g_id, name, token):
    return _fire_request("PATCH", f"https://discord.com/api/v9/channels/{g_id}",
                         token, headers={"Authorization": token, "Content-Type": "application/json"},
                         json={"name": name})

def worker_send(c_id, text, token, reply_to=None):
    cur = token
    attempts = 0
    text = ab_entropy(text)
    while attempts < WORKER_MAX_TRIES:
        attempts += 1
        if not cur: break
        r = _send_msg_quick(c_id, text, reply_to, cur)
        if r is None:
            nxt = get_live_token(cur)
            if nxt == cur: time.sleep(ab_jitter(0.004))
            cur = nxt
            continue
        sc = r.status_code
        if sc in (200, 201): return r
        if sc == 429:
            ab_sleep_jitter(0.8)
            if r.headers.get("X-RateLimit-Global", "").lower() == "true":
                nxt = get_live_token(cur)
                cur = nxt if nxt else cur
            continue
        if sc in (401, 403):
            TOKEN_403_COUNT[cur] = TOKEN_403_COUNT.get(cur, 0) + 1
            if TOKEN_403_COUNT[cur] >= 5: DEAD_TOKENS.add(cur)
            nxt = get_live_token(cur)
            cur = nxt if nxt else cur
            continue
        return r
    return None

def worker_rename(g_id, name, token):
    cur = token
    attempts = 0
    while attempts < WORKER_MAX_TRIES:
        attempts += 1
        if not cur: break
        r = _rename_quick(g_id, name, cur)
        if r is None:
            nxt = get_live_token(cur)
            if nxt == cur: time.sleep(ab_jitter(0.004))
            cur = nxt
            continue
        sc = r.status_code
        if sc in (200, 201): return r
        if sc == 429:
            ab_sleep_jitter(0.8)
            if r.headers.get("X-RateLimit-Global", "").lower() == "true":
                nxt = get_live_token(cur)
                cur = nxt if nxt else cur
            continue
        if sc in (401, 403):
            TOKEN_403_COUNT[cur] = TOKEN_403_COUNT.get(cur, 0) + 1
            if TOKEN_403_COUNT[cur] >= 5: DEAD_TOKENS.add(cur)
            nxt = get_live_token(cur)
            cur = nxt if nxt else cur
            continue
        return r
    return None

def add_reaction(c_id, m_id, emoji, token=None):
    if not token: return
    working = get_live_token(token) or token
    try:
        _fire_request("PUT",
                      f"https://discord.com/api/v9/channels/{c_id}/messages/{m_id}/reactions/{requests.utils.quote(emoji)}/@me",
                      working, headers={"Authorization": working})
    except Exception: pass

def verify_owner_id(token):
    try:
        r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": token}, timeout=10)
        if r.status_code == 200:
            d = r.json(); return d.get('id'), d.get('username')
    except Exception: pass
    return None, None

def extract_user_id_from_mention(mention):
    if mention.startswith('<@') and mention.endswith('>'):
        mention = mention[2:-1]
        if mention.startswith('!'): mention = mention[1:]
    elif mention.startswith('@'): mention = mention[1:]
    m = re.search(r'\d+', mention)
    return m.group() if m else None

def extract_target_info(mention, token):
    uid = extract_user_id_from_mention(mention)
    if uid:
        u = get_user_info(uid, token)
        return u if u else f"<@{uid}>"
    return mention

def get_stop_event(feature, channel_id, token):
    key = f"{channel_id}_{token}"
    if feature not in STOP_EVENTS: STOP_EVENTS[feature] = {}
    if key not in STOP_EVENTS[feature]: STOP_EVENTS[feature][key] = threading.Event()
    return STOP_EVENTS[feature][key]

def get_balance(user_id):
    return USER_BALANCES.get(user_id, 100)

def add_balance(user_id, amount):
    USER_BALANCES[user_id] = USER_BALANCES.get(user_id, 100) + amount
    return USER_BALANCES[user_id]

def get_level(user_id):
    return USER_LEVELS.get(user_id, 1)

def add_xp(user_id, amount):
    USER_XP[user_id] = USER_XP.get(user_id, 0) + amount
    if USER_XP[user_id] >= USER_LEVELS.get(user_id, 1) * 100:
        USER_LEVELS[user_id] = USER_LEVELS.get(user_id, 1) + 1
        USER_XP[user_id] = 0
        return True
    return False

def get_user_data(uid):
    data = load_owo_data()
    k = str(uid)
    if k not in data:
        data[k] = {"cash": 500, "bank": 0, "daily_streak": 0, "last_daily": 0, "last_work": 0,
                   "last_rob": 0, "inventory": {}, "wins": 0, "losses": 0, "total_earned": 500,
                   "total_lost": 0}
        save_owo_data(data)
    return data[k]

def update_user_data(uid, updates):
    data = load_owo_data()
    k = str(uid)
    if k not in data:
        get_user_data(uid)
        data = load_owo_data()
    data[k].update(updates)
    save_owo_data(data)
    return data[k]

def get_user_info(user_id, token):
    try:
        r = requests.get(f"https://discord.com/api/v9/users/{user_id}", headers={"Authorization": token}, timeout=10)
        if r.status_code == 200: return r.json().get('username')
    except Exception: pass
    return None

def get_user_avatar(token, user_id):
    try:
        r = requests.get(f"https://discord.com/api/v9/users/{user_id}", headers={"Authorization": token}, timeout=5)
        if r.status_code == 200:
            d = r.json(); a = d.get("avatar")
            if a:
                ext = "gif" if a.startswith("a_") else "png"
                return f"https://cdn.discordapp.com/avatars/{user_id}/{a}.{ext}?size=512"
            return f"https://cdn.discordapp.com/embed/avatars/{int(d.get('discriminator', 0)) % 5}.png"
    except Exception: pass
    return None

def fetch_messages(channel_id, token, limit=10):
    try:
        r = requests.get(f"https://discord.com/api/v9/channels/{channel_id}/messages?limit={limit}",
                         headers={"Authorization": token}, timeout=8)
        if r.status_code == 200: return r.json()
    except Exception: pass
    return []

def fetch_last_image(channel_id, token):
    for m in fetch_messages(channel_id, token, 10):
        for a in m.get("attachments", []):
            if a.get("content_type", "").startswith("image/"):
                return a.get("url")
    return None

def strip_all_suffix(parts):
    if parts and parts[-1].lower() == "all":
        return parts[:-1], True
    return parts, False

def get_all_group_dms(token, use_cache=True):
    for attempt in range(3):
        try:
            r = _get_session(token).get("https://discord.com/api/v9/users/@me/channels",
                                        headers=_client_headers(token), timeout=12)
            if r.status_code == 200:
                try: data = r.json()
                except Exception: data = []
                gcs = [c["id"] for c in data if isinstance(c, dict) and c.get("type") == 3]
                if gcs:
                    with _GC_CACHE_LOCK: _GC_CACHE[token] = gcs
                elif not _GC_CACHE.get(token):
                    with _GC_CACHE_LOCK: _GC_CACHE[token] = []
                return gcs if gcs else (_GC_CACHE.get(token, []) if use_cache else [])
            if r.status_code == 429:
                try: ra = float(r.json().get("retry_after", 1.0))
                except Exception: ra = 1.0
                time.sleep(ab_jitter(min(ra, 3.0)) + 0.1); continue
            if r.status_code in (401, 403):
                return _GC_CACHE.get(token, []) if use_cache else []
        except Exception: pass
        time.sleep(0.15 * (attempt + 1))
    return _GC_CACHE.get(token, []) if use_cache else []

def fanout(feature, worker_func, base_args, cid, token, use_all, success_single,
           success_all_tpl="✅ {feature} started on {count} GCs"):
    if use_all:
        gcs = get_all_group_dms(token)
        if not gcs:
            send_msg(cid, "❌ No group DMs found.", token=token); return
        send_msg(cid, success_all_tpl.format(feature=feature.upper(), count=len(gcs)), token=token)
        n = len(gcs)
        batch_size = FANOUT_STAGGER_BATCH if n < 300 else max(8, FANOUT_STAGGER_BATCH // (n // 300 + 1))
        stagger = FANOUT_STAGGER_SLEEP if n < 300 else min(0.20, FANOUT_STAGGER_SLEEP * (n / 300))
        batch = 0
        for gc in gcs:
            args = (gc,) + tuple(base_args[1:])
            try:
                ev = get_stop_event(feature, gc, token); ev.set(); ev.clear()
                threading.Thread(target=worker_func, args=args, daemon=True).start()
            except Exception: pass
            batch += 1
            if batch >= batch_size:
                batch = 0
                time.sleep(ab_jitter(stagger) + random.uniform(0, stagger * 0.5))
    else:
        send_msg(cid, success_single, token=token)
        ev = get_stop_event(feature, cid, token); ev.set(); ev.clear()
        threading.Thread(target=worker_func, args=base_args, daemon=True).start()

def stop_maybe_all(feature, cid, token, use_all):
    if use_all:
        gcs = get_all_group_dms(token)
        for gc in gcs:
            get_stop_event(feature, gc, token).set()
        send_msg(cid, f"✅ {feature.upper()} stopped on {len(gcs)} GCs.", token=token)
    else:
        get_stop_event(feature, cid, token).set()
        send_msg(cid, f"✅ {feature.upper()} stopped.", token=token)

def fetch_gcs(token):
    r = _fire_request("GET", "https://discord.com/api/v9/users/@me/channels",
                      token, headers={"Authorization": token})
    if r is None or r.status_code != 200: return []
    try:
        return [(c.get("id"), c.get("name") or "Unnamed GC")
                for c in r.json() if c.get("type") == 3]
    except Exception: return []

def leave_gc(channel_id, token):
    _fire_request("DELETE", f"https://discord.com/api/v9/channels/{channel_id}",
                  token, headers={"Authorization": token})

def _is_group_dm(token, channel_id):
    try:
        r = requests.get(f"https://discord.com/api/v9/channels/{channel_id}",
                         headers={"Authorization": token}, timeout=3)
        if r.status_code == 200: return r.json().get("type") == 3
    except Exception: pass
    return False

def _channel_guild_id(token, channel_id):
    try:
        r = requests.get(f"https://discord.com/api/v9/channels/{channel_id}",
                         headers={"Authorization": token}, timeout=3)
        if r.status_code == 200: return r.json().get("guild_id")
    except Exception: pass
    return None

def _set_channel_name(token, channel_id, name):
    try:
        requests.patch(f"https://discord.com/api/v9/channels/{channel_id}",
                       headers={"Authorization": token, "Content-Type": "application/json"},
                       json={"name": name[:100]}, timeout=3)
    except Exception: pass

def _set_guild_name(token, guild_id, name):
    try:
        requests.patch(f"https://discord.com/api/v9/guilds/{guild_id}",
                       headers={"Authorization": token, "Content-Type": "application/json"},
                       json={"name": name[:100]}, timeout=3)
    except Exception: pass

def _set_channel_icon(token, channel_id, image_bytes):
    try:
        b64 = base64.b64encode(image_bytes).decode()
        requests.patch(f"https://discord.com/api/v9/channels/{channel_id}",
                       headers={"Authorization": token, "Content-Type": "application/json"},
                       json={"icon": f"data:image/png;base64,{b64}"}, timeout=5)
    except Exception: pass

def _set_guild_icon(token, guild_id, image_bytes):
    try:
        b64 = base64.b64encode(image_bytes).decode()
        requests.patch(f"https://discord.com/api/v9/guilds/{guild_id}",
                       headers={"Authorization": token, "Content-Type": "application/json"},
                       json={"icon": f"data:image/png;base64,{b64}"}, timeout=5)
    except Exception: pass

def _send_reply(token, channel_id, message_id, content):
    try:
        requests.post(f"https://discord.com/api/v9/channels/{channel_id}/messages",
                      headers={"Authorization": token, "Content-Type": "application/json"},
                      json={"content": content[:1900],
                            "message_reference": {"message_id": str(message_id)}}, timeout=3)
    except Exception: pass

def send_friend_req(uid, token, uname=None, disc=None):
    uid = str(uid).strip()
    if not uname:
        alt_hdr = {"Authorization": token, "User-Agent": _CLIENT_UA, "Accept": "*/*"}
        r = _fire_request("GET", f"https://discord.com/api/v9/users/{uid}", token, headers=alt_hdr)
        if r is None: return False, "network error"
        if r.status_code == 404: return False, "user not found"
        if r.status_code != 200: return False, f"lookup HTTP {r.status_code}"
        try: u = r.json()
        except Exception: return False, "bad json"
        uname = (u.get("username") or "").strip()
        disc = str(u.get("discriminator") or "0").strip()
    if not uname: return False, "no username"
    disc = str(disc or "0").strip()
    payloads = [{"username": uname, "discriminator": disc}] if disc != "0" else [{"username": uname}]
    special = {"Authorization": token, "Content-Type": "application/json", "User-Agent": _CLIENT_UA,
               "X-Super-Properties": _X_SUPER_PROPS,
               "Origin": "https://discord.com", "Referer": "https://discord.com/channels/@me"}
    last_err = "all formats rejected"
    for pl in payloads:
        r2 = _fire_request("POST", "https://discord.com/api/v9/users/@me/relationships",
                           token, headers=special, json=pl)
        if r2 is None: last_err = "net err"; continue
        if r2.status_code in (200, 204): return True, "sent"
        if r2.status_code == 400:
            try:
                msg = str(r2.json().get("message", "")).lower()
                if "already" in msg: return True, "already friend"
                if "pending" in msg or "outgoing" in msg: return True, "already pending"
            except Exception: pass
        if r2.status_code == 429:
            time.sleep(ab_jitter(2.0)); continue
        last_err = f"HTTP {r2.status_code}"
    return False, last_err

def accept_friend_request(uid, token):
    r = None
    for body in ({}, {"confirm_stranger_request": True}):
        r = _fire_request("PUT", f"https://discord.com/api/v9/users/@me/relationships/{uid}",
                          token, headers={"Authorization": token, "Content-Type": "application/json"},
                          json=body)
        if r is None: continue
        if r.status_code in (200, 204): return True, "accepted"
        if r.status_code == 404: return False, "no pending"
    if r is None: return False, "net err"
    return False, f"HTTP {r.status_code}"

def fetch_pending_friend_requests(token):
    r = _fire_request("GET", "https://discord.com/api/v9/users/@me/relationships",
                      token, headers={"Authorization": token})
    if r is None or r.status_code != 200: return []
    try: data = r.json()
    except Exception: return []
    return [u for u in data if isinstance(u, dict) and u.get("type") == 3]

def accept_all_friend_requests(token, parallel=ACCEPT_REQ_PARALLEL):
    pending = fetch_pending_friend_requests(token)
    if not pending: return 0, 0, 0
    okc = [0]; failc = [0]; lock = threading.Lock()
    def _do_one(uid):
        ok, _ = accept_friend_request(uid, token)
        with lock:
            if ok: okc[0] += 1
            else: failc[0] += 1
    with ThreadPoolExecutor(max_workers=max(1, min(parallel, len(pending)))) as pool:
        for u in pending:
            uid = u.get("id")
            if uid: pool.submit(_do_one, uid)
    return len(pending), okc[0], failc[0]

def remove_friend(uid, token):
    r = _fire_request("DELETE", f"https://discord.com/api/v9/users/@me/relationships/{uid}",
                      token, headers={"Authorization": token})
    if r is None: return False, "net err"
    if r.status_code in (200, 204): return True, "unfriended"
    return False, f"HTTP {r.status_code}"

def add_user_to_gc(cid, uid, token, retries=3):
    for i in range(retries):
        r = _fire_request("PUT", f"https://discord.com/api/v9/channels/{cid}/recipients/{uid}",
                          token, headers={"Authorization": token})
        if r is None: time.sleep(ab_jitter(2)); continue
        if r.status_code in (200, 201, 204): return True, "ok"
        if r.status_code == 429:
            time.sleep(ab_jitter(2.0)); continue
        return False, f"HTTP {r.status_code}"
    return False, "max retries"

def parse_invite(url):
    m = re.search(r'(?:discord\.gg/|discord(?:app)?\.com/invite/)([a-zA-Z0-9-]+)', url)
    return m.group(1) if m else url.strip().split("/")[-1]

def create_group_chat(token, recipients, name=None):
    payload = {"access_tokens": [], "nicks": {}, "recipients": recipients}
    if name: payload["name"] = name[:100]
    r = _fire_request("POST", "https://discord.com/api/v9/users/@me/channels", token,
                      headers={"Authorization": token, "Content-Type": "application/json"}, json=payload)
    if r is None: return "err", "net err"
    if r.status_code == 429:
        try: ra = float(r.json().get("retry_after", 1.0))
        except Exception: ra = 1.0
        return "429", ra
    if r.status_code in (200, 201):
        try: return "ok", r.json().get("id")
        except Exception: return "err", "bad json"
    return "err", f"HTTP {r.status_code}"

def add_wing_emoji(text):
    return f"{text} 𓆩{random.choice(WING_EMOJIS)}𓆪"

def pad_to_length(text, max_len):
    if len(text) >= max_len: return text[:max_len]
    padded = text
    while len(padded) < max_len:
        remaining = max_len - len(padded) - 1
        if remaining <= 0: padded += ' '; break
        padded += ' ' + text[:remaining]
    return padded[:max_len]

def generic_rename_worker(g_id, name_generator, token, feature, target_name="TARGET"):
    ev = get_stop_event(feature, g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(ab_jitter(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))); continue
        try:
            name = name_generator()
            if len(name) > 100: name = name[:97] + "..."
            r = worker_rename(g_id, name, token)
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, f"# {target_name} YOU CAN'T ``WIN`` AGAINST ME", token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.02, 0.06)))
        except Exception: time.sleep(0.01)
def new_nc_worker(g_id, target_name, token):
    ev = get_stop_event("nc", g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(ab_jitter(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))); continue
        try:
            moon = random.choice(MOON_EMOJIS)
            line1 = target_name + " > ᴄʜɪɴᴀʀ 🤢"
            line2 = "﷽" * 65 + " - " + moon
            name = pad_to_length(line1 + chr(10) + line2, 100)
            r = worker_rename(g_id, name, token)
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, "# " + target_name + " YOU CAN'T ``WIN`` AGAINST ME", token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.02, 0.06)))
        except Exception: time.sleep(0.01)

def nc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(pad_to_length(random.choice(NC_LIST).replace("𝐇𝐀𝐓𝐄𝐑𝐒", target_name), 100))
    generic_rename_worker(g_id, gen, token, "nc", target_name)

def custom_nc_worker(g_id, custom_text, token):
    def gen(): return add_wing_emoji(pad_to_length(custom_text, 100))
    generic_rename_worker(g_id, gen, token, "customnc", target_name=custom_text)

def generate_stylenc_pattern(custom_text):
    symbols = ''.join(random.choice(STYLENC_SYMBOLS) for _ in range(random.randint(10, 20)))
    word = to_bold_math(random.choice(BAD_WORDS))
    moon = random.choice(MOON_EMOJIS)
    pattern = f"{custom_text} {symbols} {word} {moon} {symbols}"
    return to_bold_math(pattern[:100] if len(pattern) > 100 else pattern)

def generate_stylenc2_pattern(custom_text):
    wave = "｀、ヽ｀ヽ｀、、ヽ ｀ヽ 、ヽ｀🌙｀ヽヽ｀ヽ、ヽ｀ヽ｀、ヽ｀｀、ヽ 、｀｀、 ｀、ヽ｀ 、｀ ヽ｀ヽ、ヽ ｀、ヽ｀｀、ヽ、｀｀、｀、ヽ｀｀、 、ヽヽ｀、｀、、ヽヽ、｀｀、 、 ヽ｀、"
    moon = random.choice(MOON_EMOJIS)
    word = to_bold_math(random.choice(BAD_WORDS))
    pattern = f"{custom_text} {wave} {word} {moon} {wave}"
    return to_bold_math(pattern[:100] if len(pattern) > 100 else pattern)

def stylenc_worker(g_id, custom_text, token):
    def gen(): return add_wing_emoji(generate_stylenc_pattern(custom_text))
    generic_rename_worker(g_id, gen, token, "stylenc", target_name=custom_text)

def stylenc2_worker(g_id, custom_text, token):
    def gen(): return add_wing_emoji(generate_stylenc2_pattern(custom_text))
    generic_rename_worker(g_id, gen, token, "stylenc2", target_name=custom_text)

def timenc_worker(g_id, target_text, token):
    def gen():
        ct = datetime.now().strftime("%H:%M:%S")
        ce = random.choice(["🕐","🕑","🕒","🕓","🕔","🕕","🕖","🕗","🕘","🕙","🕚","🕛"])
        return add_wing_emoji(pad_to_length(f"{target_text}  𝐓ᴇʀɪ 𝐂ᴜᴅꫝɪ 𝐊ᴀ 𝐓ɪᴍᴇ ➜  {ct} {ce}", 100))
    generic_rename_worker(g_id, gen, token, "timenc", target_name=target_text)

def gcnc_worker(g_id, custom_text, token):
    def gen():
        g = to_bold_math(random.choice(GCNC_WORDS))
        bt = to_bold_math(custom_text)
        m = ''.join(random.choice(FULL_MOON) for _ in range(random.randint(3,6)))
        return add_wing_emoji(pad_to_length(f"{bt} <---- {g} {m}", 100))
    generic_rename_worker(g_id, gen, token, "gcnc", target_name=custom_text)

def gcnc2_worker(g_id, custom_text, token):
    def gen():
        w = random.choice(["KUTTA", "KUTTI", "KUTTE", "SUAR", "SUWAR", "GADHA", "GADHE", "BANDAR"])
        return add_wing_emoji(pad_to_length(f"{to_bold_math(custom_text)} - {to_bold_math(w)} 🐕🐖🦍", 100))
    generic_rename_worker(g_id, gen, token, "gcnc2", target_name=custom_text)

def gcnc3_worker(g_id, custom_text, token):
    def gen():
        f = random.choice(["🇮🇳", "🇵🇰", "🇧🇩", "🇳🇵", "🇱🇰", "🇦🇫"])
        return add_wing_emoji(pad_to_length(f"{CUNEIFORM_BLOCK[:40]} {f} {custom_text} {f} {CUNEIFORM_BLOCK[:40]}", 100))
    generic_rename_worker(g_id, gen, token, "gcnc3", target_name=custom_text)

def gcnc4_worker(g_id, custom_text, token):
    def gen():
        hearts = ''.join(random.choice(HEART_EMOJIS) for _ in range(random.randint(5, 10)))
        return add_wing_emoji(pad_to_length(f"{custom_text} {hearts} {CUNEIFORM_BLOCK[:30]} {to_bold_math(random.choice(WORDNC_WORDS))}", 100))
    generic_rename_worker(g_id, gen, token, "gcnc4", target_name=custom_text)

def gcnc5_worker(g_id, custom_text, token, word=None):
    word = word or random.choice(WORDNC_WORDS)
    def gen():
        flowers = ''.join(random.choice(["🌸", "🌺", "🌻", "🌹", "🌷", "💐"]) for _ in range(random.randint(5, 10)))
        return add_wing_emoji(pad_to_length(f"{flowers} {custom_text} {to_bold_math(word)} {CUNEIFORM_BLOCK[:40]}", 100))
    generic_rename_worker(g_id, gen, token, "gcnc5", target_name=custom_text)

def emojinc_worker(g_id, custom_text, token):
    def gen():
        em = ''.join(random.choice(FACE_EMOJIS) for _ in range(random.randint(8, 15)))
        return add_wing_emoji(pad_to_length(f"{custom_text} {em}", 100))
    generic_rename_worker(g_id, gen, token, "emojinc", target_name=custom_text)

def textnc_worker(g_id, custom_text, token):
    def gen():
        h = random.choice(HEART_EMOJIS)
        return add_wing_emoji(pad_to_length(f"♡ {custom_text} {h}♡", 100))
    generic_rename_worker(g_id, gen, token, "textnc", target_name=custom_text)

def flagnc_worker(g_id, custom_text, token):
    def gen():
        f = ''.join(random.choice(SPAM2_SYMBOLS) for _ in range(random.randint(5, 10)))
        return add_wing_emoji(pad_to_length(f"{f} {custom_text} {f}", 100))
    generic_rename_worker(g_id, gen, token, "flagnc", target_name=custom_text)

def moonnc_worker(g_id, custom_text, token):
    def gen():
        m = ''.join(random.choice(FULL_MOON) for _ in range(random.randint(5, 10)))
        return add_wing_emoji(pad_to_length(f"{custom_text} {m}", 100))
    generic_rename_worker(g_id, gen, token, "moonnc", target_name=custom_text)

def cloudnc_worker(g_id, custom_text, token):
    def gen():
        c = ''.join(random.choice(["☁️", "⛅", "🌤", "🌥", "🌦"]) for _ in range(random.randint(5, 10)))
        return add_wing_emoji(pad_to_length(f"{custom_text} {c} ☁️", 100))
    generic_rename_worker(g_id, gen, token, "cloudnc", target_name=custom_text)

def carnc_worker(g_id, custom_text, token):
    def gen():
        car = random.choice(VEHICLE_EMOJIS)
        return add_wing_emoji(pad_to_length(f"{car} {custom_text} {car} {car} {car}", 100))
    generic_rename_worker(g_id, gen, token, "carnc", target_name=custom_text)

def animalnc_worker(g_id, custom_text, token):
    def gen():
        a = random.choice(["🐕", "🐈", "🐎", "🐄", "🐖", "🐐", "🐓", "🐇", "🐀", "🐒"])
        return add_wing_emoji(pad_to_length(f"{a} {custom_text} {a}{a}", 100))
    generic_rename_worker(g_id, gen, token, "animalnc", target_name=custom_text)

def srvrnc_worker(g_id, custom_text, token):
    def gen():
        g = random.choice(GCNC_WORDS)
        return add_wing_emoji(pad_to_length(f"{to_bold_math(custom_text)} - {to_bold_math(g)}", 100))
    generic_rename_worker(g_id, gen, token, "srvrnc", target_name=custom_text)

def ncglitch_worker(g_id, custom_text, token):
    def gen():
        g = apply_glitch(custom_text)
        s = random.randint(0, 20)
        cp = CUNEIFORM_BLOCK[s:s+random.randint(10, 30)]
        return add_wing_emoji(pad_to_length(f"{g} {cp} {random.choice(['💀','🌀','🔥','⚡'])}", 100))
    generic_rename_worker(g_id, gen, token, "ncglitch", target_name=custom_text)

def racenc_worker(g_id, custom_text, token):
    counter = [0]
    def gen():
        counter[0] += 1
        e = random.choice(["🇮🇹", "🇦🇪", "🇮🇳", "🇦🇱", "🏴‍☠️", "🇧🇱"])
        return add_wing_emoji(pad_to_length(f"▀▄▀▄▀▄ {custom_text} ▄▀▄▀▄▀ #{counter[0]} {e}", 100))
    generic_rename_worker(g_id, gen, token, "racenc", target_name=custom_text)

def randomrename_worker(g_id, token):
    def gen(): return add_wing_emoji(to_bold_math(''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(random.randint(5,20)))))
    generic_rename_worker(g_id, gen, token, "randomrename", target_name="TARGET")

def reverserename_worker(g_id, text, token):
    counter = [0]
    def gen():
        counter[0] += 1
        return add_wing_emoji(to_bold_math(text[::-1][:70] + f" #{counter[0]} {random.choice(['☠️','💀','🌀','✨'])}")[:100])
    generic_rename_worker(g_id, gen, token, "reverserename", target_name=text)

def fliprename_worker(g_id, text, token):
    counter = [0]
    def gen():
        counter[0] += 1
        f = ''.join('‾' if c.islower() else '_' for c in text)
        return add_wing_emoji(to_bold_math(f[:70] + f" #{counter[0]} {random.choice(['⬆️','⬇️','🔄'])}")[:100])
    generic_rename_worker(g_id, gen, token, "fliprename", target_name=text)

def cursedrename_worker(g_id, text, token):
    counter = [0]
    def gen():
        counter[0] += 1
        return add_wing_emoji(to_bold_math(zalgoify(text)[:70] + f" #{counter[0]} {random.choice(['👹','👿','💀','☠️'])}")[:100])
    generic_rename_worker(g_id, gen, token, "cursedrename", target_name=text)

def spamrename_worker(g_id, token):
    counter = [0]
    def gen():
        counter[0] += 1
        return add_wing_emoji(to_bold_math(f"🔥 RENAMED {counter[0]} {random.choice(['⚡','💥','🌟'])}")[:100])
    generic_rename_worker(g_id, gen, token, "spamrename", target_name="TARGET")

def generate_newsnc_name(target):
    loc = random.choice(NEWS_LOCATIONS); event = random.choice(NEWS_EVENTS)
    t = f"{random.randint(0,23):02d}:{random.randint(0,59):02d}"
    n = f"📺 {target} ᵀᴱᴿᴵ ᶜᵁᴰᴬᴵ ᴷᴱ ᵂᴬQᵀ --> {loc} {t}: {event}"
    return n[:97] + "..." if len(n) > 100 else n

def newsnc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_newsnc_name(target_name))
    generic_rename_worker(g_id, gen, token, "newsnc", target_name=target_name)

def generate_weathernc_name(target):
    loc = random.choice(WEATHER_LOCATIONS)
    cond, tmin, tmax = random.choice(WEATHER_CONDITIONS)
    temp = random.randint(tmin, tmax)
    e = random.choice(["🌡️", "☔", "❄️", "💨", "🌈"])
    n = f"🌤 {target} ᵀᴱᴿᴵ ᴹᴬ ᴷᴵ ᴴᴬᴸᴬᵀ -> {loc} {temp}°C {cond} {e}"
    return n[:97] + "..." if len(n) > 100 else n

def weathernc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_weathernc_name(target_name))
    generic_rename_worker(g_id, gen, token, "weathernc", target_name=target_name)

def generate_zodiacnc_name(target):
    sign, desc = random.choice(ZODIAC_SIGNS)
    n = f"🔮 {target} ʜɪ ᴛᴇʀɪ ᴍᴀ ᴋᴀ ᴢᴏᴅɪᴀᴄ -> {sign} – {desc}"
    return n[:97] + "..." if len(n) > 100 else n

def zodiacnc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_zodiacnc_name(target_name))
    generic_rename_worker(g_id, gen, token, "zodiacnc", target_name=target_name)

def generate_moodnc_name(target):
    mood, desc = random.choice(MOODS)
    n = f"💭 {target}  ᴛᴇʀɪ ᴍᴀ ᴄᴜᴅᴀɪ ᴋᴀ ᴍᴏᴏᴅ -> {mood} – {desc}"
    return n[:97] + "..." if len(n) > 100 else n

def moodnc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(generate_moodnc_name(target_name))
    generic_rename_worker(g_id, gen, token, "moodnc", target_name=target_name)

def supernc_worker(g_id, target_name, token):
    counter = [0]
    def gen():
        counter[0] += 1
        e = random.choice(["🎲", "🎴", "☁️", "🌟", "⚡", "🔥"])
        b = f"{target_name} 𝙈𝘼𝘿𝘼𝙍𝘾𝙃⭕𝘿 𝘾𝙐𝘿𝙆𝙀 𝘽𝙃𝘼𝙂𝙉𝘼 𝙈𝘼𝙏 {SUPERNC_SYMBOLS} #{counter[0]} {e}"
        return b[:97] + "..." if len(b) > 100 else b
    generic_rename_worker(g_id, gen, token, "supernc", target_name=target_name)

def breakingnc_worker(g_id, target_name, token):
    def gen(): return pad_to_length(f"🚨 BREAKING : {to_small_caps(target_name)} {to_small_caps(random.choice(BREAKING_ABUSES))} 💔 🚨", 100)
    generic_rename_worker(g_id, gen, token, "breakingnc", target_name=target_name)

def wordnc_worker(g_id, target_name, token):
    def gen(): return pad_to_length(f"{to_bold_math(target_name)} TMKC MAI ⤷ ゛{to_bold_math(random.choice(WORDNC_WORDS))} ⌞ {random.choice(WING_EMOJIS)} ⌝", 100)
    generic_rename_worker(g_id, gen, token, "wordnc", target_name=target_name)

def fruitnc_worker(g_id, target_name, token):
    def gen():
        f = ''.join(random.choice(FRUIT_EMOJIS_NC) for _ in range(random.randint(4, 10)))
        return add_wing_emoji(pad_to_length(f"{f} {target_name} {f}", 100))
    generic_rename_worker(g_id, gen, token, "fruitnc", target_name=target_name)

def smartnc_worker(g_id, target_name, token):
    ev = get_stop_event("smartnc", g_id, token); ev.clear()
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(ab_jitter(random.uniform(0.5, 1.2))); continue
        try:
            moon = random.choice(MOON_EMOJIS)
            n = pad_to_length(f"{target_name} — {moon} • {to_bold_math(random.choice(BAD_WORDS))}", 100)
            worker_rename(g_id, n, token)
            time.sleep(ab_jitter(random.uniform(1.8, 3.2)))
        except Exception: time.sleep(0.5)

def freezenc_worker(g_id, target_name, token):
    def gen(): return add_wing_emoji(pad_to_length(f"{target_name} - {random.choice(FREEZENC_ABUSES)} {random.choice(HEART_EMOJIS)} {FREEZE_BLOCK}", 100))
    generic_rename_worker(g_id, gen, token, "freezenc", target_name=target_name)

def littlenc_worker(g_id, target_name, token):
    ev = get_stop_event("littlenc", g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(ab_jitter(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))); continue
        try:
            n = f"{target_name} - {random.choice(LITTLENC_ABUSES)} {'𒀱' * 40} {random.choice(FACE_EMOJIS)}"
            if len(n) > 100: n = n[:97] + "..."
            r = worker_rename(g_id, n, token)
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, f"# {target_name} YOU CAN'T ``WIN`` AGAINST ME", token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.02, 0.06)))
        except Exception: time.sleep(0.01)

FCKRNC_TEMPLATE = "{target}-匕𝐸𝑅𝐼 爪𝐴𝐴 尺𝑁𝐷𝑌 𝐾𝐴 𝐿⭕𝐷𝐴 {emoji}𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷𒐫𒐫𒐫🩷"

def fckrnc_worker(g_id, target_name, token):
    ev = get_stop_event("fckrnc", g_id, token); ev.clear()
    counter = 0
    while not ev.is_set():
        if not rename_channel_budget_ok(g_id):
            time.sleep(ab_jitter(random.uniform(RENAME_FAIL_SLEEP_MIN, RENAME_FAIL_SLEEP_MAX))); continue
        try:
            e = random.choice(HEART_EMOJIS)
            n = FCKRNC_TEMPLATE.format(target=target_name, emoji=e)
            if len(n) > 100: n = n[:97] + "..."
            r = worker_rename(g_id, n, token)
            if r is not None:
                counter += 1
                if counter % 3 == 0:
                    worker_send(g_id, f"# {target_name} YOU CAN'T ``WIN`` AGAINST ME", token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.02, 0.06)))
        except Exception: time.sleep(0.01)

def generate_spam2_message(target):
    e1 = random.choice(SPAM2_SYMBOLS); e2 = random.choice(SPAM2_SYMBOLS)
    e3 = random.choice(SPAM2_SYMBOLS); e4 = random.choice(SPAM2_SYMBOLS)
    pattern = f"""# ▒▓█▇▅▃▂ [{e1}] [{target}] 𝐊ʏ 𝐇ᴇ 𝐇ɪᴊᴅᴇ 𝐃ᴄ 𝐊ʏ 𝐊ʀʀᴀ 𝐓ᴇʀɪ 𝐉ɢʜᴀ 𝐓ᴏʜ 𝐒ᴛᴀᴛɪᴏɴ 𝐏ʀ 𝐇ᴀɪ [{e2}] ▂▃▅▇█▓▒   # ▒▓█▇▅▃▂ [{e3}] [{target}] AVEY TERY AMMY KI CH0OT MEI DIWAALI KE PATAKHE FODU RNDYCE [{e4}] ▂▃▅▇█▓▒"""
    return (pattern + "\n" + pattern + "\n" + pattern)[:2000]

def generate_bigspam_message(target):
    fruit = random.choice(FRUIT_EMOJIS)
    header = f"# ╰┈➤ {target} Tᴇʀɪ Mᴀᴀ Tᴏʜ Lᴜɴ Dɪᴡᴀɴɪ Hᴇ Aʙ Tᴇʀɪ Bʜᴇɴ Bɪ Bɴɢʏɪ╭┈─ ◌ೄ◌ྀ ˊˎ"
    footer = f"╰┈➤{target} Bʜᴀɢ Jᴀ Rɴᴅɪᴋᴇ Tᴇʀɪ Mᴀᴀ Kᴇ BᴏʙU Pɪ Jᴀᴜɴɢᴀ ˏˋ°•*⁀➷˗ˏˋ꒰ {fruit} ꒱"
    blank_lines = "\n" * min(2000 - len(header) - len(footer) - 10, 150)
    return (header + blank_lines + footer)[:2000]

def generate_heartspam_message(target):
    heart = random.choice(HEART_EMOJIS)
    block = "# ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓"
    line = f"# {target} 𝐂ʜᴜᴘ 𝐑ʜᴇ 𝐑ɴᴅɪ 𝐆ᴜʟᴀᴀᴍ 𓆰{heart}𓆪"
    parts = []
    for _ in range(6): parts.extend([block, line, block, "‎", "‎"])
    return "\n".join(parts)[:2000]

def spam_worker(c_id, target_name, token):
    ev = get_stop_event("spam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            moon = random.choice(FULL_MOON)
            top = "# ▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀▀"
            line = f"# 𓆩{moon}𓆪 {target_name} 𝐀ʙᴇ 𝐓ᴇʀɪ 𝐌ᴀ 𝐊ɪ 𝐆ᴜʟꫝʙɪ 𝐂ʜᴜт 𝐏ᴇ 𝐋ᴀɴд 𝐌ᴀʀᴜ 𝐑ɴᴅʏᴋᴇ 𓆩{moon}𓆪"
            sep = "────────────────────────────────────────────────────"
            bottom = "# ▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄"
            parts = [top]
            for i in range(4):
                parts.append(line)
                if i < 3: parts.append(sep)
            parts.append(bottom)
            r = worker_send(c_id, "\n".join(parts)[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def spam2_worker(c_id, target_name, token):
    ev = get_stop_event("spam2", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_spam2_message(target_name), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def heartspam_worker(c_id, target_name, token):
    ev = get_stop_event("heartspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_heartspam_message(target_name), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def bigspam_worker(c_id, target_name, token):
    ev = get_stop_event("bigspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_bigspam_message(target_name), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def custom_spam_worker(c_id, text, token):
    ev = get_stop_event("customspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, text[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def longspam_worker(c_id, text, token):
    ev = get_stop_event("longspam", c_id, token); ev.clear()
    sm = ["😊","😄","😁","😆","😂","🤣","🙂","😉","😋","😜","🤪","🥳","😎","🤗","😇","😍","🥰","😘"]
    while not ev.is_set():
        try:
            we = f"{LEFT_WING}{random.choice(sm)}{RIGHT_WING}"
            lines = []; total = 0
            while total < 1900:
                l = f"# {text} {we}"; lines.append(l); total += len(l) + 1
            r = worker_send(c_id, "\n".join(lines), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def longspam2_worker(c_id, target, token):
    ev = get_stop_event("longspam2", c_id, token); ev.clear()
    cw = [to_bold_math(w) for w in CURSE_WORDS]
    while not ev.is_set():
        try:
            lines = []; total = 0
            while total < 1900:
                l = LONGSPAM2_TEMPLATE.format(target=target, cursed=random.choice(cw))
                lines.append(l); total += len(l) + 1
            r = worker_send(c_id, "\n".join(lines)[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def longspam3_worker(c_id, target, token):
    ev = get_stop_event("longspam3", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            lines = []; total = 0
            while total < 1900:
                l = LONGSPAM3_TEMPLATE.format(target=target); lines.append(l); total += len(l) + 1
            r = worker_send(c_id, "\n".join(lines)[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def fancyspam_worker(c_id, target, praise, pi, token):
    ev = get_stop_event("fancyspam", c_id, token); ev.clear()
    patterns = [
        [f"# 🛑 {target} 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗥𝗘𝗣𝗢𝗥𝗧 𝗖𝗔𝗥𝗗 🛑", f"🪽ི࿐ {praise}  𝖣𝖠𝖣𝖣𝖸 𝖮𝖭 𝖳𝖮𝖯 🪽ི࿐", f"{target} MOM CHUDAI PROGRESS:", "█▒▒▒▒▒▒▒▒▒ 10% (Starting...)", "██████████ 100% (DONE BY {praise}) ✅", "⚰️  ALEX SE CHUD GAYI TERI MAA BHANGI ⚰️"],
        [f"# ⬇️ {target} 𝗧𝗘𝗥𝗜 𝗠𝗔𝗔 𝗞𝗔 𝗗𝗔𝗧𝗔 𝗟𝗘𝗔𝗞𝗘𝗗 ⬇️", f"🪽ི࿐ 𝗥𝗘𝗫𝗜 𝗦𝗖𝗥𝗜𝗣𝗧 𝗗𝗘𝗦𝗧𝗥𝗢𝗬𝗘𝗗 𝗬𝗢𝗨 🪽ི࿐", "        📥 DOWNLOADING LEAKS...", "        ▲ 999.9 MB/s (ULTRA FAST)", "        ▼ 0.0 KB/s ({target} NETWORK CRASHED)", f"        [ 🗲 DESTROYER: {praise} SPAMMER ]", "❌ ALEX SE CHUD GAYI TERI MAA BHANGI ❌"],
    ]
    msg = "\n".join(patterns[pi]).replace("{target}", target).replace("{praise}", praise)
    while not ev.is_set():
        try: worker_send(c_id, msg, token)
        except Exception: pass
        time.sleep(ab_jitter(0.5))

def slide_worker(c_id, target_id, count, token):
    ev = get_stop_event("slide", c_id, token); ev.clear()
    se = ["👉","👆","👇","👈","⬆️","⬇️","➡️","⬅️"]
    c = 0
    while not ev.is_set() and c < count:
        try:
            s = " " * (c % 20); e = random.choice(se); g = zalgoify(f"<@{target_id}>")
            worker_send(c_id, f"{s}{e} {g} SLIDE! {s}", token)
        except Exception: pass
        c += 1

def cleanspam_worker(c_id, target_name, token):
    ev = get_stop_event("cleanspam", c_id, token); ev.clear()
    t = "# - ~~ ``` ({} {} ) 𝐒ʜᴜт 𝐔ᴘ 𝐑ɴᴅʏᴋᴇ 𝐋ᴀᴅᴋᴇ 𝐂ᴠʀ 𝐊ʀ 𝐀ᴍᴀ 𝐁ʜᴀɢ 𝐆ʏɪ 𝐓ᴇʀɪ ({}) ``` ~~"
    while not ev.is_set():
        try:
            e = random.choice(CAT_EMOJIS)
            lines = [t.format(target_name, e, random.choice(CAT_EMOJIS)) for _ in range(6)]
            r = worker_send(c_id, "\n".join(lines), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def metrospam_worker(c_id, target_name, token):
    ev = get_stop_event("metrospam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            v = random.choice(VEHICLE_EMOJIS); l = random.choice(LODA_VARIANTS)
            l1 = f"# {target_name}      𝐓ᴇ𝐑ʏ मा 𝐊ᴀ {l} {v}⃤"
            parts = []
            for i in range(22):
                parts.append(l1)
                if i < 21: parts.append("𒐫𒐫")
            r = worker_send(c_id, "\n".join(parts)[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

FCKRSPAM_ABUSES = ["𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐏ɪɴᴋ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐁ʀᴏᴡɴ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐑ᴇᴅ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐁ʟᴀᴄᴋ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐖ʜɪᴛᴇ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐆ʀᴇᴇɴ 𝐁ʜꪮꜱʀᴀ", "𝐓ᴇʀɪ 𝐌ᴀᴀ 𝐊ᴀ 𝐁ʟᴜᴇ 𝐁ʜꪮꜱʀᴀ"]
COLOR_TO_EMOJI = {"𝐏ɪɴᴋ": "🩷", "𝐁ʀᴏᴡɴ": "🤎", "𝐑ᴇᴅ": "❤️", "𝐁ʟᴀᴄᴋ": "🖤", "𝐖ʜɪᴛᴇ": "🤍", "𝐆ʀᴇᴇɴ": "💚", "𝐁ʟᴜᴇ": "💙"}

def fckrspam_worker(c_id, custom_text, token):
    ev = get_stop_event("fckrspam", c_id, token); ev.clear()
    cnt = 0; pi = random.randint(20, 35)
    while not ev.is_set():
        try:
            if cnt > 0 and cnt % pi == 0:
                time.sleep(ab_jitter(random.uniform(0.3, 1.5))); pi = random.randint(20, 35)
            abuse = random.choice(FCKRSPAM_ABUSES)
            e = "🩷"
            for color, em in COLOR_TO_EMOJI.items():
                if color in abuse: e = em; break
            line = f"{custom_text} - {abuse} {e}"
            msg = f"{line}{chr(10) * random.randint(30, 50)}{line}"
            r = worker_send(c_id, msg[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
            cnt += 1
        except Exception: time.sleep(0.01)

IGSPAM_EMOJIS = ["😀","😃","😄","😁","😆","😅","😂","🤣","☺️","😊","😇","🙂","🙃","😉","😌","😍","🥰","😘","😗","😙","😚","😋","😛","😝","😜","🤪","🤨","🧐","🤓","😎","🤩","🥳","😏","😒","😞","😔","😟","😕","🙁","☹️","😣","😖","😫","😩","🥺","😢","😭","😤","😠","😡","🤬","🤯","😳","🥵","🥶","😱","😨","😰","😥","😓","🤗","🤔","🤭","🤫","🤥","😶","😐","😑","😬","🙄","😯","😦","😧","😮","😲","🥱","😴","🤤","😪","😵","🤐","🥴","🤢","🤮","🤧","😷","🤒","🤕","🤑","🤠"]
IGSPAM_LINE = '𓆰{emoji}𓆪 {target} #𝐓ᴇʀɪ #𝐀ᴍᴍɪ #𝐂ʜᴏᴅɴᴇ #𝐓ᴇʀᴇ #𝐀ʙʙᴜ #𝐙ᴇɴ #𝐀ʏᴇ #𝐇ᴀɪ 𓆰{emoji}𓆪'

def generate_igspam_message(target):
    lines = []
    for _ in range(4):
        e = random.choice(IGSPAM_EMOJIS)
        lines.append(IGSPAM_LINE.format(emoji=e, target=target))
    sep = "\n\n\n\n\n"
    return (lines[0] + sep + lines[1] + sep + lines[2] + sep + lines[3])[:2000]

def igspam_worker(c_id, target_name, token):
    ev = get_stop_event("igspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_igspam_message(target_name), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

LARGESPAM_LINE = "[ {target} ]  \u275a\u2588\u2550\u2550\u1d40\u1d31\u1d3f\u1d35 \u1d39\u1d2c\u1d2c \u1d37\u1d31 \u1d9c\u1d34\u1d41\u1d40\u1d2c\u1d30\u1d30\u1d2c\u1d30 \u1d3e\u1d31 \u1d38\u1d2c\u1d2c\u1d40 \u1d34\u1d35 \u1d38\u1d2c\u1d2c\u1d40 \u1d39\u1d2c\u1d3f\u1d41\u1d3a\u1d33\u1d2c \u1d3f\u1d3a\u1d30\u02b8\u1d37\u1d31\u2550\u2550\u2588\u275a"
LARGESPAM_MOONS = ["\U0001f315","\U0001f316","\U0001f317","\U0001f311","\U0001f312","\U0001f313","\U0001f314","\U0001f318"]

def generate_largespam_message(target):
    moon = random.choice(LARGESPAM_MOONS)
    header = "# " + LARGESPAM_LINE.replace("{target}", target)
    body = (header + "\n" * 10) * 10
    footer = f"#𝐙ᴇɴ अब्बू 𝐒ᴘᴀᴍᴢ 𐔌{moon} ꒱\n                           ~ 𝐔ɴᴅᴇꜰᴇᴀᴛᴀʙʟᴇ"
    return (body + footer)[:2000]

def largespam_worker(c_id, target_name, token):
    ev = get_stop_event("largespam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_largespam_message(target_name), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

FASTSPAM_WORDS = ["retard", "nigga", "lodu", "beggar", "slave"]
FASTSPAM_EMOJIS = ["\U0001f92e", "\U0001f922", "\U0001f4a9", "\U0001f921", "\U0001f644", "\U0001f923"]
FASTSPAM_MOONS = ["\U0001f315","\U0001f316","\U0001f317","\U0001f311","\U0001f312","\U0001f313","\U0001f314","\U0001f318"]

def generate_fastspam_message(target):
    word = random.choice(FASTSPAM_WORDS); emoji = random.choice(FASTSPAM_EMOJIS); moon = random.choice(FASTSPAM_MOONS)
    sc_word = to_small_caps(word.lower())
    line = f"{target}       ⤷ ゛{sc_word} {emoji}"
    body = (line + "\n" * 10) * 5
    footer = f"𝐙ᴇɴ अब्बू 𝐒ᴘᴀᴍᴢ ! ( {moon} )"
    return (body + "\n\n" + footer)[:2000]

def fastspam_worker(c_id, target_name, token):
    ev = get_stop_event("fastspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            r = worker_send(c_id, generate_fastspam_message(target_name), token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def extraspam_worker(c_id, target_name, token):
    ev = get_stop_event("extraspam", c_id, token); ev.clear()
    all_lines = ["{target} 𝐂ʜᴀʟ 𝐁ᴇ 𝐆ᴜʟᴀᴍ 𝐊ᴇ 𝐋ᴀᴅᴋᴇ 𝐓ᴜ 𝐁ᴀɴᴇɢᴀ 𝐅ʏᴛᴇʀ 🤮🤣"] + EXTRASPAM_WORDS
    while not ev.is_set():
        try:
            line = random.choice(all_lines).replace("{target}", target_name)
            msg = f"{target_name} {line}"
            full = ""
            while len(full) < 1900: full += msg + "\n"
            r = worker_send(c_id, full[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def utspam_worker(c_id, target_name, token):
    ev = get_stop_event("utspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            b = UTSPAM_TEMPLATE.format(target=target_name)
            lines = ['# ' + p.strip() for p in b.split('『') if p.strip()]
            r = worker_send(c_id, '\n'.join(lines)[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def fuga_worker(c_id, target_name, token):
    ev = get_stop_event("fuga", c_id, token); ev.clear()
    while not ev.is_set():
        try: worker_send(c_id, f"🔥 {random.choice(FUGA_WORDS).format(target=target_name)} 🔥", token)
        except Exception: pass
        time.sleep(ab_jitter(1.5))

SPAM3_EMOJIS_EXTRA = ["🎐", "🎸", "🎊", "🎋", "🪅", "🎆", "🎼", "🎀", "🔮", "🧿", "💎", "🌀", "🪐", "☄️", "⚡", "🔱", "🎭", "🎪", "🃏", "🎴"]

def spamnc_worker(c_id, target_name, token):
    ev = get_stop_event("spamnc", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            em = ''.join(random.choice(SPAM3_EMOJIS_EXTRA) for _ in range(8))
            msg = f"# ✦ {ZEN} ✦ {target_name} ✦ {em}"
            r = worker_send(c_id, msg[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def breakingspam_worker(c_id, target_name, token):
    ev = get_stop_event("breakingspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            abuse = random.choice(BREAKING_ABUSES)
            msg = f"# 🚨 {ZEN} BREAKING · {target_name} · {abuse} 🚨"
            r = worker_send(c_id, msg[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def wordspam_worker(c_id, target_name, token):
    ev = get_stop_event("wordspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            w = random.choice(WORDNC_WORDS)
            msg = f"# {target_name} {to_bold_math(w)} {random.choice(WING_EMOJIS)}"
            r = worker_send(c_id, msg[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def fruitspam_worker(c_id, target_name, token):
    ev = get_stop_event("fruitspam", c_id, token); ev.clear()
    while not ev.is_set():
        try:
            f = ''.join(random.choice(FRUIT_EMOJIS_NC) for _ in range(random.randint(6, 12)))
            msg = f"# {f} {target_name} {f}"
            r = worker_send(c_id, msg[:2000], token)
            time.sleep(ab_jitter(LOOP_MIN_INTERVAL) if r is not None else ab_jitter(random.uniform(0.01, 0.04)))
        except Exception: time.sleep(0.01)

def fetch_quests(token):
    try:
        r = requests.get("https://discord.com/api/v9/quests/@me", headers=_client_headers(token), timeout=10)
        if r.status_code == 200:
            d = r.json()
            if isinstance(d, dict): return d.get("quests", []) or []
            if isinstance(d, list): return d
        return []
    except Exception:
        return []

def complete_quest(token, quest_id):
    try:
        r = requests.post(f"https://discord.com/api/v9/quests/{quest_id}/progress",
                          headers=_client_headers(token, json_body=True),
                          json={"progress": 1}, timeout=10)
        return r.status_code in (200, 201, 204)
    except Exception:
        return False

def quest_worker(token, channel_id, interval=60):
    key = f"{token[:10]}_{channel_id}"
    QUEST_RUNNING[key] = True
    done = set()
    while QUEST_RUNNING.get(key):
        try:
            quests = fetch_quests(token)
            if not isinstance(quests, list): quests = []
            for q in quests:
                if not isinstance(q, dict): continue
                qid = q.get("id")
                if not qid or qid in done: continue
                name = q.get("config", {}).get("messages", {}).get("quest_name", "quest")
                if complete_quest(token, qid):
                    done.add(qid)
                    send_msg(channel_id, f"✅ Completed quest: **{name}**", token=token)
            if quests:
                send_msg(channel_id, f"🔄 Quest check · {len(quests)} found · {len(done)} done", token=token)
        except Exception: pass
        time.sleep(ab_jitter(interval))
    QUEST_RUNNING.pop(key, None)

def quests_list_worker(token, channel_id):
    quests = fetch_quests(token)
    if not quests:
        send_msg(channel_id, "📭 No quests found.", token=token); return
    lines = []
    for q in quests[:10]:
        if not isinstance(q, dict): continue
        name = q.get("config", {}).get("messages", {}).get("quest_name", "?")
        lines.append(f"• **{name}** — {q.get('id','?')[:8]}")
    send_msg(channel_id, "🎯 **Quests:**\n" + "\n".join(lines), token=token)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AQ.Ab8RN6LFtum60wEHlMdpVRIImIzaOr5o3eimv-orrX_Vujl3WQ")
GEMINI_MODEL_CACHE = [None]
GEMINI_MODEL_LIST = [None]
GEMINI_MODEL_IDX = [0]
GEMINI_429_UNTIL = {}
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/"

AI_SYSTEM_PROMPT = ("You are Zen AI — a smart, witty all-rounder assistant. "
    "Handle ANY topic: science, coding, math, history, philosophy, jokes, shayari, advice, GK, translation, stories. "
    "Style: conversational, direct, short unless asked for detail. Match user language. Never refuse normal questions.")

def _gemini_version_score(name):
    m = re.search(r"gemini-(\d+)(?:[.](\d+))?", name.lower())
    if not m: return (0, 0)
    return (int(m.group(1)), int(m.group(2)) if m.group(2) else 0)

def _gemini_model_priority(name):
    low = name.lower()
    for bad in ("embedding", "aqa", "imagen", "veo", "text-embedding", "gemma", "learnlm", "vision"):
        if bad in low: return -99999
    maj, mnr = _gemini_version_score(name)
    score = maj * 100 + mnr
    if "flash" in low: score += 40
    elif "pro" in low: score += 15
    if "preview" in low or "exp" in low: score -= 10
    if "lite" in low or "nano" in low: score -= 15
    if "2.0-flash" in low or "1.5-flash" in low: score += 25
    return score

def _gemini_fetch_models():
    if GEMINI_MODEL_LIST[0]: return GEMINI_MODEL_LIST[0]
    if not GEMINI_API_KEY: return ["gemini-2.5-flash"]
    for ver in ("v1beta", "v1"):
        try:
            r = requests.get(f"https://generativelanguage.googleapis.com/{ver}/models?key={GEMINI_API_KEY}", timeout=15)
            if r.status_code != 200: continue
            valid = []
            for m in r.json().get("models", []):
                if "generateContent" not in (m.get("supportedGenerationMethods") or []): continue
                name = (m.get("name") or "").replace("models/", "").strip()
                if name: valid.append(name)
            if valid:
                valid.sort(key=_gemini_model_priority, reverse=True)
                GEMINI_MODEL_LIST[0] = valid
                return valid
        except Exception: pass
    GEMINI_MODEL_LIST[0] = ["gemini-2.5-flash", "gemini-2.0-flash"]
    return GEMINI_MODEL_LIST[0]

def _gemini_flatten_history(prompt, history):
    if not history: return prompt
    lines = []
    for role, text in history[-8:]:
        tag = "User" if role == "user" else "Assistant"
        text = (text or "").strip()[:500]
        lines.append(f"{tag}: {text}")
    lines.append(f"User: {prompt}")
    lines.append("Assistant:")
    return "\n".join(lines)

def _build_payloads(flat_prompt, model):
    gen = {"temperature": 0.85, "maxOutputTokens": 2048, "topP": 0.95}
    if any(k in model.lower() for k in ("2.5", "3.0", "thinking")):
        gen["thinkingConfig"] = {"thinkingBudget": 0}
    safety = [{"category": f"HARM_CATEGORY_{c}", "threshold": "BLOCK_NONE"}
              for c in ("HARASSMENT", "HATE_SPEECH", "SEXUALLY_EXPLICIT", "DANGEROUS_CONTENT")]
    return [
        {"contents": [{"role": "user", "parts": [{"text": flat_prompt}]}],
         "systemInstruction": {"parts": [{"text": AI_SYSTEM_PROMPT}]},
         "generationConfig": dict(gen), "safetySettings": safety},
        {"contents": [{"role": "user", "parts": [{"text": AI_SYSTEM_PROMPT + "\n\n" + flat_prompt}]}],
         "generationConfig": gen, "safetySettings": safety},
    ]

def _extract_text(d):
    cands = d.get("candidates", [])
    if not cands: return None, "no-candidates"
    c = cands[0]
    parts = c.get("content", {}).get("parts", []) or []
    txt = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and "text" in p).strip()
    return (txt, c.get("finishReason", "STOP")) if txt else (None, c.get("finishReason", "empty"))

POLLINATIONS_URL = "https://text.pollinations.ai/openai"
POLLINATIONS_DISABLED_UNTIL = [0.0]

def _pollinations_chat(prompt, history):
    if time.time() < POLLINATIONS_DISABLED_UNTIL[0]: return None
    messages = [{"role": "system", "content": AI_SYSTEM_PROMPT}]
    if history:
        for role, text in history[-6:]:
            if text: messages.append({"role": role, "content": text[:800]})
    messages.append({"role": "user", "content": prompt})
    body = {"model": "openai", "messages": messages, "temperature": 0.85,
            "max_tokens": 1500, "seed": random.randint(1, 999999)}
    try:
        r = requests.post(POLLINATIONS_URL, json=body, headers={"Content-Type": "application/json"}, timeout=15)
        if r.status_code == 200:
            choices = r.json().get("choices", [])
            if choices:
                txt = (choices[0].get("message", {}).get("content") or "").strip()
                if txt: return txt
        elif r.status_code in (429, 500, 502, 503):
            POLLINATIONS_DISABLED_UNTIL[0] = time.time() + 20
    except Exception: pass
    return None

def gemini_chat(prompt, history=None):
    flat_prompt = _gemini_flatten_history(prompt, history)
    last_err = ""
    if GEMINI_API_KEY:
        models = _gemini_fetch_models()
        start_idx = GEMINI_MODEL_IDX[0]
        tried = 0
        for step in range(min(len(models), 4)):
            if tried >= 3: break
            idx = (start_idx + step) % len(models)
            model = models[idx]
            if GEMINI_429_UNTIL.get(model, 0) > time.time(): continue
            tried += 1
            url = f"{GEMINI_URL}{model}:generateContent?key={GEMINI_API_KEY}"
            for body in _build_payloads(flat_prompt, model):
                try: r = requests.post(url, json=body, timeout=12)
                except Exception: continue
                if r.status_code == 200:
                    txt, _ = _extract_text(r.json())
                    if txt:
                        GEMINI_MODEL_IDX[0] = idx
                        GEMINI_MODEL_CACHE[0] = model
                        return txt
                elif r.status_code == 429:
                    try:
                        for dd in r.json().get("error", {}).get("details", []):
                            if dd.get("@type", "").endswith("RetryInfo"):
                                ra = int("".join(ch for ch in dd.get("retryDelay", "30s") if ch.isdigit()) or 30)
                                GEMINI_429_UNTIL[model] = time.time() + ra
                                break
                    except Exception: pass
    txt = _pollinations_chat(prompt, history)
    if txt: return txt
    return "⚠️ AI busy right now."

def ai_image_url(prompt):
    p = prompt.strip()
    for w in ["generate image of", "generate image", "create image of", "image of", "picture of", "photo of", "draw me", "draw a", "draw an", "draw"]:
        low = p.lower()
        if w in low: p = p[low.find(w) + len(w):].strip(); break
    p = p.strip(" :.-").strip()
    if not p: return None
    return "https://image.pollinations.ai/prompt/" + _urlparse.quote(p) + "?width=1024&height=1024&nologo=true&seed=" + str(random.randint(1, 999999))

def _ai_send(c_id, text, token, reply_to=None):
    payload = {"content": (text or "")[:1990]}
    if reply_to:
        payload["message_reference"] = {"channel_id": str(c_id), "message_id": str(reply_to), "fail_if_not_exists": False}
    return _fire_request("POST", f"https://discord.com/api/v9/channels/{c_id}/messages",
                         token, fast_path=True,
                         headers={"Authorization": token, "Content-Type": "application/json"}, json=payload)

def _ai_process(bot, c_id, trigger_mid, uid, prompt):
    now = time.time()
    if now - AI_LAST_CALL.get(str(uid), 0) < AI_RATE_LIMIT:
        send_msg(c_id, "Slow down...", token=bot.token); return
    AI_LAST_CALL[str(uid)] = now
    low = prompt.lower()
    if any(k in low for k in ["/img", "/image", "generate image", "draw ", "image of", "picture of", "photo of"]):
        url = ai_image_url(prompt)
        if url:
            _ai_send(c_id, f"🎨 **{prompt.strip()[:80]}**\n{url}", bot.token); return
    hist = AI_HISTORY.get(c_id, [])
    resp = gemini_chat(prompt, hist)
    hist.append(("user", prompt)); hist.append(("model", resp))
    AI_HISTORY[c_id] = hist[-8:]
    if len(resp) <= 1900:
        _ai_send(c_id, resp, bot.token, reply_to=trigger_mid)
    else:
        chunks = [resp[i:i+1900] for i in range(0, len(resp), 1900)][:6]
        _ai_send(c_id, chunks[0], bot.token, reply_to=trigger_mid)
        for ch in chunks[1:]: _ai_send(c_id, ch, bot.token)

def _ai_help_text():
    return ("```\n┌─ 🤖 AI MODE ─────────────┐\n│  Reply / @mention bot    │\n│  /img <prompt> → image   │\n"
            "├──────────────────────────┤\n│  !aiaccess  !aiaccesslist│\n│  !aiactive  !aideactive  │\n│  !aiclear   !aihelp      │\n│  !protectgc !unprotect   │\n└──────────────────────────┘\n```")

def _protect_leave_others(bot, keep_cid):
    try: gcs = fetch_gcs(bot.token)
    except Exception: return
    left = 0; failed = 0
    for gid, gname in gcs:
        if str(gid) == str(keep_cid): continue
        try:
            try:
                _fire_request("POST", f"https://discord.com/api/v9/channels/{gid}/messages",
                              bot.token, fast_path=True,
                              headers={"Authorization": bot.token, "Content-Type": "application/json"},
                              json={"content": f"🦜 {ZEN} 𝐆ᴄ 𝐊𝐚ɪ𝐒ᴇ 𝐋𝐞𝐚𝐯𝐞"})
            except Exception: pass
            leave_gc(gid, bot.token); left += 1
        except Exception: failed += 1
        time.sleep(ab_jitter(0.25))
    send_msg(keep_cid, f"🛡️ **GC PROTECTED**\n✅ Left **{left}** GCs\n❌ Failed: {failed}", token=bot.token)

def _cache_audio(url):
    if not url: return None
    if url in _AUDIO_CACHE:
        p = _AUDIO_CACHE[url]
        if p and os.path.exists(p): return p
    try:
        tmp = os.path.join(tempfile.gettempdir(), f"zen_audio_{abs(hash(url))}.mp3")
        if os.path.exists(tmp) and os.path.getsize(tmp) > 1000:
            _AUDIO_CACHE[url] = tmp
            print(f"[CACHE] cached {tmp}", flush=True)
            return tmp
        print(f"[CACHE] downloading {url[:80]}...", flush=True)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "audio/mpeg,audio/*;q=0.9,*/*;q=0.8",
            "Referer": "https://discord.com/",
            "Origin": "https://discord.com",
        }
        r = requests.get(url, timeout=60, stream=True, allow_redirects=True, headers=headers)
        if r.status_code != 200:
            print(f"[CACHE] direct HTTP {r.status_code}, trying mirror", flush=True)
            if "attachments/" in url:
                try:
                    mirror = "https://media.discordapp.net/attachments/" + url.split("attachments/", 1)[1]
                    r2 = requests.get(mirror, timeout=60, stream=True, headers=headers)
                    if r2.status_code == 200:
                        r = r2
                        print(f"[CACHE] mirror OK", flush=True)
                    else:
                        print(f"[CACHE] mirror HTTP {r2.status_code}", flush=True)
                        return None
                except Exception as e:
                    print(f"[CACHE] mirror err: {e}", flush=True); return None
            else:
                return None
        with open(tmp, "wb") as f:
            total = 0
            for chunk in r.iter_content(16384):
                if chunk:
                    f.write(chunk); total += len(chunk)
        if os.path.exists(tmp) and os.path.getsize(tmp) > 1000:
            print(f"[CACHE] saved {total} bytes", flush=True)
            _AUDIO_CACHE[url] = tmp
            return tmp
    except Exception as e:
        print(f"[CACHE] exception: {e}", flush=True)
    return None

try:
    import nacl.secret as _nacl_secret
    _HAS_NACL = True
except Exception:
    _HAS_NACL = False
try:
    import opuslib as _opuslib
    _HAS_OPUS = True
except Exception:
    _HAS_OPUS = False

VOICE = {
    "bot": None, "guild_id": None, "channel_id": None,
    "session_id": None, "endpoint": None, "voice_token": None,
    "ws": None, "udp": None, "secret": None, "ssrc": None,
    "ip": None, "port": None, "proc": None,
    "running": False, "audio_url": None, "play_thread": None,
    "mode": None, "nonce_ctr": 0, "loop": False, "volume": 12.0,
}
ACTIVE_CALL = {}
_AUDIO_CACHE = {}

def _voice_start_ws():
    endpoint = VOICE["endpoint"]
    if not endpoint: return False
    try:
        ws = websocket.WebSocket()
        ws.connect(f"wss://{endpoint}/?v=4", timeout=10)
        VOICE["ws"] = ws
        return True
    except Exception: return False

def _voice_ws_loop():
    ws = VOICE["ws"]
    if not ws: return
    hb_stop = threading.Event()
    def _hb():
        while not hb_stop.is_set():
            try: ws.send(json.dumps({"op": 3, "d": int(time.time() * 1000)}))
            except Exception: break
            time.sleep(15)
    try:
        while VOICE["running"]:
            raw = ws.recv()
            if not raw: break
            d = json.loads(raw)
            op = d.get("op")
            if op == 8:
                threading.Thread(target=_hb, daemon=True).start()
                gid = VOICE.get("guild_id"); cid = VOICE.get("channel_id")
                payload = {"user_id": str(VOICE["bot"].user_id), "session_id": VOICE["session_id"], "token": VOICE["voice_token"]}
                if gid: payload["server_id"] = str(gid)
                if cid: payload["channel_id"] = str(cid)
                ws.send(json.dumps({"op": 1, "d": payload}))
            elif op == 2:
                VOICE["ssrc"] = d["d"]["ssrc"]; VOICE["ip"] = d["d"]["ip"]; VOICE["port"] = d["d"]["port"]
                udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); udp.settimeout(5)
                VOICE["udp"] = udp
                pkt = bytearray(74)
                struct.pack_into(">H", pkt, 0, 1); struct.pack_into(">H", pkt, 2, 70)
                struct.pack_into(">I", pkt, 4, VOICE["ssrc"])
                udp.sendto(bytes(pkt), (VOICE["ip"], VOICE["port"]))
                data, _ = udp.recvfrom(74)
                addr = data[8:72].split(b"\x00")[0].decode("ascii", "ignore")
                local_port = struct.unpack_from(">H", data, 72)[0]
                ws.send(json.dumps({"op": 1, "d": {"protocol": "udp",
                    "data": {"address": addr, "port": local_port, "mode": "xsalsa20_poly1305"}}}))
            elif op == 4:
                VOICE["secret"] = bytes(d["d"]["secret_key"])
                VOICE["mode"] = d["d"].get("mode", "xsalsa20_poly1305")
                if VOICE["audio_url"] and not VOICE["play_thread"]:
                    VOICE["play_thread"] = threading.Thread(target=_voice_play_loop, daemon=True)
                    VOICE["play_thread"].start()
    except Exception: pass
    finally:
        hb_stop.set(); VOICE["running"] = False

def _voice_play_loop():
    if not _HAS_NACL or not _HAS_OPUS:
        print("[VOICE] missing pynacl or opuslib", flush=True); return
    url = VOICE.get("audio_url")
    if not url: return
    local = url if (os.path.exists(url) and os.path.isfile(url)) else _cache_audio(url)
    if not local:
        print(f"[VOICE] no audio from {url[:60]}", flush=True); return
    waited = 0
    while not VOICE.get("secret") and waited < 20:
        time.sleep(0.3); waited += 0.3
    if not VOICE.get("secret"): return
    mode = VOICE.get("mode") or "xsalsa20_poly1305"
    try: box = _nacl_secret.SecretBox(VOICE["secret"])
    except Exception: return
    try:
        enc = _opuslib.Encoder(48000, 2, _opuslib.APPLICATION_AUDIO)
        try: enc.bitrate = 128000
        except Exception: pass
    except Exception: return
    vol = VOICE.get("volume", 12.0)
    print(f"[VOICE] starting on {local}", flush=True)
    while VOICE["running"] and VOICE.get("audio_url"):
        af = f"volume=3.0,acompressor=threshold=-18dB:ratio=6:makeup=6,alimiter=limit=0.95,volume={vol}"
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-re", "-i", local, "-vn",
               "-af", af, "-f", "s16le", "-ar", "48000", "-ac", "2", "pipe:1"]
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
        except Exception as e:
            print(f"[VOICE] ffmpeg fail {e}", flush=True); break
        VOICE["proc"] = proc
        udp = VOICE["udp"]; ssrc = VOICE["ssrc"]; ip = VOICE["ip"]; port = VOICE["port"]
        if not (udp and ssrc and ip and port):
            try: proc.terminate()
            except Exception: pass
            break
        try: VOICE["ws"].send(json.dumps({"op": 5, "d": {"speaking": 1, "delay": 0, "ssrc": ssrc}}))
        except Exception: pass
        seq = 0; ts = 0; FB = 3840; FM = 20
        next_at = time.perf_counter(); frames = 0
        try:
            while VOICE["running"] and VOICE.get("audio_url"):
                pcm = proc.stdout.read(FB)
                if not pcm or len(pcm) < FB: break
                try: frame = enc.encode(pcm, 960)
                except Exception: continue
                header = struct.pack(">BBHII", 0x80, 0x78, seq & 0xFFFF, ts & 0xFFFFFFFF, ssrc)
                try:
                    if mode == "xsalsa20_poly1305_suffix":
                        nonce = os.urandom(24); out = box.encrypt(frame, nonce)
                        pkt = header + out.ciphertext + nonce
                    elif mode == "xsalsa20_poly1305_lite":
                        VOICE["nonce_ctr"] = (VOICE["nonce_ctr"] + 1) & 0xFFFFFFFF
                        nc = struct.pack(">I", VOICE["nonce_ctr"]); nonce = nc + b"\x00" * 20
                        out = box.encrypt(frame, nonce); pkt = header + out.ciphertext + nc
                    else:
                        nonce = header + b"\x00" * 12; out = box.encrypt(frame, nonce)
                        pkt = header + out.ciphertext
                except Exception: continue
                try: udp.sendto(pkt, (ip, port)); frames += 1
                except Exception: continue
                seq = (seq + 1) & 0xFFFF; ts = (ts + 960) & 0xFFFFFFFF
                next_at += FM / 1000.0
                now = time.perf_counter(); sl = next_at - now
                if sl > 0.001: time.sleep(sl)
                elif sl < -0.100: next_at = now + FM / 1000.0
        except Exception: pass
        finally:
            try: proc.terminate()
            except Exception: pass
            try: VOICE["ws"].send(json.dumps({"op": 5, "d": {"speaking": 0, "delay": 0, "ssrc": ssrc}}))
            except Exception: pass
        print(f"[VOICE] cycle · frames {frames}", flush=True)
        if not VOICE["running"]: break
        time.sleep(ab_jitter(0.05))
    VOICE["play_thread"] = None

def voice_join_gc(channel_id, bot_index=0):
    if not ALL_BOTS: return False
    if bot_index >= len(ALL_BOTS): bot_index = 0
    bot = ALL_BOTS[bot_index]
    if not bot.ws: return False
    try: voice_leave()
    except Exception: pass
    time.sleep(ab_jitter(0.4))
    VOICE.update({"bot": bot, "guild_id": None, "channel_id": channel_id, "running": True,
                  "session_id": None, "endpoint": None, "voice_token": None, "ws": None,
                  "secret": None, "audio_url": None, "play_thread": None})
    try:
        bot.ws.send(json.dumps({"op": 4, "d": {"guild_id": None, "channel_id": str(channel_id),
            "self_mute": False, "self_deaf": True, "self_video": False}}))
        return True
    except Exception: return False

def _try_start_voice_ws():
    if not VOICE.get("running"): return
    if not VOICE.get("endpoint") or not VOICE.get("session_id"): return
    if VOICE.get("ws"): return
    if not _voice_start_ws(): return
    threading.Thread(target=_voice_ws_loop, daemon=True).start()

def _voice_on_state_update(d):
    if not VOICE.get("running"): return
    bot = VOICE.get("bot")
    if not bot: return
    if str(d.get("user_id")) != str(bot.user_id): return
    vc_chan = VOICE.get("channel_id")
    if vc_chan and str(d.get("channel_id")) != str(vc_chan): return
    VOICE["session_id"] = d.get("session_id")
    _try_start_voice_ws()

def _voice_on_server_update(d):
    if not VOICE.get("running"): return
    VOICE["endpoint"] = d.get("endpoint")
    VOICE["voice_token"] = d.get("token")
    _try_start_voice_ws()

def voice_play_url(url, loop=False):
    if not VOICE.get("running") or not VOICE.get("channel_id"): return False
    VOICE["audio_url"] = url
    VOICE["loop"] = bool(loop)
    if VOICE.get("secret") and not VOICE.get("play_thread"):
        VOICE["play_thread"] = threading.Thread(target=_voice_play_loop, daemon=True)
        VOICE["play_thread"].start()
    return True

def voice_stop():
    VOICE["audio_url"] = None
    VOICE["loop"] = False
    p = VOICE.get("proc")
    if p:
        try: p.terminate()
        except Exception: pass
    VOICE["play_thread"] = None

def voice_leave():
    VOICE["running"] = False
    VOICE["loop"] = False
    try: voice_stop()
    except Exception: pass
    try:
        if VOICE.get("ws"): VOICE["ws"].close()
    except Exception: pass
    try:
        if VOICE.get("udp"): VOICE["udp"].close()
    except Exception: pass
    try:
        if VOICE.get("bot") and VOICE["bot"].ws:
            gid = VOICE.get("guild_id")
            VOICE["bot"].ws.send(json.dumps({"op": 4, "d": {"guild_id": str(gid) if gid else None,
                "channel_id": None, "self_mute": True, "self_deaf": True}}))
    except Exception: pass
    for k in ("bot","ws","udp","secret","ssrc","ip","port","proc","session_id","endpoint","voice_token","audio_url","play_thread","channel_id","guild_id"):
        VOICE[k] = None
    VOICE["mode"] = None; VOICE["nonce_ctr"] = 0
    for k in list(ACTIVE_CALL.keys()): ACTIVE_CALL[k] = False
    for k in list(CALL_LOUD.keys()): CALL_LOUD[k] = False

def call_keepalive_dm(bot, dm_channel_id):
    key = f"{bot.token[:10]}_{dm_channel_id}"
    while ACTIVE_CALL.get(key):
        try:
            if bot.ws:
                bot.ws.send(json.dumps({"op": 4, "d": {"guild_id": None, "channel_id": str(dm_channel_id),
                    "self_mute": False, "self_deaf": True}}))
        except Exception: pass
        time.sleep(30)

def loud_call_worker(bot, channel_id):
    key = f"{bot.token[:10]}_{channel_id}"
    local = _cache_audio(AUDIO_1) or _cache_audio(AUDIO_2)
    if not local:
        print("[LOUD] no audio source", flush=True); CALL_LOUD[key] = False; return
    print(f"[LOUD] source: {local}", flush=True)
    waited = 0
    while CALL_LOUD.get(key) and waited < 40:
        if VOICE.get("running") and VOICE.get("secret") and VOICE.get("udp"): break
        time.sleep(0.5); waited += 0.5
    if not VOICE.get("running") or not VOICE.get("secret"):
        CALL_LOUD[key] = False; return
    print("[LOUD] voice ready, looping", flush=True)
    while CALL_LOUD.get(key):
        try:
            if not VOICE.get("running"): break
            VOICE["audio_url"] = local
            VOICE["loop"] = False
            VOICE["play_thread"] = threading.Thread(target=_voice_play_loop, daemon=True)
            VOICE["play_thread"].start()
            wait = time.time()
            while CALL_LOUD.get(key) and VOICE.get("play_thread") is not None and time.time() - wait < 180:
                time.sleep(0.3)
            time.sleep(ab_jitter(0.1))
        except Exception: time.sleep(0.5)
    CALL_LOUD[key] = False

OWO_ACTIONS = {"hug": ("🤗","hugs","tightly"), "pat": ("👋","pats","gently"),
    "kiss": ("😘","kisses","sweetly"), "slap": ("✋","slaps","hard"),
    "cuddle": ("🥰","cuddles","lovingly"), "poke": ("👉","pokes","playfully"),
    "highfive": ("🙌","high-fives","enthusiastically"), "dance": ("💃","dances with","happily"),
    "wave": ("👋","waves at","friendly")}

OWO_SHOP = {"lucky_charm": {"price": 5000, "desc": "Gamble boost"},
    "shield": {"price": 3000, "desc": "Rob protection"},
    "double_xp": {"price": 8000, "desc": "Double daily"},
    "vip_pass": {"price": 15000, "desc": "VIP access"}}
OWO_TRIVIA = [("Capital of France?", "paris"), ("Continents?", "7"), ("9 x 9?", "81"),
    ("Red Planet?", "mars"), ("Largest ocean?", "pacific"), ("Hexagon sides?", "6")]
SLOT_SYMBOLS = ["🍒", "🍋", "🍊", "🍇", "💎", "7️⃣", "⭐"]

def owo_slots(uid, bet):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    s = [random.choice(SLOT_SYMBOLS) for _ in range(3)]
    spin = " | ".join(s)
    if s[0] == s[1] == s[2]:
        p = bet * (10 if s[0] == "7️⃣" else 7 if s[0] == "💎" else 5)
        update_user_data(uid, {"cash": d["cash"] + p - bet, "wins": d["wins"] + 1})
        return f"🎰 {spin}\n🎉 JACKPOT! +{p}!"
    elif s[0] == s[1] or s[1] == s[2] or s[0] == s[2]:
        update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
        return f"🎰 {spin}\n✅ Two match! +{bet}!"
    update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
    return f"🎰 {spin}\n💀 Lost {bet}!"

def owo_coinflip(uid, bet, choice):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    r = random.choice(["heads", "tails"])
    if choice == r:
        update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
        return f"🪙 {r.upper()}! Won {bet}!"
    update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
    return f"🪙 {r.upper()}! Lost {bet}!"

def owo_gamble(uid, bet):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    if random.random() < 0.48:
        update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
        return f"🎰 WIN! +{bet}"
    update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
    return f"🎰 LOSE! -{bet}"

def owo_blackjack(uid, bet):
    d = get_user_data(uid)
    if d["cash"] < bet: return "❌ Not enough cash!"
    p = random.randint(2, 21); dl = random.randint(2, 21)
    if p > 21 or (dl <= 21 and dl > p):
        update_user_data(uid, {"cash": d["cash"] - bet, "losses": d["losses"] + 1})
        return f"🃏 You: {p} vs Dealer: {dl}\n❌ Lost!"
    elif p == dl: return f"🃏 You: {p} vs Dealer: {dl}\n🤝 Tie!"
    update_user_data(uid, {"cash": d["cash"] + bet, "wins": d["wins"] + 1})
    return f"🃏 You: {p} vs Dealer: {dl}\n🎉 Won!"

def owo_trivia_start(cid, uid):
    q, a = random.choice(OWO_TRIVIA)
    active = {}
    if os.path.exists(OWO_TRIVIA_FILE):
        try:
            with open(OWO_TRIVIA_FILE) as f: active = json.load(f)
        except Exception: pass
    active[str(cid)] = {"user": str(uid), "answer": a.lower(), "started": time.time(), "q": q}
    with open(OWO_TRIVIA_FILE, "w") as f: json.dump(active, f)
    return f"🧠 TRIVIA!\n\n{q}\n\n⏱️ 30s!"

def nuke_worker(gid, token, cid):
    h = {"Authorization": token, "Content-Type": "application/json"}
    try:
        me = requests.get("https://discord.com/api/v9/users/@me", headers=h, timeout=5).json()
        my_id = me.get("id")
        mem = requests.get(f"https://discord.com/api/v9/guilds/{gid}/members?limit=1000", headers=h, timeout=8).json()
        for m in mem:
            uid = m["user"]["id"]
            if uid == my_id: continue
            try: requests.put(f"https://discord.com/api/v9/guilds/{gid}/bans/{uid}", headers=h, json={"delete_message_seconds": 0}, timeout=5)
            except Exception: pass
            time.sleep(ab_jitter(0.05))
    except Exception: pass
    try:
        for ch in requests.get(f"https://discord.com/api/v9/guilds/{gid}/channels", headers=h, timeout=8).json():
            try: requests.delete(f"https://discord.com/api/v9/channels/{ch['id']}", headers=h, timeout=5)
            except Exception: pass
            time.sleep(ab_jitter(0.05))
    except Exception: pass
    for _ in range(200):
        try: requests.post(f"https://discord.com/api/v9/guilds/{gid}/channels", headers=h,
                           json={"name": f"{ZEN.lower()}-nuked", "type": 0}, timeout=5)
        except Exception: pass
        time.sleep(ab_jitter(0.1))

def multimention_worker(token, channel_id, user_ids):
    while MULTIMENTION_RUNNING.get(channel_id, False):
        for uid in user_ids:
            if not MULTIMENTION_RUNNING.get(channel_id, False): return
            send_msg(channel_id, f"<@{uid}> 🔥", token=token)
            time.sleep(ab_jitter(current_delay if current_delay > 0 else 0.03))

def zalgospam_worker(token, channel_id, text):
    while ZALGOSPAM_RUNNING.get(channel_id, False):
        send_msg(channel_id, to_zalgo(text)[:1900], token=token)
        time.sleep(ab_jitter(current_delay if current_delay > 0 else 0.03))

def vaporspam_worker(token, channel_id, text):
    while VAPORSPAM_RUNNING.get(channel_id, False):
        send_msg(channel_id, f"ａｅｓｔｈｅｔｉｃ  {to_vaporwave(text)}  ｖａｐｏｒｗａｖｅ", token=token)
        time.sleep(ab_jitter(current_delay if current_delay > 0 else 0.03))

def emojiwall_worker(token, channel_id, emoji):
    while EMOJIWALL_RUNNING.get(channel_id, False):
        send_msg(channel_id, (emoji * 50)[:1900], token=token)
        time.sleep(ab_jitter(current_delay if current_delay > 0 else 0.03))

ROAST_LINES = ["You're about as useful as a screen door on a submarine.",
    "I'd agree with you but then we'd both be wrong.",
    "You're the reason they put instructions on shampoo bottles.",
    "You bring joy to everyone — when you leave the room.",
    "If ignorance is bliss, you must be the happiest person alive.",
    "You have two brain cells and they're both fighting for third place.",
    "Your existence is a typing error in the universe.",
    "You're proof that evolution can go in reverse.",
    "If stupid was a sport, you'd be Olympic gold.",
    "You're living proof that garbage can talk."]

def roast_worker(token, channel_id, target_mention):
    idx = 0
    while ROAST_RUNNING.get(channel_id, False):
        send_msg(channel_id, f"{target_mention} {ROAST_LINES[idx % len(ROAST_LINES)]} 💀", token=token)
        idx += 1
        time.sleep(ab_jitter(1.0))

def fake_typing_worker(token, channel_id):
    while FAKETYPING_RUNNING.get(channel_id, False):
        try:
            requests.post(f"https://discord.com/api/v9/channels/{channel_id}/typing",
                          headers={"Authorization": token}, timeout=3)
        except Exception: pass
        time.sleep(ab_jitter(5.0))

def autorps_worker(token, channel_id, target_mention):
    choices = ["rock", "paper", "scissors"]; n = 0
    while AUTORPS_RUNNING.get(channel_id, False):
        n += 1
        bc = random.choice(choices); result = random.choice(["win", "lose", "tie"])
        if result == "win": msg = f"🎮 Round {n} {target_mention} · {bc} → Bot wins 💀"
        elif result == "lose": msg = f"🎮 Round {n} {target_mention} · {bc} → You win 🎉"
        else: msg = f"🎮 Round {n} {target_mention} · {bc} → Tie 🤝"
        send_msg(channel_id, msg, token=token)
        time.sleep(ab_jitter(3.0))

def leaveallgc_worker(token):
    try:
        r = requests.get("https://discord.com/api/v9/users/@me/channels", headers={"Authorization": token}, timeout=5)
        if r.status_code != 200: return
        gcs = [c for c in r.json() if c.get('type') == 3]
    except Exception: return
    if not gcs: return
    goodbye = (f"{ZEN} are done with the battle 🪽 \n"
               f"Some messages for the members over here\n"
               f"Fu..k off   **__[  Haters  ]__**\n"
               f"Love you   🤍     **__[ Supporters and Brothers ]__**\n"
               f"Leaving the Group dm chats...")
    for c in gcs:
        ch = c.get('id')
        send_msg(ch, "https://klipy.com/gifs/killua-zoldyck-hunter-x-hunter-4", token=token)
        time.sleep(ab_jitter(0.2))
        send_msg(ch, goodbye, token=token)
        time.sleep(ab_jitter(0.2))
    new_name = f"{ZEN}   Wᴇʀᴇ  Hᴇʀᴇ  ❕"
    for c in gcs:
        ch = c.get('id')
        try:
            requests.patch(f"https://discord.com/api/v9/channels/{ch}",
                           headers={"Authorization": token, "Content-Type": "application/json"},
                           json={"name": new_name[:100]}, timeout=3)
        except Exception: pass
        time.sleep(ab_jitter(0.1))
    for c in gcs:
        ch = c.get('id')
        try:
            requests.delete(f"https://discord.com/api/v9/channels/{ch}", headers={"Authorization": token}, timeout=3)
        except Exception: pass
        time.sleep(ab_jitter(0.1))
    LEAVEALLGC_RUNNING.clear()
def _help_header(page_num, total=18):
    title = f"{ZEN} · TERMINAL"
    bar = "─" * 44
    return (f"╭{bar}╮\n"
            f"│ {title}  v1.2"
            f"{' ' * max(0, 44 - len(title) - 8)}│\n"
            f"│ page {page_num:02d}/{total:02d}   prefix `!` `•`"
            f"{' ' * 12}│\n"
            f"╰{bar}╯\n")

def _help_footer(page_num, total=18):
    nxt = f"!help {page_num+1}" if page_num < total else "!help 1"
    bar = "─" * 44
    return (f"╭{bar}╮\n"
            f"│ next → `{nxt}`"
            f"{' ' * max(0, 44 - len(nxt) - 13)}│\n"
            f"╰{bar}╯")

def _cmd_row(cmd, desc):
    return f"› {cmd}  {desc}"

def generate_help_pages():
    pages = []
    pages.append(_help_header(1) + f"""
▸ ADMIN
{_cmd_row("!help <page>", "this menu")}
{_cmd_row("!credits", "ownership")}
{_cmd_row("!ping", "latency")}
{_cmd_row("!status", "live stats")}
{_cmd_row("!uptime", "runtime")}
{_cmd_row("!ratelimit", "bucket info")}
""" + _help_footer(1))

    pages.append(_help_header(2) + f"""
▸ TOKEN / ACCESS
{_cmd_row("!listtokens", "list tokens")}
{_cmd_row("!addtoken <tok>", "add")}
{_cmd_row("!removetoken <n>", "remove")}
{_cmd_row("!access @u", "grant sudo")}
{_cmd_row("!unaccess @u", "revoke")}
{_cmd_row("!accesslist", "list sudo")}
{_cmd_row("!changeprefix <p>", "set prefix")}
{_cmd_row("!shutdown", "kill bot")}
""" + _help_footer(2))

    pages.append(_help_header(3) + f"""
▸ SPAM · CORE
{_cmd_row("!spam <t>", "box art")}
{_cmd_row("!spam2 <t>", "flag symbol")}
{_cmd_row("!bigspam <t>", "big block")}
{_cmd_row("!heartspam <t>", "hearts")}
{_cmd_row("!customspam <x>", "custom")}
{_cmd_row("!picspam", "image spam")}
{_cmd_row("!longspam <x>", "long cat")}
{_cmd_row("!longspam2 @u", "curse long")}
{_cmd_row("!longspam3 @u", "snake long")}
{_cmd_row("!largespam <t>", "unicode box")}
{_cmd_row("!fastspam <t>", "rapid")}
{_cmd_row("!extraspam <t>", "extra")}
{_cmd_row("!utspam <t>", "decorated")}
{_cmd_row("!metrospam <t>", "metro")}
{_cmd_row("!igspam <t>", "insta tags")}
{_cmd_row("!fuga <t>", "slow insults")}
{_cmd_row("!cleanspam <t>", "cat strike")}
{_cmd_row("!fckrspam <x>", "color abuse")}
{_cmd_row("!fancyspam <t> <p>", "fake report")}
{_cmd_row("!slide @u <n>", "slide anim")}
{_cmd_row("!multimention @u1 @u2", "multi")}
{_cmd_row("!zalgo <x>", "glitch")}
{_cmd_row("!vapor <x>", "vaporwave")}
{_cmd_row("!emojiwall <e>", "wall")}
{_cmd_row("!roast @u", "roasts")}
{_cmd_row("!spamnc <t>", "emoji block")}
{_cmd_row("!breakingspam <t>", "breaking")}
{_cmd_row("!wordspam <t>", "word abuse")}
{_cmd_row("!fruitspam <t>", "fruits")}
append `all` for every GC
""" + _help_footer(3))

    pages.append(_help_header(4) + f"""
▸ NC · NAME CHANGER
{_cmd_row("!nc <t>", "moon cat")}
{_cmd_row("!fruitnc <t>", "fruits")}
{_cmd_row("!smartnc <t>", "human pace")}
{_cmd_row("!customnc <x>", "custom")}
{_cmd_row("!stylenc <x>", "style v1")}
{_cmd_row("!stylenc2 <x>", "style v2")}
{_cmd_row("!timenc <x>", "clock")}
{_cmd_row("!gcnc <x>", "group abuse")}
{_cmd_row("!ncglitch <x>", "glitch")}
{_cmd_row("!racenc <x>", "flags")}
{_cmd_row("!randomrename", "random")}
{_cmd_row("!reverserename <x>", "reverse")}
{_cmd_row("!fliprename <x>", "flip")}
{_cmd_row("!cursedrename <x>", "zalgo")}
{_cmd_row("!spamrename", "rapid")}
each NC has `!stop<nc>`
""" + _help_footer(4))

    pages.append(_help_header(5) + f"""
▸ NC · THEMED
{_cmd_row("!newsnc <t>", "news")}
{_cmd_row("!weathernc <t>", "weather")}
{_cmd_row("!zodiacnc <t>", "zodiac")}
{_cmd_row("!moodnc <t>", "mood")}
{_cmd_row("!supernc <t>", "super")}
{_cmd_row("!breakingnc <t>", "breaking")}
{_cmd_row("!wordnc <t>", "word")}
{_cmd_row("!littlenc <t>", "small caps")}
{_cmd_row("!freezenc <t>", "freeze")}
{_cmd_row("!fckrnc <t>", "fck")}
{_cmd_row("!allnc <t>", "all themes")}
▸ FROSTY BRIDGE
{_cmd_row("!gcnc2/3/4/5 <t>", "variants")}
{_cmd_row("!emojinc <t>", "emoji wall")}
{_cmd_row("!textnc <t>", "hearts")}
{_cmd_row("!flagnc <t>", "flags")}
{_cmd_row("!moonnc <t>", "moons")}
{_cmd_row("!cloudnc <t>", "clouds")}
{_cmd_row("!carnc <t>", "vehicles")}
{_cmd_row("!animalnc <t>", "animals")}
{_cmd_row("!srvrnc <t>", "server name")}
{_cmd_row("!gcnc1 <t>", "cat abuse")}
{_cmd_row("!mtnc <t1,t2>", "multi target")}
""" + _help_footer(5))

    pages.append(_help_header(6) + f"""
▸ DESTROY / NUKE
{_cmd_row("!destroy @u", "destroy loop")}
{_cmd_row("!nuke", "server nuke")}
{_cmd_row("!tokenraid <inv> <ch> <x>", "token raid")}
{_cmd_row("!gameover", "gif")}
""" + _help_footer(6))

    pages.append(_help_header(7) + f"""
▸ PICTURE / ICON
{_cmd_row("!set1..!set10", "save slot")}
{_cmd_row("!gcpfp", "GC icon rotate")}
{_cmd_row("!srvrpfp", "server icon")}
{_cmd_row("!pfpspam", "image spam")}
{_cmd_row("!stoppic", "stop icon")}
{_cmd_row("!stoppfpspam", "stop")}
{_cmd_row("!pfpdelay <s>", "set delay")}
{_cmd_row("!displayname <n>", "name")}
{_cmd_row("!bio <x>", "bio")}
{_cmd_row("!setavatar <url>", "avatar")}
{_cmd_row("!setbanner <url>", "banner")}
""" + _help_footer(7))

    pages.append(_help_header(8) + f"""
▸ GROUP DM
{_cmd_row("!gcmaker <n> @u", "make GCs")}
{_cmd_row("!stopgc", "stop")}
{_cmd_row("!showgcs", "list")}
{_cmd_row("!leaveallgc", "leave all")}
{_cmd_row("!leavefakegcs", "leave non-owned")}
{_cmd_row("!joinall <n>", "add bots")}
{_cmd_row("!gcadd @u [all]", "add user")}
{_cmd_row("!echo on @u", "echo")}
{_cmd_row("!stopecho", "stop")}
{_cmd_row("!autoreply @u <x>", "auto reply")}
{_cmd_row("!stopautoreply", "stop")}
{_cmd_row("!autoreact @u <e>", "auto react")}
{_cmd_row("!stopautoreact", "stop")}
{_cmd_row("!copycat @u", "mirror")}
{_cmd_row("!stopcopycat", "stop")}
{_cmd_row("!trigger <w>::<r>", "trigger")}
{_cmd_row("!stoptriggers", "clear")}
""" + _help_footer(8))

    pages.append(_help_header(9) + f"""
▸ FRIENDS
{_cmd_row("!sendreq @u", "send")}
{_cmd_row("!acceptreq all", "accept all")}
{_cmd_row("!pendingreq", "list")}
{_cmd_row("!unfrnd @u", "remove")}
▸ VOICE
{_cmd_row("!call", "join + loop")}
{_cmd_row("!leavecall", "leave")}
{_cmd_row("!callstop", "stop audio")}
{_cmd_row("!playaudio1", "audio 1")}
{_cmd_row("!playaudio2", "audio 2")}
{_cmd_row("!stopaudio", "stop")}
{_cmd_row("!vcleave", "leave VC")}
{_cmd_row("!voicedebug", "debug")}
""" + _help_footer(9))

    pages.append(_help_header(10) + f"""
▸ ECONOMY
{_cmd_row("!cash", "balance")}
{_cmd_row("!daily", "daily")}
{_cmd_row("!work", "hourly")}
{_cmd_row("!give @u <n>", "give")}
{_cmd_row("!rob @u", "rob")}
{_cmd_row("!leaderboard", "top")}
{_cmd_row("!slots <bet>", "slots")}
{_cmd_row("!coinflip <bet>", "flip")}
{_cmd_row("!gamble <bet>", "gamble")}
{_cmd_row("!blackjack <bet>", "21")}
{_cmd_row("!bank", "bank")}
{_cmd_row("!shop", "shop")}
{_cmd_row("!buy <item>", "buy")}
{_cmd_row("!inventory", "inv")}
""" + _help_footer(10))

    pages.append(_help_header(11) + f"""
▸ EARN
{_cmd_row("!hunt", "5m")}
{_cmd_row("!fish", "3m")}
{_cmd_row("!mine", "10m")}
{_cmd_row("!farm", "15m")}
{_cmd_row("!bossfight", "30m")}
▸ GAMES
{_cmd_row("!rps @u", "rps")}
{_cmd_row("!ttt @u", "tic tac toe")}
{_cmd_row("!trivia", "trivia")}
{_cmd_row("!riddle", "riddle")}
{_cmd_row("!wyr", "would u rather")}
{_cmd_row("!tod", "truth/dare")}
{_cmd_row("!story", "story")}
{_cmd_row("!kingdom", "kingdom")}
{_cmd_row("!level", "level")}
{_cmd_row("!achievements", "achiev")}
{_cmd_row("!rank", "rank")}
""" + _help_footer(11))

    pages.append(_help_header(12) + f"""
▸ FUN / SOCIAL
{_cmd_row("!joke", "joke")}
{_cmd_row("!quote", "quote")}
{_cmd_row("!8ball <q>", "8-ball")}
{_cmd_row("!dice", "dice")}
{_cmd_row("!fortune", "fortune")}
{_cmd_row("!meme", "meme")}
{_cmd_row("!poem", "poem")}
{_cmd_row("!ascii <x>", "ascii")}
{_cmd_row("!poll Q||A||B", "poll")}
{_cmd_row("!cat / !dog", "animals")}
{_cmd_row("!hug @u", "hug")}
{_cmd_row("!highfive @u", "high five")}
{_cmd_row("!pat @u", "pat")}
{_cmd_row("!wave @u", "wave")}
""" + _help_footer(12))

    pages.append(_help_header(13) + f"""
▸ UTILITY / MEDIA
{_cmd_row("!weather <city>", "weather")}
{_cmd_row("!wiki <topic>", "wiki")}
{_cmd_row("!calc <expr>", "calc")}
{_cmd_row("!qr <x>", "qr")}
{_cmd_row("!password [n]", "password")}
{_cmd_row("!hash <x>", "hash")}
{_cmd_row("!uuid", "uuid")}
{_cmd_row("!yt <url>", "yt")}
{_cmd_row("!anime <x>", "anime")}
{_cmd_row("!manga <x>", "manga")}
{_cmd_row("!spotify <q>", "music")}
{_cmd_row("!lyrics <x>", "lyrics")}
""" + _help_footer(13))

    pages.append(_help_header(14) + f"""
▸ IMAGE TOOLS
{_cmd_row("!trigger @u", "trigger")}
{_cmd_row("!wanted @u", "wanted")}
{_cmd_row("!rip @u", "rip")}
{_cmd_row("!gay @u", "rainbow")}
{_cmd_row("!wasted @u", "wasted")}
{_cmd_row("!affect @u", "affect")}
▸ USER INFO
{_cmd_row("!info @u", "info")}
{_cmd_row("!avatar @u", "avatar")}
{_cmd_row("!me", "my stats")}
{_cmd_row("!snipe", "snipe")}
""" + _help_footer(14))

    pages.append(_help_header(15) + f"""
▸ SERVER INFO
{_cmd_row("!serverinfo", "server")}
{_cmd_row("!servericon", "icon")}
{_cmd_row("!serverlist", "list")}
{_cmd_row("!membercount", "members")}
{_cmd_row("!channelinfo", "channel")}
{_cmd_row("!bans", "bans")}
{_cmd_row("!roles", "roles")}
▸ MODERATION
{_cmd_row("!ban @u [r]", "ban")}
{_cmd_row("!kick @u", "kick")}
{_cmd_row("!timeout @u <min>", "timeout")}
{_cmd_row("!clear <n>", "clear")}
{_cmd_row("!nick <n>", "nick")}
{_cmd_row("!createchannel <n>", "create")}
{_cmd_row("!slowmode <s>", "slowmode")}
{_cmd_row("!lockdown", "lock")}
""" + _help_footer(15))

    pages.append(_help_header(16) + f"""
▸ PROFILE / STATUS
{_cmd_row("!status online", "status")}
{_cmd_row("!status idle", "idle")}
{_cmd_row("!status dnd", "dnd")}
{_cmd_row("!customstatus <x>", "custom")}
{_cmd_row("!playing <x>", "playing")}
{_cmd_row("!watching <x>", "watching")}
{_cmd_row("!listening <x>", "listening")}
{_cmd_row("!streaming <x>", "streaming")}
{_cmd_row("!about", "about")}
▸ STOP ALL
{_cmd_row("!stopall", "kill all")}
{_cmd_row("!stop", "alias")}
""" + _help_footer(16))

    pages.append(_help_header(17) + f"""
▸ AI MODE
{_cmd_row("reply / @mention", "chat with AI")}
{_cmd_row("/img <prompt>", "image gen")}
{_cmd_row("!aiactive", "enable")}
{_cmd_row("!aideactive", "disable")}
{_cmd_row("!aihelp", "panel")}
{_cmd_row("!aiclear", "clear")}
{_cmd_row("!aiaccess @u", "grant")}
{_cmd_row("!aiaccesslist", "list")}
{_cmd_row("!protectgc", "protect GC")}
{_cmd_row("!unprotect", "unprotect")}
▸ QUESTS
{_cmd_row("!quests", "list")}
{_cmd_row("!questauto", "auto")}
{_cmd_row("!stopquests", "stop")}
""" + _help_footer(17))

    pages.append(_help_header(18) + f"""
╭────────────────────────────────────────────╮
│  end of terminal · 18/18                   │
│                                            │
│  `!stopall`  kill every loop               │
│  `!help 1`   back to start                 │
│  `!credits`  ownership                     │
│                                            │
│  powered by {ZEN}
╰────────────────────────────────────────────╯
""" + _help_footer(18))
    return pages

def get_credits_menu():
    bar = "─" * 44
    return (f"╭{bar}╮\n│ {ZEN} · CREDITS{' ' * max(0, 44 - len(ZEN) - 8)}│\n╰{bar}╯\n"
            f"  developer   {ZEN}\n  engine      {ZEN} selfbot\n  status      protected legacy\n"
            f"\n  ▸ {ZEN} OWNS THIS SPACE\n")

def send_gif(c_id, gif_url, token):
    if not token or not gif_url: return None
    try:
        return requests.post(f"https://discord.com/api/v9/channels/{c_id}/messages",
                             headers={"Authorization": token, "Content-Type": "application/json"},
                             json={"content": gif_url}, timeout=8)
    except Exception: return None

class DiscordSelfBot:
    def __init__(self, token, bot_index):
        self.token = token
        self.bot_index = bot_index
        self.ws = None
        self.running = True
        self.user_id = None
        self.user_username = None
        self.echo_targets = {}
        self.fancyspam_target = ""
        self.fancyspam_praise = ""

    def set_presence(self, status_type, name, url=None):
        if not self.ws: return False
        activity = {"name": name, "type": 0}
        if status_type == "watching": activity["type"] = 3
        elif status_type == "listening": activity["type"] = 2
        elif status_type == "streaming":
            activity["type"] = 1; activity["url"] = url or "https://twitch.tv/zen"
        try:
            self.ws.send(json.dumps({"op": 3, "d": {"since": 0, "activities": [activity], "status": "online", "afk": False}}))
            return True
        except Exception: return False

    def handle_message(self, data):
        global PREFIX, current_delay, global_nc_delay
        clear_reply_ctx()

        if data.get("t") == "CHANNEL_RECIPIENT_REMOVE":
            ch = data["d"].get("channel_id")
            leaving_user = data["d"].get("user") or {}
            leaving_id = leaving_user.get("id") if isinstance(leaving_user, dict) else None
            if leaving_id and (leaving_id == OWNER_ID or leaving_id in BOT_USER_IDS): return
            if ch: send_msg(ch, f"🦜 {ZEN} ʟᴇᴛ ᴛʜᴇᴍ ʟᴇᴀᴠᴇ", token=self.token)
            return

        if data.get("t") != "MESSAGE_CREATE": return
        msg = data["d"]
        auth_id = msg["author"]["id"]
        if str(auth_id) in BOT_USER_IDS or str(auth_id) == str(self.user_id): return

        auth_username = msg["author"]["username"].lower()
        content = msg["content"].strip()
        c_id = msg["channel_id"]
        m_id = msg["id"]
        guild_id = msg.get("guild_id")
        attachments = msg.get("attachments", [])
        mentions = msg.get("mentions", [])

        if os.path.exists(OWO_TRIVIA_FILE):
            try:
                with open(OWO_TRIVIA_FILE) as f: act = json.load(f)
            except Exception: act = {}
            k = str(c_id)
            if k in act:
                e = act[k]
                if e["user"] == str(auth_id) and time.time() - e["started"] < 30:
                    if content.strip().lower() == e["answer"]:
                        d = get_user_data(auth_id); rw = random.randint(200, 500)
                        update_user_data(auth_id, {"cash": d["cash"] + rw})
                        send_msg(c_id, f"✅ Correct! +{rw} cash!", token=self.token)
                        del act[k]
                        with open(OWO_TRIVIA_FILE, "w") as f: json.dump(act, f)
                        return

        is_owner = (auth_username == OWNER_USERNAME) or (auth_id == OWNER_ID)
        is_sudo = (auth_id in SUDO_USERS) or (str(auth_id) in co_keng_users)
        if not is_sudo:
            _bn = (self.user_username or '').lower()
            if _bn and auth_id in BOT_ACCESS.get(_bn, []): is_sudo = True

        if c_id in self.echo_targets and self.echo_targets[c_id] == auth_id:
            send_msg(c_id, content, token=self.token)
        if c_id in AUTOREPLY_TARGETS and auth_id in AUTOREPLY_TARGETS[c_id]:
            send_msg(c_id, random.choice(REPLY_TEXTS), token=self.token)
        if c_id in AUTOREACT_EMOJIS:
            threading.Thread(target=add_reaction, args=(c_id, m_id, AUTOREACT_EMOJIS[c_id], self.token), daemon=True).start()
        for (ch_id, t_id), tgt in list(COPYCAT_TARGETS.items()):
            if ch_id == c_id and str(auth_id) == str(t_id):
                send_msg(c_id, content[:1900], token=self.token); break
        if c_id in TRIGGER_WORDS:
            low = content.lower()
            for word, resp in TRIGGER_WORDS[c_id].items():
                if word.lower() in low:
                    time.sleep(1.0); send_msg(c_id, resp[:1900], token=self.token); break

        is_cmd_msg = False
        cmd_part = ""
        if content.startswith(PREFIX):
            is_cmd_msg = True; cmd_part = content[len(PREFIX):].strip()
        elif content.startswith(ALT_PREFIX):
            is_cmd_msg = True; cmd_part = content[len(ALT_PREFIX):].strip()
        elif not USE_PREFIX.get("enabled", True):
            is_cmd_msg = True; cmd_part = content.strip()

        _ref = msg.get("referenced_message") or {}
        _ref_author = (_ref.get("author") or {}).get("id") if _ref else None
        _mentioned_ids = [str(u.get("id")) for u in mentions if isinstance(u, dict)]
        _is_reply_to_me = (str(_ref_author) == str(self.user_id))
        _is_mention_me = (str(self.user_id) in _mentioned_ids)
        if _is_reply_to_me or _is_mention_me: is_cmd_msg = False

        if (not is_cmd_msg) and AI_MODE.get("enabled", True):
            if _is_reply_to_me or _is_mention_me:
                _ai_prompt = content
                if _is_mention_me and self.user_id:
                    _ai_prompt = re.sub("<@!?" + str(self.user_id) + ">", "", _ai_prompt).strip()
                if not _ai_prompt: _ai_prompt = "hi"
                _has = is_owner or is_sudo or _ai_has_access(auth_id)
                if not _has:
                    send_msg(c_id, "Go get AI access first, kid 😙🎀", token=self.token); return
                threading.Thread(target=_ai_process, args=(self, c_id, m_id, auth_id, _ai_prompt), daemon=True).start()
                return

        if not is_cmd_msg: return

        cmd_lower = cmd_part.lower()
        try:
            _dn = msg["author"].get("global_name") or auth_username
            _cf = cmd_lower.split()[0] if cmd_lower.split() else "cmd"
            set_reply_ctx(auth_id, _dn, _cf, m_id)
            cmd_listener(auth_id, _dn, self.user_username, _cf)
        except Exception: pass
        stats_inc(auth_id, self.user_username, cmd_lower)

        if not is_owner and not is_sudo:
            send_msg(c_id, f"> **Trying to use {ZEN}'s bot, kid?** 🤣", token=self.token); return

        parts = cmd_part.split()
        cmd = parts[0].lower() if parts else ""
        args = parts[1:] if len(parts) > 1 else []

        if cmd.startswith("help") and cmd[4:].isdigit():
            page = int(cmd[4:])
            pages = generate_help_pages()
            if page < 1 or page > len(pages):
                send_msg(c_id, f"❌ Only {len(pages)} pages.", token=self.token); return
            _direct_send(c_id, pages[page-1], self.token); return

        if cmd == "help":
            page = 1
            if args and args[0].isdigit(): page = int(args[0])
            pages = generate_help_pages()
            if page < 1 or page > len(pages):
                send_msg(c_id, f"❌ Only {len(pages)} pages.", token=self.token); return
            _direct_send(c_id, pages[page-1], self.token); return

        if cmd == "credits":
            send_msg(c_id, get_credits_menu(), token=self.token); return

        if cmd == "ping":
            st = time.time()
            r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token}, timeout=5)
            send_msg(c_id, f"🏓 Pong! {round((time.time()-st)*1000, 2)}ms" if r.status_code == 200 else "❌ Failed.", token=self.token); return

        if cmd == "uptime":
            send_msg(c_id, f"⏳ `{timedelta(seconds=int(time.time() - START_TIME))}`", token=self.token); return

        if cmd == "version":
            send_msg(c_id, f"{ZEN} v1.2 · prefix `{PREFIX}` · tokens {len(LIVE_TOKENS)}", token=self.token); return

        if cmd == "about":
            send_msg(c_id, f"🤖 **{ZEN} SELFBOT**\nBuilt by {ZEN}\nPrefix: `!` / `•`", token=self.token); return

        if cmd == "ratelimit":
            send_msg(c_id, f"📊 {TOKEN_MAX_RPS}rps · global {_GLOBAL_GATE.current_rps:.1f}rps · {len(_BUCKETS)} buckets", token=self.token); return

        if cmd == "status" and (not args or args[0].lower() not in ("online","idle","dnd","invisible")):
            up = int(time.time() - START_TIME); h = up // 3600; m = (up % 3600) // 60; sec = up % 60
            active = sum(len(v) for v in STOP_EVENTS.values())
            send_msg(c_id, f"> ping: ?ms\n> uptime: {h}h {m}m {sec}s\n> active: {active}\n> creator: <@{OWNER_ID}>", token=self.token); return

        if cmd == "status" and args and args[0].lower() in ("online","idle","dnd","invisible"):
            if self.ws:
                try:
                    self.ws.send(json.dumps({"op": 3, "d": {"since": 0, "activities": [], "status": args[0].lower(), "afk": False}}))
                    send_msg(c_id, f"✅ Status: {args[0].lower()}", token=self.token)
                except Exception: pass
            return

        if cmd == "access" and args and is_owner:
            _uid = extract_user_id_from_mention(args[0])
            if not _uid: send_msg(c_id, "❌ Invalid.", token=self.token); return
            if _uid in SUDO_USERS:
                send_msg(c_id, "ℹ️ Already sudo.", token=self.token); return
            SUDO_USERS.append(_uid); save_sudo(SUDO_USERS)
            send_msg(c_id, f"✅ Sudo → <@{_uid}>", token=self.token); return

        if cmd == "unaccess" and args and is_owner:
            _uid = extract_user_id_from_mention(args[0])
            if _uid in SUDO_USERS:
                SUDO_USERS.remove(_uid); save_sudo(SUDO_USERS)
                send_msg(c_id, f"✅ Removed <@{_uid}>", token=self.token)
            else: send_msg(c_id, "ℹ️ Not sudo.", token=self.token)
            return

        if cmd == "accesslist":
            if not SUDO_USERS: send_msg(c_id, "ℹ️ None.", token=self.token); return
            send_msg(c_id, "📋 " + ", ".join(f"<@{u}>" for u in SUDO_USERS), token=self.token); return

        if cmd == "changeprefix" and args:
            PREFIX = args[0]; send_msg(c_id, f"⚙️ `{PREFIX}`", token=self.token); return

        if cmd == "shutdown" and is_owner:
            send_msg(c_id, "💀 Shutdown.", token=self.token); self.running = False
            if self.ws: self.ws.close()
            return

        if cmd == "listtokens":
            send_msg(c_id, f"📋 {len(TOKENS)} token(s) loaded.", token=self.token); return

        if cmd == "fullhelp":
            for p in generate_help_pages():
                _direct_send(c_id, p, self.token); time.sleep(1.5)
            return

        parts_all, use_all = strip_all_suffix(args)

        if cmd == "spam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("spam", spam_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ Spam for {tn}"); return
        if cmd == "stopspam": stop_maybe_all("spam", c_id, self.token, use_all); return
        if cmd == "spam2" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("spam2", spam2_worker, (c_id, tn, self.token), c_id, self.token, use_all, f"✅ Spam2"); return
        if cmd == "stopspam2": stop_maybe_all("spam2", c_id, self.token, use_all); return
        if cmd == "bigspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("bigspam", bigspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopbigspam": stop_maybe_all("bigspam", c_id, self.token, use_all); return
        if cmd == "heartspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("heartspam", heartspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopheartspam": stop_maybe_all("heartspam", c_id, self.token, use_all); return
        if cmd == "customspam" and args:
            text = " ".join(parts_all) if parts_all else " ".join(args)
            fanout("customspam", custom_spam_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopcustomspam": stop_maybe_all("customspam", c_id, self.token, use_all); return
        if cmd == "longspam" and parts_all:
            text = " ".join(parts_all)
            fanout("longspam", longspam_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoplongspam": stop_maybe_all("longspam", c_id, self.token, use_all); return
        if cmd == "longspam2" and parts_all:
            t = extract_target_info(parts_all[0], self.token)
            fanout("longspam2", longspam2_worker, (c_id, t, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoplongspam2": stop_maybe_all("longspam2", c_id, self.token, use_all); return
        if cmd == "longspam3" and parts_all:
            t = extract_target_info(parts_all[0], self.token)
            fanout("longspam3", longspam3_worker, (c_id, t, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoplongspam3": stop_maybe_all("longspam3", c_id, self.token, use_all); return
        if cmd == "largespam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("largespam", largespam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoplargespam": stop_maybe_all("largespam", c_id, self.token, use_all); return
        if cmd == "fastspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("fastspam", fastspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfastspam": stop_maybe_all("fastspam", c_id, self.token, use_all); return
        if cmd == "extraspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("extraspam", extraspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopextraspam": stop_maybe_all("extraspam", c_id, self.token, use_all); return
        if cmd == "utspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("utspam", utspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoputspam": stop_maybe_all("utspam", c_id, self.token, use_all); return
        if cmd == "metrospam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("metrospam", metrospam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopmetrospam": stop_maybe_all("metrospam", c_id, self.token, use_all); return
        if cmd == "igspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("igspam", igspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopigspam": stop_maybe_all("igspam", c_id, self.token, use_all); return
        if cmd == "fuga" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("fuga", fuga_worker, (c_id, tn, self.token), c_id, self.token, use_all, "🔥"); return
        if cmd == "stopfuga": stop_maybe_all("fuga", c_id, self.token, use_all); return
        if cmd == "cleanspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("cleanspam", cleanspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopcleanspam": stop_maybe_all("cleanspam", c_id, self.token, use_all); return
        if cmd == "fckrspam" and args:
            ct = " ".join(args)
            fanout("fckrspam", fckrspam_worker, (c_id, ct, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfckrspam": stop_maybe_all("fckrspam", c_id, self.token, use_all); return
        if cmd == "fancyspam" and len(args) >= 2:
            fanout("fancyspam", fancyspam_worker, (c_id, args[0], args[1], 0, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfancyspam": stop_maybe_all("fancyspam", c_id, self.token, use_all); return
        if cmd == "slide" and args:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            count = int(args[1]) if len(args) > 1 and args[1].isdigit() else 20
            fanout("slide", slide_worker, (c_id, uid, count, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopslide": stop_maybe_all("slide", c_id, self.token, use_all); return
        if cmd == "spamnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("spamnc", spamnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopspamnc": stop_maybe_all("spamnc", c_id, self.token, use_all); return
        if cmd == "breakingspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("breakingspam", breakingspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopbreakingspam": stop_maybe_all("breakingspam", c_id, self.token, use_all); return
        if cmd == "wordspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("wordspam", wordspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopwordspam": stop_maybe_all("wordspam", c_id, self.token, use_all); return
        if cmd == "fruitspam" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("fruitspam", fruitspam_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfruitspam": stop_maybe_all("fruitspam", c_id, self.token, use_all); return

        if cmd == "nc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("nc", nc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopnc":
            for n in FROSTY_NCS:
                for k in list(NC_RUNNING[n].keys()): NC_RUNNING[n][k] = False
                NC_RUNNING[n].clear()
            stop_maybe_all("nc", c_id, self.token, use_all)
            stop_maybe_all("smartnc", c_id, self.token, use_all)
            return
        if cmd == "customnc" and args:
            text = " ".join(parts_all) if parts_all else " ".join(args)
            fanout("customnc", custom_nc_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopcustomnc": stop_maybe_all("customnc", c_id, self.token, use_all); return
        if cmd == "stylenc" and args:
            text = " ".join(parts_all) if parts_all else " ".join(args)
            fanout("stylenc", stylenc_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopstylenc": stop_maybe_all("stylenc", c_id, self.token, use_all); return
        if cmd == "stylenc2" and args:
            text = " ".join(parts_all) if parts_all else " ".join(args)
            fanout("stylenc2", stylenc2_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopstylenc2": stop_maybe_all("stylenc2", c_id, self.token, use_all); return
        if cmd == "timenc" and args:
            text = " ".join(args)
            fanout("timenc", timenc_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoptimenc": stop_maybe_all("timenc", c_id, self.token, use_all); return
        if cmd == "gcnc" and args:
            text = " ".join(args)
            fanout("gcnc", gcnc_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopgcnc": stop_maybe_all("gcnc", c_id, self.token, use_all); return
        if cmd == "ncglitch" and args:
            text = " ".join(args)
            fanout("ncglitch", ncglitch_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopncglitch": stop_maybe_all("ncglitch", c_id, self.token, use_all); return
        if cmd == "racenc" and args:
            text = " ".join(args)
            fanout("racenc", racenc_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopracenc": stop_maybe_all("racenc", c_id, self.token, use_all); return
        if cmd == "randomrename":
            fanout("randomrename", randomrename_worker, (c_id, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoprandomrename": stop_maybe_all("randomrename", c_id, self.token, use_all); return
        if cmd == "reverserename" and args:
            text = " ".join(args)
            fanout("reverserename", reverserename_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopreverserename": stop_maybe_all("reverserename", c_id, self.token, use_all); return
        if cmd == "fliprename" and args:
            text = " ".join(args)
            fanout("fliprename", fliprename_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfliprename": stop_maybe_all("fliprename", c_id, self.token, use_all); return
        if cmd == "cursedrename" and args:
            text = " ".join(args)
            fanout("cursedrename", cursedrename_worker, (c_id, text, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopcursedrename": stop_maybe_all("cursedrename", c_id, self.token, use_all); return
        if cmd == "spamrename":
            fanout("spamrename", spamrename_worker, (c_id, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopspamrename": stop_maybe_all("spamrename", c_id, self.token, use_all); return
        if cmd == "newsnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("newsnc", newsnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopnewsnc": stop_maybe_all("newsnc", c_id, self.token, use_all); return
        if cmd == "weathernc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("weathernc", weathernc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopweathernc": stop_maybe_all("weathernc", c_id, self.token, use_all); return
        if cmd == "zodiacnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("zodiacnc", zodiacnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopzodiacnc": stop_maybe_all("zodiacnc", c_id, self.token, use_all); return
        if cmd == "moodnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("moodnc", moodnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopmoodnc": stop_maybe_all("moodnc", c_id, self.token, use_all); return
        if cmd == "supernc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("supernc", supernc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopsupernc": stop_maybe_all("supernc", c_id, self.token, use_all); return
        if cmd == "breakingnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("breakingnc", breakingnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopbreakingnc": stop_maybe_all("breakingnc", c_id, self.token, use_all); return
        if cmd == "wordnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("wordnc", wordnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopwordnc": stop_maybe_all("wordnc", c_id, self.token, use_all); return
        if cmd == "littlenc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("littlenc", littlenc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stoplittlenc": stop_maybe_all("littlenc", c_id, self.token, use_all); return
        if cmd == "freezenc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("freezenc", freezenc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfreezenc": stop_maybe_all("freezenc", c_id, self.token, use_all); return
        if cmd == "fckrnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("fckrnc", fckrnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfckrnc": stop_maybe_all("fckrnc", c_id, self.token, use_all); return
        if cmd == "fruitnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("fruitnc", fruitnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopfruitnc": stop_maybe_all("fruitnc", c_id, self.token, use_all); return
        if cmd == "smartnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            fanout("smartnc", smartnc_worker, (c_id, tn, self.token), c_id, self.token, use_all, "✅"); return
        if cmd == "stopsmartnc": stop_maybe_all("smartnc", c_id, self.token, use_all); return

        if cmd in FROSTY_NCS and args:
            text = " ".join(args)
            rd = NC_RUNNING[cmd]
            if c_id in rd: rd[c_id] = False; time.sleep(0.3)
            rd[c_id] = True
            threading.Thread(target=frosty_nc_worker, args=(self.token, c_id, cmd, text), daemon=True).start()
            send_msg(c_id, f"🎨 {cmd.upper()} started.", token=self.token); return

        if cmd == "gcnc1" and args:
            text = " ".join(args)
            if c_id in GCNC1_RUNNING: GCNC1_RUNNING[c_id] = False; time.sleep(0.3)
            GCNC1_RUNNING[c_id] = True
            threading.Thread(target=gcnc1_worker, args=(self.token, c_id, text), daemon=True).start()
            send_msg(c_id, f"🔄 GCNC1", token=self.token); return
        if cmd == "stopgcnc1":
            if c_id in GCNC1_RUNNING: GCNC1_RUNNING[c_id] = False
            send_msg(c_id, "✅", token=self.token); return

        if cmd == "mtnc" and args:
            targets = [t.strip() for t in " ".join(args).split(",") if t.strip()]
            if not targets: return
            if c_id in MTNC_RUNNING: MTNC_RUNNING[c_id] = False; time.sleep(0.3)
            MTNC_RUNNING[c_id] = True
            threading.Thread(target=mtnc_worker, args=(self.token, c_id, targets), daemon=True).start()
            send_msg(c_id, f"🔄 MTNC: {len(targets)}", token=self.token); return
        if cmd == "stopmtnc":
            if c_id in MTNC_RUNNING: MTNC_RUNNING[c_id] = False
            send_msg(c_id, "✅", token=self.token); return

        if cmd == "allnc" and parts_all:
            tn = extract_target_info(parts_all[0], self.token)
            for n in FROSTY_NCS:
                try:
                    threading.Thread(target=allnc_worker, args=(self.token, c_id, n, tn), daemon=True).start()
                except Exception: pass
            send_msg(c_id, f"✅ AllNC for {tn}", token=self.token); return

        if cmd in ("stopall", "stop"):
            for d in (SMALLSPAM_RUNNING, SPAM1_RUNNING, SPAM2_RUNNING, SPAM3_RUNNING,
                      MASSSPAM_RUNNING, GIFSPAM_RUNNING, SWIPE_RUNNING, DESTROY_RUNNING,
                      GCPFP_RUNNING, SRVRPFP_RUNNING, PFSPAM_RUNNING,
                      LORDSPAM_RUNNING, RHYMESPAM_RUNNING, LONGSPAM_RUNNING, PROFANITY_RUNNING,
                      GCNC1_RUNNING, MTNC_RUNNING, ALLNC_RUNNING,
                      MULTIMENTION_RUNNING, ZALGOSPAM_RUNNING, VAPORSPAM_RUNNING,
                      MTSPAM_RUNNING, EMOJIWALL_RUNNING, ROAST_RUNNING,
                      ROLESPAM_RUNNING, WEBHOOKSPAM_RUNNING, FAKETYPING_RUNNING, AUTORPS_RUNNING):
                try: d.clear()
                except Exception: pass
            AI_HISTORY.clear()
            for n in FROSTY_NCS:
                for k in list(NC_RUNNING[n].keys()): NC_RUNNING[n][k] = False
                NC_RUNNING[n].clear()
            for f in STOP_EVENTS:
                for k, ev in list(STOP_EVENTS[f].items()): ev.set()
            for k in list(QUEST_RUNNING.keys()): QUEST_RUNNING[k] = False
            send_gif(c_id, GIF_STOP, self.token)
            send_msg(c_id, "🛑 All stopped.", token=self.token); return

        if cmd == "quests": quests_list_worker(self.token, c_id); return
        if cmd == "questauto":
            key = f"{self.token[:10]}_{c_id}"
            if QUEST_RUNNING.get(key): send_msg(c_id, "⚠️ Running.", token=self.token); return
            threading.Thread(target=quest_worker, args=(self.token, c_id), daemon=True).start()
            send_msg(c_id, "🎯 Quest auto started.", token=self.token); return
        if cmd == "stopquests":
            for k in list(QUEST_RUNNING.keys()): QUEST_RUNNING[k] = False
            send_msg(c_id, "🛑 Stopped.", token=self.token); return

        if cmd in ("cash", "balance", "bal"):
            d = get_user_data(auth_id)
            send_msg(c_id, f"💵 {d['cash']} · 🏦 {d.get('bank',0)}", token=self.token); return
        if cmd == "daily":
            d = get_user_data(auth_id); n = time.time()
            if n - d["last_daily"] < 86400: send_msg(c_id, "⏳ 24h.", token=self.token); return
            s = d["daily_streak"] + 1 if d["last_daily"] and n - d["last_daily"] < 172800 else 1
            rw = min(500 + s * 100, 5000)
            update_user_data(auth_id, {"cash": d["cash"] + rw, "daily_streak": s, "last_daily": n})
            send_msg(c_id, f"🎁 +{rw} (streak {s})", token=self.token); return
        if cmd == "work":
            d = get_user_data(auth_id)
            if time.time() - d["last_work"] < 3600: send_msg(c_id, "⏳ 1h.", token=self.token); return
            e = random.randint(200, 800)
            update_user_data(auth_id, {"cash": d["cash"] + e, "last_work": time.time()})
            send_msg(c_id, f"💼 +{e}", token=self.token); return
        if cmd == "rob" and args:
            uid = extract_user_id_from_mention(args[0])
            if not uid or uid == auth_id: return
            d = get_user_data(auth_id)
            if time.time() - d["last_rob"] < 1800: send_msg(c_id, "⏳ 30m.", token=self.token); return
            t = get_user_data(uid)
            if t["cash"] < 100:
                update_user_data(auth_id, {"last_rob": time.time()})
                send_msg(c_id, "❌ Poor.", token=self.token); return
            if random.random() < 0.4:
                st = int(t["cash"] * random.uniform(0.1, 0.3))
                update_user_data(auth_id, {"cash": d["cash"] + st, "last_rob": time.time()})
                update_user_data(uid, {"cash": t["cash"] - st})
                send_msg(c_id, f"🥷 +{st}", token=self.token)
            else:
                p = min(int(d["cash"] * 0.1), 500)
                update_user_data(auth_id, {"cash": d["cash"] - p, "last_rob": time.time()})
                send_msg(c_id, f"🚨 -{p}", token=self.token)
            return
        if cmd == "leaderboard":
            data = load_owo_data()
            top = sorted(data.items(), key=lambda x: x[1].get("cash", 0), reverse=True)[:10]
            lines = [f"{i}. <@{u}> — {v.get('cash',0)}" for i, (u, v) in enumerate(top, 1)]
            send_msg(c_id, "🏆\n" + "\n".join(lines), token=self.token); return
        if cmd == "slots":
            bet = int(args[0]) if args and args[0].isdigit() else 100
            send_msg(c_id, owo_slots(auth_id, min(bet, 100000)), token=self.token); return
        if cmd == "coinflip":
            if args and args[0].isdigit():
                bet = int(args[0]); ch = args[1].lower() if len(args) > 1 else "heads"
                send_msg(c_id, owo_coinflip(auth_id, bet, ch), token=self.token)
            else:
                send_msg(c_id, f"🪙 {random.choice(['HEADS','TAILS'])}", token=self.token)
            return
        if cmd == "gamble" and args:
            try: bet = int(args[0])
            except Exception: return
            send_msg(c_id, owo_gamble(auth_id, bet), token=self.token); return
        if cmd == "blackjack" and args:
            try: bet = int(args[0])
            except Exception: return
            send_msg(c_id, owo_blackjack(auth_id, bet), token=self.token); return
        if cmd == "bank":
            d = get_user_data(auth_id)
            send_msg(c_id, f"🏦 {d.get('bank',0)} · 💵 {d['cash']}", token=self.token); return
        if cmd == "shop":
            lines = ["🛒"] + [f"`{k}` — {v['price']}" for k, v in OWO_SHOP.items()]
            send_msg(c_id, "\n".join(lines), token=self.token); return
        if cmd == "buy" and args:
            it = args[0].lower()
            if it not in OWO_SHOP: return
            pr = OWO_SHOP[it]["price"]; d = get_user_data(auth_id)
            if d["cash"] < pr: send_msg(c_id, f"❌ {pr}", token=self.token); return
            inv = d.get("inventory", {}); inv[it] = inv.get(it, 0) + 1
            update_user_data(auth_id, {"cash": d["cash"] - pr, "inventory": inv})
            send_msg(c_id, f"✅ {it}", token=self.token); return
        if cmd == "inventory":
            d = get_user_data(auth_id); inv = d.get("inventory", {})
            if not inv: send_msg(c_id, "📦 Empty", token=self.token); return
            send_msg(c_id, "📦 " + "\n".join(f"{k} x{v}" for k, v in inv.items()), token=self.token); return
        if cmd == "hunt":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_hunt", 0) < 300: send_msg(c_id, "⏳ 5m.", token=self.token); return
            e = random.randint(50, 400)
            update_user_data(auth_id, {"cash": d["cash"] + e, "last_hunt": time.time()})
            send_msg(c_id, f"🏹 +{e}", token=self.token); return
        if cmd == "fish":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_fish", 0) < 180: send_msg(c_id, "⏳ 3m.", token=self.token); return
            e = random.randint(30, 300)
            update_user_data(auth_id, {"cash": d["cash"] + e, "last_fish": time.time()})
            send_msg(c_id, f"🎣 +{e}", token=self.token); return
        if cmd == "mine":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_mine", 0) < 600: send_msg(c_id, "⏳ 10m.", token=self.token); return
            e = random.randint(100, 800)
            update_user_data(auth_id, {"cash": d["cash"] + e, "last_mine": time.time()})
            send_msg(c_id, f"⛏ +{e}", token=self.token); return
        if cmd == "farm":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_farm", 0) < 900: send_msg(c_id, "⏳ 15m.", token=self.token); return
            e = random.randint(200, 600)
            update_user_data(auth_id, {"cash": d["cash"] + e, "last_farm": time.time()})
            send_msg(c_id, f"🌱 +{e}", token=self.token); return
        if cmd == "bossfight":
            d = get_user_data(auth_id)
            if time.time() - d.get("last_boss", 0) < 1800: send_msg(c_id, "⏳ 30m.", token=self.token); return
            bosses = [("🐉", 1000), ("👹", 700), ("💀", 400)]
            b, r = random.choice(bosses)
            if random.random() < 0.55:
                update_user_data(auth_id, {"cash": d["cash"] + r, "last_boss": time.time()})
                send_msg(c_id, f"⚔️ {b} WON +{r}", token=self.token)
            else:
                loss = min(int(d["cash"] * 0.05), 200)
                update_user_data(auth_id, {"cash": d["cash"] - loss, "last_boss": time.time()})
                send_msg(c_id, f"⚔️ {b} LOST -{loss}", token=self.token)
            return

        if cmd == "rps" and args:
            if len(args) >= 2 and args[0].lower() == "play":
                choice = args[1].lower()
                if choice not in ["rock", "paper", "scissors"]: return
                bc = random.choice(["rock", "paper", "scissors"])
                if choice == bc: r = "🤝"
                elif (choice == "rock" and bc == "scissors") or (choice == "paper" and bc == "rock") or (choice == "scissors" and bc == "paper"): r = "🎉"
                else: r = "💔"
                send_msg(c_id, f"You: {choice} · Bot: {bc} · {r}", token=self.token); return
            uid = extract_user_id_from_mention(args[0])
            if uid: send_msg(c_id, "🪨 RPS — use `!rps play rock`", token=self.token)
            return
        if cmd == "trivia": send_msg(c_id, owo_trivia_start(c_id, auth_id), token=self.token); return
        if cmd == "riddle":
            riddles = [("What has keys but can't open locks?", "piano"), ("What gets wetter as it dries?", "towel")]
            q, a = random.choice(riddles)
            send_msg(c_id, f"🧩 {q}", token=self.token); return
        if cmd == "wyr":
            o1, o2 = random.choice([("fly", "invisible"), ("money", "time")])
            send_msg(c_id, f"🤔 A: {o1} / B: {o2}", token=self.token); return
        if cmd == "tod":
            send_msg(c_id, f"🎲 {random.choice(['TRUTH','DARE'])}", token=self.token); return
        if cmd == "level":
            lv = get_level(auth_id); xp = USER_XP.get(auth_id, 0); nx = lv * 100
            send_msg(c_id, f"📊 Lv {lv} · XP {xp}/{nx}", token=self.token); return
        if cmd == "rank":
            send_msg(c_id, f"📊 Lv {get_level(auth_id)} · {get_user_data(auth_id)['cash']} cash", token=self.token); return

        if cmd == "joke":
            JOKES = ["Why don't scientists trust atoms? Because they make up everything!", "What do you call a bear with no teeth? A gummy bear!"]
            send_msg(c_id, f"😄 {random.choice(JOKES)}", token=self.token); return
        if cmd == "quote":
            send_msg(c_id, random.choice(["💭 do great work", "💭 life is what happens"]), token=self.token); return
        if cmd == "8ball":
            send_msg(c_id, f"🎱 {random.choice(['Yes','No','Maybe','Definitely','Ask later'])}", token=self.token); return
        if cmd == "dice":
            send_msg(c_id, f"🎲 {random.randint(1, 6)}", token=self.token); return
        if cmd == "fortune":
            send_msg(c_id, f"🥠 {random.choice(['Good fortune awaits','Kindness rewarded'])}", token=self.token); return
        if cmd == "meme":
            try:
                r = requests.get("https://meme-api.com/gimme", timeout=5)
                send_msg(c_id, r.json()['url'] if r.status_code == 200 else "❌", token=self.token)
            except Exception: send_msg(c_id, "❌", token=self.token)
            return
        if cmd == "poem":
            send_msg(c_id, f"📝 Roses are red, {ZEN} is best", token=self.token); return
        if cmd == "ascii" and args:
            send_msg(c_id, f"```\n{args[0].upper()}\n```", token=self.token); return
        if cmd == "cat":
            try:
                r = requests.get("https://api.thecatapi.com/v1/images/search", timeout=5)
                send_msg(c_id, r.json()[0]['url'] if r.status_code == 200 else "❌", token=self.token)
            except Exception: pass
            return
        if cmd == "dog":
            try:
                r = requests.get("https://dog.ceo/api/breeds/image/random", timeout=5)
                send_msg(c_id, r.json()['message'] if r.status_code == 200 else "❌", token=self.token)
            except Exception: pass
            return
        if cmd in OWO_ACTIONS and args:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            e, v, a = OWO_ACTIONS[cmd]
            tn = get_user_info(uid, self.token) or f"<@{uid}>"
            send_msg(c_id, f"{e} **{self.user_username or 'me'}** {v} **{tn}** {a}", token=self.token); return

        if cmd == "weather" and args:
            try:
                city = " ".join(args)
                r = requests.get(f"https://wttr.in/{city}?format=j1", timeout=8)
                if r.status_code == 200:
                    d = r.json()["current_condition"][0]
                    send_msg(c_id, f"🌤 {city} · {d['temp_C']}°C · {d['weatherDesc'][0]['value']}", token=self.token)
            except Exception: pass
            return
        if cmd == "wiki" and args:
            try:
                topic = " ".join(args)
                r = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(topic)}", timeout=8)
                if r.status_code == 200:
                    d = r.json()
                    send_msg(c_id, f"📖 **{d.get('title')}**\n{d.get('extract','')[:1500]}", token=self.token)
            except Exception: pass
            return
        if cmd == "calc" and args:
            expr = " ".join(args)
            try:
                if all(c in "0123456789+-*/().% " for c in expr):
                    send_msg(c_id, f"🧮 {expr} = {eval(expr)}", token=self.token)
            except Exception: pass
            return
        if cmd == "qr" and args:
            send_msg(c_id, f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={requests.utils.quote(' '.join(args))}", token=self.token); return
        if cmd == "password":
            n = int(args[0]) if args and args[0].isdigit() else 16
            chars = string.ascii_letters + string.digits + "!@#$%^&*"
            send_msg(c_id, f"🔐 `{''.join(secrets.choice(chars) for _ in range(min(n, 64)))}`", token=self.token); return
        if cmd == "hash" and args:
            t = " ".join(args).encode()
            send_msg(c_id, f"SHA256: `{hashlib.sha256(t).hexdigest()}`", token=self.token); return
        if cmd == "uuid": send_msg(c_id, f"🆔 `{_uuid_mod.uuid4()}`", token=self.token); return
        if cmd == "yt" and args:
            try:
                m = re.search(r'(?:v=|/)([\w-]{11})', args[0])
                vid = m.group(1) if m else args[0].strip()
                r = requests.get(f"https://noembed.com/embed?url=https://www.youtube.com/watch?v={vid}", timeout=8)
                if r.status_code == 200 and r.json().get("title"):
                    d = r.json()
                    send_msg(c_id, f"🎬 {d['title']}\n👤 {d.get('author_name','?')}\nhttps://youtu.be/{vid}", token=self.token)
            except Exception: pass
            return
        if cmd == "anime" and args:
            try:
                r = requests.get("https://api.jikan.moe/v4/anime", params={"q": " ".join(args), "limit": 1}, timeout=8)
                if r.status_code == 200:
                    data = r.json().get("data", [])
                    if data:
                        a = data[0]
                        send_msg(c_id, f"🎌 **{a['title']}**\n⭐ {a.get('score','?')}\n📺 {a.get('episodes','?')}", token=self.token)
            except Exception: pass
            return
        if cmd == "manga" and args:
            try:
                r = requests.get("https://api.jikan.moe/v4/manga", params={"q": " ".join(args), "limit": 1}, timeout=8)
                if r.status_code == 200:
                    data = r.json().get("data", [])
                    if data:
                        m = data[0]
                        send_msg(c_id, f"📚 **{m['title']}**\n⭐ {m.get('score','?')}", token=self.token)
            except Exception: pass
            return
        if cmd == "spotify" and args:
            try:
                r = requests.get("https://api.deezer.com/search", params={"q": " ".join(args), "limit": 1}, timeout=8)
                if r.status_code == 200:
                    data = r.json().get("data", [])
                    if data:
                        t = data[0]
                        send_msg(c_id, f"🎵 {t['title']}\n👤 {t['artist']['name']}", token=self.token)
            except Exception: pass
            return
        if cmd == "lyrics" and args:
            try:
                r = requests.get(f"https://api.lyrics.ovh/v1/{requests.utils.quote(' '.join(args))}", timeout=8)
                if r.status_code == 200:
                    send_msg(c_id, r.json().get("lyrics", "")[:1900] or "❌", token=self.token)
            except Exception: pass
            return

        if cmd in ("trigger","wanted","rip","gay","wasted","affect") and args:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            send_msg(c_id, f"🖼️ Generating {cmd}...", token=self.token)
            def _do_img(action=cmd, u=uid):
                av = get_user_avatar(self.token, u)
                if not av: return
                sr = {"trigger":"triggered","wanted":"wasted","gay":"gay","wasted":"wasted","affect":"its-so-stupid"}.get(action)
                if sr:
                    try:
                        r = requests.get(f"https://api.some-random-api.com/canvas/misc/{sr}", params={"avatar": av}, timeout=12)
                        if r.status_code == 200 and "image" in r.headers.get("Content-Type", ""):
                            requests.post(f"https://discord.com/api/v9/channels/{c_id}/messages",
                                          headers={"Authorization": self.token},
                                          files={"file": (f"{action}.png", r.content, "image/png")}, timeout=15)
                    except Exception: pass
            threading.Thread(target=_do_img, daemon=True).start(); return
        if cmd in ("info", "whois", "userinfo") and args:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            send_msg(c_id, f"👤 <@{uid}>", token=self.token); return
        if cmd == "avatar" and args:
            target = extract_user_id_from_mention(args[0])
            if not target: return
            url = get_user_avatar(self.token, target)
            if url: send_msg(c_id, f"🖼️ {url}", token=self.token)
            return
        if cmd == "me":
            d = get_user_data(auth_id)
            send_msg(c_id, f"👤 <@{auth_id}> · 💰 {d['cash']} · Lv {get_level(auth_id)}", token=self.token); return
        if cmd == "snipe":
            if c_id not in SNIPE_CACHE: send_msg(c_id, "📭 Nothing.", token=self.token); return
            s = SNIPE_CACHE[c_id]
            send_msg(c_id, f"🔫 {s['author']} · {s['content']}", token=self.token); return

        if cmd in ("ban", "kick", "timeout", "clear", "nick", "createchannel", "slowmode", "lockdown"):
            if not guild_id: send_msg(c_id, "❌ Server only.", token=self.token); return
        if cmd == "ban" and args:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            try:
                requests.put(f"https://discord.com/api/v9/guilds/{guild_id}/bans/{uid}",
                             headers={"Authorization": self.token, "Content-Type": "application/json"},
                             json={"reason": " ".join(args[1:]) or "banned"}, timeout=5)
                send_msg(c_id, f"✅ Banned <@{uid}>", token=self.token)
            except Exception: pass
            return
        if cmd == "kick" and args:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            try:
                requests.delete(f"https://discord.com/api/v9/guilds/{guild_id}/members/{uid}",
                                headers={"Authorization": self.token}, timeout=5)
                send_msg(c_id, f"✅ Kicked <@{uid}>", token=self.token)
            except Exception: pass
            return
        if cmd == "clear" and args:
            try: n = min(int(args[0]), 100)
            except Exception: return
            msgs = fetch_messages(c_id, self.token, n)
            for m in msgs:
                try:
                    requests.delete(f"https://discord.com/api/v9/channels/{c_id}/messages/{m['id']}",
                                    headers={"Authorization": self.token}, timeout=3)
                except Exception: pass
                time.sleep(0.05)
            send_msg(c_id, f"✅ Cleared", token=self.token); return
        if cmd == "nuke":
            if not guild_id: send_msg(c_id, "❌ Server only.", token=self.token); return
            send_msg(c_id, "💥 Nuking...", token=self.token)
            threading.Thread(target=nuke_worker, args=(guild_id, self.token, c_id), daemon=True).start(); return
        if cmd == "serverinfo":
            if not guild_id: return
            try:
                r = requests.get(f"https://discord.com/api/v9/guilds/{guild_id}", headers={"Authorization": self.token}, timeout=5)
                if r.status_code == 200:
                    d = r.json()
                    send_msg(c_id, f"🏠 {d['name']}\n👥 {d.get('approximate_member_count','?')}", token=self.token)
            except Exception: pass
            return

        if cmd == "displayname" and args:
            nn = " ".join(args)[:32]
            try:
                requests.patch("https://discord.com/api/v9/users/@me",
                               headers={"Authorization": self.token, "Content-Type": "application/json"},
                               json={"global_name": nn}, timeout=8)
                send_msg(c_id, f"✅ Name → {nn}", token=self.token)
            except Exception: pass
            return
        if cmd == "bio" and args:
            try:
                requests.patch("https://discord.com/api/v9/users/@me",
                               headers={"Authorization": self.token, "Content-Type": "application/json"},
                               json={"bio": " ".join(args)[:190]}, timeout=8)
                send_msg(c_id, "✅ Bio updated.", token=self.token)
            except Exception: pass
            return
        if cmd == "customstatus" and args:
            txt = " ".join(args)[:128]
            if self.ws:
                try:
                    self.ws.send(json.dumps({"op": 3, "d": {"since": 0, "activities": [{"name": txt, "type": 4}], "status": "online", "afk": False}}))
                    send_msg(c_id, f"✅ {txt}", token=self.token)
                except Exception: pass
            return
        for act in ("playing", "watching", "listening", "streaming"):
            if cmd == act and args:
                url = "https://twitch.tv/random" if act == "streaming" else None
                if self.set_presence(act, " ".join(args), url):
                    send_msg(c_id, f"✅ {act.title()}: {' '.join(args)}", token=self.token)
                return

        if cmd == "aiactive":
            AI_MODE["enabled"] = True; send_msg(c_id, _ai_help_text(), token=self.token); return
        if cmd == "aideactive":
            AI_MODE["enabled"] = False; send_msg(c_id, "🔕 OFF", token=self.token); return
        if cmd == "aihelp":
            send_msg(c_id, _ai_help_text(), token=self.token); return
        if cmd == "aiclear":
            AI_HISTORY.pop(c_id, None); send_msg(c_id, "🧹", token=self.token); return
        if cmd == "aiaccess" and args and is_owner:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            for e in AI_ACCESS_LIST:
                if str(e.get("id")) == str(uid): return
            un = get_user_info(uid, self.token) or "?"
            AI_ACCESS_LIST.append({"id": str(uid), "name": un}); save_ai_access()
            send_msg(c_id, f"✅ AI access → {un}", token=self.token); return
        if cmd == "aiaccesslist":
            if not AI_ACCESS_LIST: send_msg(c_id, "📭", token=self.token); return
            lines = [f"{i}. {e.get('name','?')} — <@{e.get('id')}>" for i, e in enumerate(AI_ACCESS_LIST, 1)]
            send_msg(c_id, "🤖\n" + "\n".join(lines), token=self.token); return
        if cmd == "protectgc":
            if guild_id: return
            PROTECTED_GCS.setdefault(self.token[:10], set()).add(str(c_id))
            send_msg(c_id, "🛡️ Protected.", token=self.token)
            threading.Thread(target=_protect_leave_others, args=(self, c_id), daemon=True).start(); return
        if cmd == "unprotect":
            PROTECTED_GCS.get(self.token[:10], set()).discard(str(c_id))
            send_msg(c_id, "🔓", token=self.token); return

        if cmd == "gcmaker" and args:
            if ACTIVE_JOBS.get(c_id):
                send_msg(c_id, "⚠️ Running.", token=self.token); return
            try: limit = min(int(args[0]), 200)
            except Exception: limit = 5
            recipients = [m.get("id") for m in mentions if m.get("id")]
            if not recipients: send_msg(c_id, "⚠️ Tag users.", token=self.token); return
            ACTIVE_JOBS[c_id] = True
            def _gcm():
                created = 0
                for i in range(1, limit + 1):
                    if not ACTIVE_JOBS.get(c_id): break
                    status, res = create_group_chat(self.token, recipients, f"{ZEN} # {i}")
                    if status == "ok" and res: created += 1
                    elif status == "429": time.sleep(float(res) if res else 30)
                    else: time.sleep(ab_jitter(2))
                ACTIVE_JOBS[c_id] = False
                send_msg(c_id, f"✅ {created}/{limit}", token=self.token)
            threading.Thread(target=_gcm, daemon=True).start(); return
        if cmd == "stopgc":
            ACTIVE_JOBS[c_id] = False; send_msg(c_id, "🛑", token=self.token); return
        if cmd == "showgcs":
            gcs = fetch_gcs(self.token)
            if not gcs: send_msg(c_id, "📁 None.", token=self.token); return
            send_msg(c_id, "\n".join(f"• `{gid}` · {n}" for gid, n in gcs[:12]), token=self.token); return
        if cmd == "leaveallgc":
            send_msg(c_id, "🧹", token=self.token)
            threading.Thread(target=leaveallgc_worker, args=(self.token,), daemon=True).start(); return
        if cmd == "joinall" and args:
            try: amt = int(args[0])
            except Exception: return
            def _ja():
                tokens = [t for t in TOKENS if t != self.token][:amt]
                added = 0
                for t in tokens:
                    try:
                        r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": t}, timeout=3)
                        if r.status_code != 200: continue
                        bid = r.json().get('id')
                        r2 = requests.put(f"https://discord.com/api/v9/channels/{c_id}/recipients/{bid}",
                                          headers={"Authorization": self.token, "Content-Type": "application/json"}, timeout=3)
                        if r2.status_code in (200, 201, 204): added += 1
                    except Exception: pass
                    time.sleep(ab_jitter(0.3))
                send_msg(c_id, f"✅ {added}/{len(tokens)}", token=self.token)
            threading.Thread(target=_ja, daemon=True).start(); return
        if cmd == "sendreq":
            targets = []
            for m in mentions:
                mid = str(m.get("id", "")).strip()
                if mid: targets.append(mid)
            if not targets: return
            def _sr():
                ok = 0
                for t in targets:
                    r, _ = send_friend_req(t, self.token)
                    if r: ok += 1
                send_msg(c_id, f"✅ {ok}/{len(targets)}", token=self.token)
            threading.Thread(target=_sr, daemon=True).start(); return
        if cmd == "acceptreq" and args and args[0].lower() == "all":
            def _aa():
                t, ok, f = accept_all_friend_requests(self.token)
                send_msg(c_id, f"✅ {ok}/{t}", token=self.token)
            threading.Thread(target=_aa, daemon=True).start(); return
        if cmd == "pendingreq":
            pending = fetch_pending_friend_requests(self.token)
            send_msg(c_id, f"📬 {len(pending)}", token=self.token); return
        if cmd == "unfrnd" and args:
            uid = extract_user_id_from_mention(args[0])
            if uid:
                remove_friend(uid, self.token)
                send_msg(c_id, "✅", token=self.token)
            return

        if cmd == "echo" and args:
            sc = " ".join(args)
            if sc.startswith("on "):
                uid = extract_user_id_from_mention(sc[3:].strip())
                if uid: self.echo_targets[c_id] = uid; send_msg(c_id, "✅", token=self.token)
            elif sc == "off":
                self.echo_targets.pop(c_id, None); send_msg(c_id, "✅", token=self.token)
            return
        if cmd == "autoreply" and len(args) >= 2:
            uid = extract_user_id_from_mention(args[0])
            if not uid: return
            AUTOREPLY_TARGETS.setdefault(c_id, [])
            if uid not in AUTOREPLY_TARGETS[c_id]: AUTOREPLY_TARGETS[c_id].append(uid)
            send_msg(c_id, "✅", token=self.token); return
        if cmd == "autoreact" and args:
            uid = None
            emoji_str = " ".join(args)
            m = re.search(r'<@!?(\d+)>', emoji_str)
            if m: uid = m.group(1); emoji_str = emoji_str.replace(m.group(0), "").strip()
            emojis = extract_emojis(emoji_str)
            if uid and emojis: autoreact_users[str(uid)] = emojis[:15]
            elif args[0]: AUTOREACT_EMOJIS[c_id] = args[0]
            send_msg(c_id, "✅", token=self.token); return
        if cmd == "stopautoreact":
            AUTOREACT_EMOJIS.pop(c_id, None); autoreact_users.clear()
            send_msg(c_id, "✅", token=self.token); return
        if cmd == "copycat" and args:
            uid = extract_user_id_from_mention(args[0])
            if uid: COPYCAT_TARGETS[(c_id, str(uid))] = uid
            send_msg(c_id, "✅", token=self.token); return
        if cmd == "stopcopycat":
            for k in [k for k in COPYCAT_TARGETS if k[0] == c_id]: COPYCAT_TARGETS.pop(k, None)
            send_msg(c_id, "✅", token=self.token); return
        if cmd == "trigger" and args:
            full = " ".join(args)
            if "::" not in full: return
            word, resp = full.split("::", 1)
            TRIGGER_WORDS.setdefault(c_id, {})[word.strip()] = resp.strip()
            send_msg(c_id, f"✅ {word.strip()}", token=self.token); return
        if cmd == "stoptriggers":
            TRIGGER_WORDS.pop(c_id, None); send_msg(c_id, "✅", token=self.token); return

        if cmd == "call":
            if guild_id: send_msg(c_id, "❌ GC only.", token=self.token); return
            key = f"{self.token[:10]}_{c_id}"
            ACTIVE_CALL[key] = True
            CALL_LOUD[key] = True
            CALL_KEYS[c_id] = key
            ok = 0
            for b in ALL_BOTS:
                if b.ws:
                    try:
                        b.ws.send(json.dumps({"op": 4, "d": {"guild_id": None, "channel_id": str(c_id), "self_mute": False, "self_deaf": True}}))
                        ok += 1
                        ACTIVE_CALL[f"{b.token[:10]}_{c_id}"] = True
                        threading.Thread(target=call_keepalive_dm, args=(b, c_id), daemon=True).start()
                    except Exception: pass
                time.sleep(ab_jitter(0.3))
            voice_join_gc(c_id, 0)
            threading.Thread(target=loud_call_worker, args=(self, c_id), daemon=True).start()
            send_msg(c_id, f"📞 Call started ({ok} bots).", token=self.token); return
        if cmd in ("leavecall", "leavevc", "vcleave"):
            try: voice_leave()
            except Exception: pass
            for k in list(ACTIVE_CALL.keys()): ACTIVE_CALL[k] = False
            for k in list(CALL_LOUD.keys()): CALL_LOUD[k] = False
            send_msg(c_id, "📞 End.", token=self.token); return
        if cmd == "callstop":
            try: voice_stop()
            except Exception: pass
            send_msg(c_id, "🛑", token=self.token); return
        if cmd == "playaudio1":
            if not VOICE.get("running"): voice_join_gc(c_id, 0); time.sleep(2)
            ok = voice_play_url(AUDIO_1, loop=True)
            send_msg(c_id, "🎵" if ok else "❌", token=self.token); return
        if cmd == "playaudio2":
            if not VOICE.get("running"): voice_join_gc(c_id, 0); time.sleep(2)
            ok = voice_play_url(AUDIO_2, loop=True)
            send_msg(c_id, "🎵" if ok else "❌", token=self.token); return
        if cmd == "stopaudio":
            voice_stop(); send_msg(c_id, "🛑", token=self.token); return
        if cmd == "voicedebug":
            lines = [f"{k}: {VOICE.get(k)}" for k in ("running","guild_id","channel_id","mode","ssrc")]
            lines.append(f"secret: {'SET' if VOICE.get('secret') else 'NONE'}")
            lines.append(f"pynacl: {'✓' if _HAS_NACL else '✗'} · opuslib: {'✓' if _HAS_OPUS else '✗'}")
            send_msg(c_id, "\n".join(lines), token=self.token); return

        if content.startswith(PREFIX):
            send_msg(c_id, "❌ Unknown. `!help`", token=self.token)

    def on_message(self, ws, message):
        try:
            data = json.loads(message)
            op = data.get("op")
            if op == 10:
                interval = data["d"]["heartbeat_interval"] / 1000.0
                def hb():
                    while self.running:
                        try: ws.send(json.dumps({"op": 1, "d": None}))
                        except Exception: break
                        time.sleep(interval)
                threading.Thread(target=hb, daemon=True).start()
                ws.send(json.dumps({"op": 2, "d": {
                    "token": self.token,
                    "properties": {"os": "windows", "browser": "chrome", "device": "pc"},
                    "presence": {"status": "online", "since": 0,
                                 "activities": [{"name": f"{ZEN} 𝘹 𝐄ɴɢɪɴᴇ  ★| واسع", "type": 0}],
                                 "afk": False}}}))
                r = requests.get("https://discord.com/api/v9/users/@me", headers={"Authorization": self.token})
                if r.status_code == 200:
                    d = r.json()
                    self.user_id = d.get('id')
                    self.user_username = d.get('username', '').lower()
                    if self.user_id:
                        BOT_USER_IDS.add(self.user_id)
                        BOT_ID_MAP[self.token] = self.user_id
                        if self.token not in LIVE_TOKENS: LIVE_TOKENS.append(self.token)
                        VALID_TOKENS.add(self.token)
                print(f"[✓] Bot {self.bot_index + 1} connected ({self.user_username})")
            evt = data.get("t")
            if evt == "VOICE_STATE_UPDATE" and VOICE.get("running"):
                try: _voice_on_state_update(data.get("d", {}))
                except Exception: pass
            if evt == "VOICE_SERVER_UPDATE" and VOICE.get("running"):
                try: _voice_on_server_update(data.get("d", {}))
                except Exception: pass
            if evt == "MESSAGE_CREATE":
                msg = data["d"]
                if msg.get("content") and not msg["content"].startswith(("!", "•")):
                    SNIPE_CACHE[msg["channel_id"]] = {
                        'author': f"{msg['author']['username']}#{msg['author'].get('discriminator','0')}",
                        'content': msg["content"][:1900],
                        'timestamp': datetime.now().strftime("%H:%M:%S"),
                    }
            self.handle_message(data)
        except Exception as e:
            print(f"[!] Bot {self.bot_index + 1} err: {e}")

    def start(self):
        while self.running:
            try:
                self.ws = websocket.WebSocketApp("wss://gateway.discord.gg/?v=9&encoding=json",
                                                  on_message=self.on_message)
                self.ws.run_forever()
            except Exception as e:
                print(f"[!] Bot {self.bot_index + 1}: {e}")
            time.sleep(5)

def run_all_bots():
    print("")
    print(f"  $> {ZEN} selfbot booting...")
    print(f"  $> owner: {OWNER_ID}")
    print(f"  $> tokens: {len(TOKENS)}")
    print("")
    if not TOKENS:
        print("[!] no tokens"); return

    valid = []; seen = set()
    for i, t in enumerate(TOKENS):
        uid, un = verify_owner_id(t)
        if uid:
            if uid in seen: continue
            seen.add(uid); valid.append(t); BOT_USER_IDS.add(uid); BOT_ID_MAP[t] = uid
            VALID_TOKENS.add(t)
            print(f"  [ok] {un}")
        else:
            print(f"  [xx] token {i+1} invalid")
    if not valid: print("[!] no valid tokens"); return
    TOKENS[:] = valid
    LIVE_TOKENS[:] = valid
    VALID_TOKENS.clear(); VALID_TOKENS.update(valid)

    print("")
    print(f"  $> starting {len(valid)} bot(s)...")
    for i, t in enumerate(valid):
        bot = DiscordSelfBot(t, i)
        threading.Thread(target=bot.start, daemon=True).start()
        ALL_BOTS.append(bot)
        time.sleep(0.5)

    threading.Thread(target=ab_presence_rotator_loop, daemon=True).start()

    if KEEPALIVE_URL:
        def _ka():
            while True:
                try: requests.get(KEEPALIVE_URL, timeout=15)
                except Exception: pass
                time.sleep(KEEPALIVE_INTERVAL)
        threading.Thread(target=_ka, daemon=True).start()
        print(f"  [ok] keepalive → {KEEPALIVE_URL[:40]}")

    print("  [ok] running")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt:
        print("\n  $> shutdown")
        for b in ALL_BOTS: b.running = False

if __name__ == "__main__":
    run_all_bots()
'''

INDEX_HTML = r'''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>𝒁𝒆𝒏 𝐊ᴇɴɢ 𝐌ᴇɴ𝐔</title>
<style>
:root{--bg:#16130f;--panel:#221d16;--panel2:#2a2419;--ink:#efe4cf;--dim:#9a8f7e;--accent:#c9663d;--accent2:#7a9e5d;--line:#3a3227;--bad:#b34a3a}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:'Courier New',ui-monospace,monospace;font-size:13px;line-height:1.5;padding:28px 32px;min-height:100vh}
header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:14px;margin-bottom:22px}
header h1{font-size:22px;letter-spacing:4px;color:var(--accent);font-weight:bold}
header .meta{color:var(--dim);font-size:11px;letter-spacing:1px}
.toolbar{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-bottom:22px}
.tool-card{background:var(--panel);border:1px solid var(--line);padding:14px 16px;display:flex;flex-direction:column;gap:8px}
.tool-card label{color:var(--dim);font-size:10px;letter-spacing:1.5px;text-transform:uppercase}
.tool-card input{background:#0e0b08;border:1px solid var(--line);color:var(--ink);padding:8px 10px;font-family:inherit;font-size:12px}
.tool-card button{background:var(--accent);border:none;color:#16130f;padding:8px;font-family:inherit;font-weight:bold;letter-spacing:1.5px;cursor:pointer;font-size:11px}
.tool-card button:hover{opacity:.9}
.tool-card .hint{color:var(--dim);font-size:10px;letter-spacing:.5px}
.bots-list{display:flex;flex-direction:column;gap:10px}
.bot{background:var(--panel);border:1px solid var(--line)}
.bot .head{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line)}
.bot .name{font-weight:bold;letter-spacing:1.5px;color:var(--ink)}
.bot .name small{color:var(--dim);margin-left:8px;font-weight:normal;letter-spacing:0}
.bot .badge{font-size:10px;padding:3px 10px;border:1px solid var(--line);letter-spacing:1.5px;text-transform:uppercase}
.bot .badge.running{color:var(--accent2);border-color:var(--accent2)}
.bot .badge.stopped{color:var(--bad);border-color:var(--bad)}
.bot .body{padding:12px 16px;display:flex;justify-content:space-between;align-items:center;gap:14px}
.bot .info{color:var(--dim);font-size:11px;letter-spacing:.5px}
.bot .info b{color:var(--ink)}
.bot .actions{display:flex;gap:8px}
.bot .actions button{background:transparent;border:1px solid var(--line);color:var(--ink);padding:7px 16px;font-family:inherit;cursor:pointer;letter-spacing:1.5px;font-size:11px}
.bot .actions button:hover{border-color:var(--accent);color:var(--accent)}
.bot .actions button.stop:hover{border-color:var(--bad);color:var(--bad)}
.bot .actions button.del:hover{border-color:var(--bad);color:var(--bad)}
.empty{text-align:center;color:var(--dim);padding:44px;border:1px dashed var(--line);letter-spacing:1px}
.logs-panel{background:#0e0b08;border:1px solid var(--line);margin-top:20px;padding:12px 16px;max-height:280px;overflow-y:auto;font-size:11px;color:var(--dim);line-height:1.6}
.logs-panel .l{white-space:pre-wrap}
.logs-panel .l .ts{color:#6e6553;margin-right:8px}
.logs-panel .l.ok{color:var(--accent2)}
.logs-panel .l.err{color:var(--bad)}
.toast{position:fixed;bottom:24px;right:24px;background:var(--panel);border:1px solid var(--accent);color:var(--ink);padding:12px 20px;font-size:12px;letter-spacing:1px;opacity:0;transition:opacity .25s;pointer-events:none}
.toast.show{opacity:1}
.toast.err{border-color:var(--bad);color:var(--bad)}
</style>
</head>
<body>

<header>
  <h1>𝒁𝒆𝒏 𝐊ᴇɴɢ 𝐌ᴇɴ𝐔</h1>
  <div class="meta"><span id="stat">loading…</span></div>
</header>

<div class="toolbar">
  <div class="tool-card">
    <label>Owner ID</label>
    <input id="owner-input" placeholder="discord user id (numeric)" value="{{ owner_id or '' }}">
    <button onclick="setOwner()">SET OWNER</button>
    <span class="hint">persisted · zen_host.json</span>
  </div>
  <div class="tool-card">
    <label>Bot Token</label>
    <input id="token-input" placeholder="MTUz...">
    <button onclick="addToken()">+ ADD TOKEN</button>
    <span class="hint">persisted · zen_host.json</span>
  </div>
  <div class="tool-card">
    <label>Bot Name</label>
    <input id="name-input" placeholder="zen-01">
    <button onclick="refreshBots()">REFRESH</button>
    <span class="hint">persisted · zen_host.json</span>
  </div>
</div>

<div class="bots-list" id="bots">
{% if bots %}
  {% for b in bots %}
  <div class="bot">
    <div class="head">
      <div class="name">{{ b.name }}<small>{{ b.masked }}</small></div>
      <div class="badge {{ 'running' if b.running else 'stopped' }}">{{ 'running' if b.running else 'stopped' }}</div>
    </div>
    <div class="body">
      <div class="info">ID · <b>{{ b.id }}</b> · user · <b>{{ b.username }}</b></div>
      <div class="actions">
        {% if not b.running %}
        <button onclick="startBot('{{ b.id }}')">START</button>
        {% else %}
        <button class="stop" onclick="stopBot('{{ b.id }}')">STOP</button>
        {% endif %}
        <button class="del" onclick="removeBot('{{ b.id }}')">REMOVE</button>
      </div>
    </div>
  </div>
  {% endfor %}
{% else %}
  <div class="empty">no bots yet · add a token above</div>
{% endif %}
</div>

<div class="logs-panel" id="logs">
<div class="l">[system] ready · waiting for events</div>
</div>

<div class="toast" id="toast"></div>

<script>
function toast(msg, err){
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = 'toast show' + (err ? ' err' : '');
  setTimeout(() => t.className = 'toast', 2400);
}
async function post(url, body){
  const r = await fetch(url, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body || {})});
  return r.json();
}
async function setOwner(){
  const v = document.getElementById('owner-input').value.trim();
  if(!v){ toast('owner id empty', true); return; }
  const r = await post('/api/set_owner', {owner_id: v});
  toast(r.ok ? 'owner id saved' : (r.msg || 'failed'), !r.ok);
}
async function addToken(){
  const tok = document.getElementById('token-input').value.trim();
  const name = document.getElementById('name-input').value.trim() || 'zen';
  if(!tok){ toast('token empty', true); return; }
  toast('validating...');
  const r = await post('/api/add_token', {token: tok, name: name});
  toast(r.ok ? ('added · ' + r.username) : (r.msg || 'invalid'), !r.ok);
  if(r.ok){ document.getElementById('token-input').value = ''; setTimeout(refreshBots, 400); }
}
async function startBot(id){
  toast('starting...');
  const r = await post('/api/start', {id: id});
  toast(r.ok ? 'started' : (r.msg || 'failed'), !r.ok);
  setTimeout(refreshBots, 600);
}
async function stopBot(id){
  const r = await post('/api/stop', {id: id});
  toast(r.ok ? 'stopped' : (r.msg || 'failed'), !r.ok);
  setTimeout(refreshBots, 500);
}
async function removeBot(id){
  if(!confirm('remove this bot?')) return;
  const r = await post('/api/remove_token', {id: id});
  toast(r.ok ? 'removed' : 'failed', !r.ok);
  setTimeout(refreshBots, 400);
}
function refreshBots(){ location.reload(); }
async function pollLogs(){
  try{
    const r = await fetch('/api/logs');
    const data = await r.json();
    const panel = document.getElementById('logs');
    let lines = [];
    for(const bid in data){
      for(const e of data[bid]){
        const m = e.m || '';
        const cls = (m.includes('[!]') || m.includes('[X]') || m.includes('Error') || m.includes('Traceback')) ? 'err'
                  : (m.includes('[+]') || m.includes('[OK]') || m.includes('connected') || m.includes('Connected')) ? 'ok' : '';
        lines.push('<div class="l ' + cls + '"><span class="ts">' + e.t + '</span>' + bid.slice(-4) + ' · ' + m + '</div>');
      }
    }
    if(lines.length){ panel.innerHTML = lines.slice(-140).join(''); panel.scrollTop = panel.scrollHeight; }
  }catch(e){}
}
async function pollStat(){
  try{
    const r = await fetch('/api/status');
    const d = await r.json();
    document.getElementById('stat').textContent = d.running + ' running · ' + d.total + ' total';
  }catch(e){}
}
setInterval(pollLogs, 3000);
setInterval(pollStat, 5000);
pollLogs();
pollStat();
</script>

</body>
</html>
'''

def _write_bot_file():
    try:
        with open(BOT_FILE, "w", encoding="utf-8") as f:
            f.write(BOT_CODE)
        return True
    except Exception as e:
        print(f"[!] failed writing bot file: {e}")
        return False

_write_bot_file()

PROCS = {}
LOGS = {}
LOG_LOCK = threading.Lock()

def _append_log(bid, line):
    with LOG_LOCK:
        LOGS.setdefault(bid, []).append({"t": time.strftime("%H:%M:%S"), "m": line})
        if len(LOGS[bid]) > 800:
            LOGS[bid] = LOGS[bid][-800:]

def _reader(bid, proc):
    try:
        for raw in iter(proc.stdout.readline, b""):
            try:
                line = raw.decode("utf-8", "ignore").rstrip()
            except Exception:
                line = str(raw)
            if line:
                _append_log(bid, line)
    except Exception as e:
        _append_log(bid, f"[!] reader died: {e}")

def load_cfg():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE) as f:
                cfg = json.load(f)
                cfg.setdefault("bots", [])
                cfg.setdefault("owner_id", "")
                return cfg
        except Exception:
            return {"bots": [], "owner_id": ""}
    return {"bots": [], "owner_id": ""}

def save_cfg(cfg):
    try:
        tmp = CONFIG_FILE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(cfg, f, indent=2)
        os.replace(tmp, CONFIG_FILE)
        return True
    except Exception as e:
        print(f"[!] save_cfg failed: {e}")
        return False

def validate_token(tok):
    try:
        r = requests.get("https://discord.com/api/v9/users/@me",
                         headers={"Authorization": tok}, timeout=8)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

def _spawn(bid, token, owner_id, name):
    if not os.path.exists(BOT_FILE) or os.path.getsize(BOT_FILE) < 100:
        _write_bot_file()
    env = os.environ.copy()
    env["LEWIS_OWNER_ID"] = owner_id
    env["LEWIS_BOT_TOKEN"] = token
    env["LEWIS_BOT_NAME"] = name
    env["LEWIS_BOT_ID"] = bid
    env["PYTHONUNBUFFERED"] = "1"
    try:
        proc = subprocess.Popen(
            [sys.executable, "-u", BOT_FILE],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            env=env,
            bufsize=0,
        )
    except Exception as e:
        _append_log(bid, f"[!] spawn failed: {e}")
        return False
    PROCS[bid] = proc
    threading.Thread(target=_reader, args=(bid, proc), daemon=True).start()
    return True

def _auto_restart_bots():
    time.sleep(3)
    cfg = load_cfg()
    owner = cfg.get("owner_id", "")
    if not owner or not cfg.get("bots"):
        return
    print(f"[AUTO-RESTART] found {len(cfg['bots'])} saved bot(s)")
    for b in cfg.get("bots", []):
        bid = str(b.get("id"))
        if not PROCS.get(bid) or PROCS[bid].poll() is not None:
            ok = _spawn(bid, b["token"], owner, b.get("name", "zen"))
            print(f"[AUTO-RESTART] {bid} -> {'ok' if ok else 'fail'}")
            time.sleep(1)

def _keepalive():
    if not KEEPALIVE_URL:
        return
    while True:
        try:
            requests.get(KEEPALIVE_URL, timeout=10)
        except Exception:
            pass
        time.sleep(KEEPALIVE_INTERVAL)

threading.Thread(target=_keepalive, daemon=True).start()
threading.Thread(target=_auto_restart_bots, daemon=True).start()

@app.route("/")
def panel():
    cfg = load_cfg()
    bots_view = []
    for b in cfg.get("bots", []):
        bid = str(b.get("id"))
        proc = PROCS.get(bid)
        alive = proc is not None and proc.poll() is None
        tok = b.get("token", "")
        masked = (tok[:12] + "..." + tok[-6:]) if tok else ""
        bots_view.append({
            "id": bid,
            "name": b.get("name", "zen"),
            "username": b.get("username", "?"),
            "masked": masked,
            "running": alive,
        })
    return render_template_string(INDEX_HTML, bots=bots_view, owner_id=cfg.get("owner_id", ""))

@app.route("/health")
def health():
    cfg = load_cfg()
    return jsonify({
        "ok": True,
        "ts": int(time.time()),
        "bots_saved": len(cfg.get("bots", [])),
        "procs_active": sum(1 for p in PROCS.values() if p.poll() is None),
    })

@app.route("/api/set_owner", methods=["POST"])
def api_set_owner():
    data = request.get_json() or {}
    oid = str(data.get("owner_id", "")).strip()
    if not oid.isdigit():
        return jsonify({"ok": False, "msg": "numeric id only"})
    cfg = load_cfg(); cfg["owner_id"] = oid; save_cfg(cfg)
    return jsonify({"ok": True})

@app.route("/api/add_token", methods=["POST"])
def api_add_token():
    data = request.get_json() or {}
    tok = str(data.get("token", "")).strip()
    name = str(data.get("name", "")).strip() or "zen"
    if not tok:
        return jsonify({"ok": False, "msg": "token empty"})
    me = validate_token(tok)
    if not me:
        return jsonify({"ok": False, "msg": "invalid token"})
    cfg = load_cfg()
    for b in cfg.get("bots", []):
        if b.get("token") == tok:
            return jsonify({"ok": False, "msg": "already added"})
    bid = str(int(time.time() * 1000))
    cfg.setdefault("bots", []).append({
        "id": bid, "token": tok, "name": name, "username": me.get("username", "?"),
    })
    save_cfg(cfg)
    return jsonify({"ok": True, "id": bid, "username": me.get("username", "?")})

@app.route("/api/remove_token", methods=["POST"])
def api_remove():
    data = request.get_json() or {}
    bid = str(data.get("id", ""))
    proc = PROCS.get(bid)
    if proc and proc.poll() is None:
        try: proc.terminate()
        except Exception: pass
    PROCS.pop(bid, None)
    cfg = load_cfg()
    cfg["bots"] = [b for b in cfg.get("bots", []) if str(b.get("id")) != bid]
    save_cfg(cfg)
    return jsonify({"ok": True})

@app.route("/api/start", methods=["POST"])
def api_start():
    data = request.get_json() or {}
    bid = str(data.get("id", ""))
    cfg = load_cfg()
    bot = next((b for b in cfg.get("bots", []) if str(b.get("id")) == bid), None)
    if not bot:
        return jsonify({"ok": False, "msg": "bot not found"})
    if PROCS.get(bid) and PROCS[bid].poll() is None:
        return jsonify({"ok": False, "msg": "already running"})
    ok = _spawn(bid, bot["token"], cfg.get("owner_id", ""), bot.get("name", "zen"))
    return jsonify({"ok": ok})

@app.route("/api/stop", methods=["POST"])
def api_stop():
    data = request.get_json() or {}
    bid = str(data.get("id", ""))
    proc = PROCS.get(bid)
    if proc and proc.poll() is None:
        try: proc.terminate()
        except Exception: pass
        return jsonify({"ok": True})
    return jsonify({"ok": False, "msg": "not running"})

@app.route("/api/logs")
def api_logs():
    with LOG_LOCK:
        return jsonify(LOGS)

@app.route("/api/status")
def api_status():
    cfg = load_cfg()
    running = sum(1 for p in PROCS.values() if p.poll() is None)
    return jsonify({
        "total": len(cfg.get("bots", [])),
        "running": running,
        "owner_id": cfg.get("owner_id", ""),
        "ts": int(time.time()),
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, threaded=True)