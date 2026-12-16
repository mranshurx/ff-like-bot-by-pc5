#---—------------------------------------
# GUEST GENERATOR / @Masterofficialchannel
# CREATED By : @rishu7068 / @mas1er_official
#---—------------------------------------
import os
import sys
import json
import time
import random
import hashlib
import hmac
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# ══════════════════════════════════════════════════════════════════════
#  CONSTANTS
# ══════════════════════════════════════════════════════════════════════

AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
AES_IV  = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
APP_ID = 100067

OAUTH_REGISTER_URL    = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
OAUTH_TOKEN_URL       = "https://100067.connect.garena.com/oauth/guest/token/grant"
MAJOR_REGISTER_URL    = "https://loginbp.ppmainecoonghj.com/MajorRegister"
NEWBIE_URL            = "https://loginbp.ppmainecoonghj.com/ChooseNewbieChoice"
MAJOR_LOGIN_URL       = "https://loginbp.ppmainecoonghj.com/MajorLogin"

GETLOGIN_HOST_IND   = "client.ind.freefiremobile.com"
GETLOGIN_HOST_OTHER = "clientbp.ppmainecoonghj.com"
POST_ACTION_HOST    = "clientbp.freefireind.in"

DATADOME_URL = "https://api-sdk.datadome.co/sdk/"
DDK          = "AE3F04AD3F0D3A462481A337485081"
DATADOME_UA  = "okhttp/4.12.0"

LOG_FILE_DEFAULT = "LoG.json"
X_GA_SV      = "1789636317"
X_GA_SV_POST = "1795840794"


# ══════════════════════════════════════════════════════════════════════
#  THEME (Dark Premium — Teal + Gold)
# ══════════════════════════════════════════════════════════════════════

TEAL   = "\033[38;5;45m"
GOLD   = "\033[38;5;220m"
GRAY   = "\033[38;5;245m"
WHITE  = "\033[38;5;252m"
CORAL  = "\033[38;5;203m"
AMBER  = "\033[38;5;214m"
PURPLE = "\033[38;5;183m"
RESET  = "\033[0m"
BOLD   = "\033[1m"
DIM    = "\033[2m"

W = 66


# ══════════════════════════════════════════════════════════════════════
#  LOGGING (file only — console handled by UI helpers)
# ══════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(threadName)s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler(LOG_FILE_DEFAULT, mode="a", encoding="utf-8")],
)
logger = logging.getLogger("GUEST_GENERATOR")

file_lock  = threading.Lock()
print_lock = threading.Lock()
stop_flag  = threading.Event()


def log_file(level, msg):
    logger.info(f"[{level}] {msg}")


# ══════════════════════════════════════════════════════════════════════
#  UI HELPERS
# ══════════════════════════════════════════════════════════════════════

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def ui_stage(msg):
    with print_lock:
        print(f"  {GRAY}STAGE{RESET}  {TEAL}{msg}{RESET}", flush=True)
    log_file("STAGE", msg)


def ui_ok(msg):
    with print_lock:
        print(f"  {GRAY}OK   {RESET}  {GOLD}✓ {msg}{RESET}", flush=True)
    log_file("OK", msg)


def ui_info(msg):
    with print_lock:
        print(f"  {GRAY}INFO {RESET}  {WHITE}{msg}{RESET}", flush=True)
    log_file("INFO", msg)


def ui_warn(msg):
    with print_lock:
        print(f"  {GRAY}WARN {RESET}  {AMBER}⚠ {msg}{RESET}", flush=True)
    log_file("WARN", msg)


def ui_err(msg):
    with print_lock:
        print(f"  {GRAY}ERR  {RESET}  {CORAL}✗ {msg}{RESET}", flush=True)
    log_file("ERR", msg)


def ui_debug(msg):
    log_file("DBG", msg)


def box_top(label=""):
    if label:
        pad = W - len(label) - 4
        print(f"{TEAL}┌─ {label} {'─'*max(0,pad)}┐{RESET}")
    else:
        print(f"{TEAL}┌{'─'*W}┐{RESET}")


def box_line(text=""):
    import re
    clean = re.sub(r"\033\[[0-9;]*m", "", text)
    pad = W - 2 - len(clean)
    print(f"{TEAL}│{RESET} {text}{' '*max(0,pad)} {TEAL}│{RESET}")


def box_bot():
    print(f"{TEAL}└{'─'*W}┘{RESET}")


def hr():
    print(f"{TEAL}{'─'*W}{RESET}")


def eq():
    print(f"{TEAL}{'═'*W}═{RESET}")


# ══════════════════════════════════════════════════════════════════════
#  INTRO ANIMATION
# ══════════════════════════════════════════════════════════════════════

BANNER = r"""
 ██████╗ ██╗   ██╗███████╗███████╗████████╗
██╔════╝ ██║   ██║██╔════╝██╔════╝╚══██╔══╝
██║  ███╗██║   ██║█████╗  ███████╗   ██║
██║   ██║██║   ██║██╔══╝  ╚════██║   ██║
╚██████╔╝╚██████╔╝███████╗███████║   ██║
 ╚═════╝  ╚═════╝ ╚══════╝╚══════╝   ╚═╝
 ██████╗ ███████╗███╗   ██╗███████╗██████╗  █████╗ ████████╗ ██████╗ ██████╗
██╔════╝ ██╔════╝████╗  ██║██╔════╝██╔══██╗██╔══██╗╚══██╔══╝██╔═══██╗██╔══██╗
██║  ███╗█████╗  ██╔██╗ ██║█████╗  ██████╔╝███████║   ██║   ██║   ██║██████╔╝
██║   ██║██╔══╝  ██║╚██╗██║██╔══╝  ██╔══██╗██╔══██║   ██║   ██║   ██║██╔══██╗
╚██████╔╝███████╗██║ ╚████║███████╗██║  ██║██║  ██║   ██║   ╚██████╔╝██║  ██║
 ╚═════╝ ╚══════╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝
"""


def intro_animation():
    clear_screen()

    print()
    for pct in range(0, 101, 4):
        filled = pct // 4
        bar = "▓" * filled + "░" * (25 - filled)
        print(f"\r   {GRAY}Loading{RESET}  {TEAL}{bar}{RESET}  {GOLD}{pct:3d}%{RESET}",
              end="", flush=True)
        time.sleep(0.03)
    print("\n")

    print(f"{TEAL}{BANNER}{RESET}")
    print(f"{TEAL}{'═'*W}═{RESET}")
    print(f"  {BOLD}{GOLD}👑 JOIN CHANNEL {RESET}  {GRAY}·  @Masterofficialchannel{RESET}".center(70))
    print(f"{TEAL}{'═'*W}═{RESET}\n")
    print(f"  {GRAY}Modified by  :{RESET}  {WHITE}@mas1er_official{RESET}")
    print(f"  {GRAY}Created by   :{RESET}  {WHITE}@rishu7068{RESET}\n")
    print(f"{TEAL}{'─'*W}─{RESET}")

    for pct in range(0, 101, 5):
        filled = pct // 4
        bar = "▓" * filled + "░" * (25 - filled)
        print(f"\r   {GRAY}Initializing engine{RESET}  {TEAL}[{bar}]{RESET}  "
              f"{GOLD}{pct:3d}%{RESET}", end="", flush=True)
        time.sleep(0.04)
    print()
    print(f"{TEAL}{'─'*W}─{RESET}")
    time.sleep(0.3)


# ══════════════════════════════════════════════════════════════════════
#  INPUT HELPERS
# ══════════════════════════════════════════════════════════════════════

def prompt_int(label, default, min_v=1, max_v=9999):
    while True:
        try:
            raw = input(
                f"  {GRAY}▸ {label}{RESET}  "
                f"{GOLD}[{default}]{RESET} {TEAL}›{RESET} "
            ).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            raise KeyboardInterrupt
        if not raw:
            return default
        if raw.lower() == "b":
            return "__BACK__"
        if raw.isdigit() and min_v <= int(raw) <= max_v:
            return int(raw)
        print(f"  {CORAL}✗ Enter a number between {min_v} and {max_v}{RESET}")


def prompt_text(label, default):
    try:
        raw = input(
            f"  {GRAY}▸ {label}{RESET}  "
            f"{GOLD}[{default}]{RESET} {TEAL}›{RESET} "
        ).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise KeyboardInterrupt
    if raw.lower() == "b":
        return "__BACK__"
    return raw or default


def normalize_filename(raw: str, default: str = "accounts.json") -> str:
    raw = raw.strip()
    if not raw:
        return default
    if raw.lower().endswith(".json"):
        return raw
    _, ext = os.path.splitext(raw)
    if ext:
        return raw
    return raw + ".json"


def prompt_filename(label, default="accounts.json"):
    try:
        raw = input(
            f"  {GRAY}▸ {label}{RESET}  "
            f"{GOLD}[{default}]{RESET} {TEAL}›{RESET} "
        ).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise KeyboardInterrupt
    if raw.lower() == "b":
        return "__BACK__"
    name = normalize_filename(raw, default)
    if name != raw and raw:
        print(f"  {GOLD}✓ Auto-saved as : {name}{RESET}")
    return name


# ══════════════════════════════════════════════════════════════════════
#  WIZARD  (suffix step removed — now 4 steps)
# ══════════════════════════════════════════════════════════════════════

def run_wizard():
    while True:
        cfg = {}

        # ── STEP 1 ─────────────────────────────────────
        print()
        eq()
        print(f"  {BOLD}{GOLD}👑 JOIN CHANNEL {RESET}  {GRAY}·  @Masterofficialchannel{RESET}")
        eq()
        print()
        box_top("STEP 1 OF 4")
        box_line()
        box_line("  Kitne accounts generate karne hain?")
        box_line()
        box_bot()
        cfg["qty"] = prompt_int("Quantity", 10)
        if cfg["qty"] == "__BACK__":
            continue

        # ── STEP 2 ───────────────────────────────────── (prefix only)
        print()
        box_top("STEP 2 OF 4")
        box_line()
        box_line("  Name kaise rakhna hai?")
        box_line()
        box_bot()
        cfg["prefix"] = prompt_text("Name Prefix", "FF")
        if cfg["prefix"] == "__BACK__":
            continue
        preview = f"{cfg['prefix']}⁰⁴⁷²¹"
        print(f"  {GRAY}Preview :{RESET}  {GOLD}{preview}{RESET}")

        # ── STEP 3 ─────────────────────────────────────
        print()
        box_top("STEP 3 OF 4")
        box_line()
        box_line("  Concurrency (kitne threads parallel chalें)?")
        box_line()
        box_bot()
        cfg["threads"] = prompt_int("Worker Threads", 5, 1, 30)
        if cfg["threads"] == "__BACK__":
            continue

        # ── STEP 4 ─────────────────────────────────────
        print()
        box_top("STEP 4 OF 4")
        box_line()
        box_line("  Bio text (in-game Bio )?")
        box_line()
        box_bot()
        bio_raw = prompt_text("Bio", "Generated by Master")
        if bio_raw == "__BACK__":
            continue
        cfg["bio"] = bio_raw.replace("\\n", "\n")
        print(f"  {GRAY}Note:{RESET} {DIM}\\n use karo multi-line ke liye.{RESET}")

        # ── STEP 5 (save file — still asked but not numbered) ──
        print()
        box_top("SAVE FILE")
        box_line()
        box_line("  Accounts kis file name se save karein?")
        box_line()
        box_bot()
        cfg["save_file"] = prompt_filename("File Name", "accounts.json")
        if cfg["save_file"] == "__BACK__":
            continue

        # ── REVIEW ─────────────────────────────────────
        print()
        eq()
        print(f"  {BOLD}{GOLD}REVIEW CONFIGURATION{RESET}")
        eq()
        print()
        print(f"   {GRAY}Quantity       {RESET} {WHITE}{cfg['qty']}{RESET}")
        print(f"   {GRAY}Threads        {RESET} {WHITE}{cfg['threads']}{RESET}")
        print(f"   {GRAY}Name Prefix    {RESET} {WHITE}{cfg['prefix']}{RESET}")
        print(f"   {GRAY}Preview Name   {RESET} {GOLD}{preview}{RESET}")
        print(f"   {GRAY}Bio            {RESET} {WHITE}{cfg['bio']}{RESET}")
        print(f"   {GRAY}Save File      {RESET} {GOLD}{cfg['save_file']}{RESET}")
        print()
        hr()
        print(f"   {GOLD}[ ENTER ]{RESET}  Start Generation")
        print(f"   {GRAY}[  b  ]{RESET}    Go Back to Step 1")
        print(f"   {GRAY}[ CTRL+C ]{RESET} Cancel")
        hr()

        try:
            choice = input(f"\n  {TEAL}▸{RESET} ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            raise KeyboardInterrupt
        if choice == "b":
            continue
        return cfg


# ══════════════════════════════════════════════════════════════════════
#  CRYPTO / PROTO HELPERS
# ══════════════════════════════════════════════════════════════════════

def write_varint(v: int) -> bytes:
    r = []
    while v > 127:
        r.append((v & 0x7F) | 0x80); v >>= 7
    r.append(v); return bytes(r)


def write_varint_field(fn, v): return write_varint((fn << 3) | 0) + write_varint(v)
def write_string_field(fn, v):
    b = v.encode("utf-8")
    return write_varint((fn << 3) | 2) + write_varint(len(b)) + b
def write_bytes_field(fn, v):
    return write_varint((fn << 3) | 2) + write_varint(len(v)) + v


def assemble_proto(fields) -> bytes:
    data = bytearray()
    for k, v in fields.items():
        if isinstance(v, int):
            data.extend(write_varint_field(k, v))
        elif isinstance(v, str):
            data.extend(write_string_field(k, v))
        elif isinstance(v, (bytes, bytearray)):
            data.extend(write_bytes_field(k, bytes(v)))
    return bytes(data)


def aes_encrypt(plain: bytes) -> bytes:
    return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(plain, AES.block_size))


def aes_decrypt(ct: bytes) -> bytes:
    return unpad(AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(ct), AES.block_size)


def read_varint(data, offset):
    r, s = 0, 0
    while True:
        if offset >= len(data): raise IndexError("eof")
        b = data[offset]; r |= (b & 0x7F) << s; offset += 1
        if not (b & 0x80): break
        s += 7
    return r, offset


def parse_proto(data) -> dict:
    result, offset = {}, 0
    while offset < len(data):
        try:
            tag, offset = read_varint(data, offset)
        except Exception:
            break
        fn, wt = tag >> 3, tag & 0x7
        try:
            if wt == 0:
                v, offset = read_varint(data, offset)
                result[fn] = v
            elif wt == 2:
                ln, offset = read_varint(data, offset)
                v = data[offset:offset + ln]; offset += ln
                try: result[fn] = v.decode("utf-8")
                except: result[fn] = v.hex()
            elif wt == 1:
                result[fn] = data[offset:offset + 8].hex(); offset += 8
            elif wt == 5:
                result[fn] = data[offset:offset + 4].hex(); offset += 4
            else:
                break
        except Exception:
            break
    return result


XOR_KEY = [0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
           0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30]


def xor_open_id(open_id: str) -> bytes:
    b = open_id.encode("utf-8")
    return bytes(x ^ XOR_KEY[i % len(XOR_KEY)] for i, x in enumerate(b))


FIELD_22_HEX = (
    "474752450101010062020000a78910bd098e3ff2e4345d59a31db114ea088f37e32e65"
    "212ff96621793d9eb78720d0bf2ac95176569765247ada5eb01376b3b9931794a4946"
    "d76ef8890779f3f2129317e6e1cb2fdcf7b06247cea343b8d4f167eff85a2e1dfe99"
    "b4583a7e1a155dbe7f7f85cff3b223eb77222ec1228f3ee1ef6ce7f8ca24b00a554"
    "e497328812f8df74c82d519ae3e3ceab436eb145e8a517089a7cef6a4efb22214b2"
    "a4b19989b74807584afe5e52825e7ac60e19a596a9bf02d961de6a0ed2515ec6023"
    "fdb7684d9464b97b21c527ce61b6bee4ef30d20a1fa33a996952d44d44e44f2f86c"
    "768aaf2a7808ad60f91048dca0207961ba7c2555c48341b30190debc775edb2cee24"
    "4cf51fca3760ce4388be2db45e80b813b5beb9c784007b7762d7a1e428affc8a3a4"
    "cd76cbaef648a274297fde33233dccd3f272cb77f39a1affe0365a24954111f768f72"
    "0e77535af024bea2b2726c3bac992374755c3deacf09235e6865d456e651680d115a"
    "751a797225eaacdf9a513cf104526e1a32e5296e111a33ae581a63850837921df848"
    "9adfd41ea895b7cf3f5b2e45d538a6e4f032f590ccbb7daf5fa9c50adadee0799661"
    "4c3f957bda349e6c484fdf55970d1943ad7955a76671298b6d98b636b69ebde6bc94"
    "dbd93ac3393a6ae230130445b2d744189167854a5617be2393e7d8fbb5719a1b4754"
    "1ba466167e3e05a6c244f1301ee2035acf94dffc8adbde747d5cd85e35ead3acc372"
    "a59c4220e54bf63f9d80485f3de2518495c1d0f78c911d2da595911fd2a1989cf17"
    "cf3ded5f6c92dea64d675c555c11df92d6c517ca5d0d61a8962f43f76ec7e87596c"
    "8325ebf9ab0f8e6d2eca33c511ceac6980906ebd68c478665591dcecf788ec6ef34c"
    "fbe3fcc279c6147c5bf91cd43cdc9704236"
)


# ══════════════════════════════════════════════════════════════════════
#  USER AGENTS
# ══════════════════════════════════════════════════════════════════════

MSDK_USER_AGENTS = [
    "GarenaMSDK/4.0.42(KB2003 ;Android 13;en;HK;app 2.130.1 2019118332;)",
    "GarenaMSDK/4.0.42(SM-G998B ;Android 14;en;IN;app 2.131.0 2019118527;)",
    "GarenaMSDK/4.0.42(CPH2095 ;Android 12;en;ID;app 2.129.1 2019118142;)",
    "GarenaMSDK/4.0.42(Redmi 2404ARN45A ;Android 13;en;IN;app 2.132.0 2019118721;)",
    "GarenaMSDK/4.0.42(Pixel 6 ;Android 14;en;US;app 2.131.1 2019118602;)",
    "GarenaMSDK/4.0.42(OnePlus 9 Pro ;Android 13;en;IN;app 2.132.2 2019118783;)",
    "GarenaMSDK/4.0.42(Xiaomi 13 Pro ;Android 14;en;ID;app 2.130.2 2019118441;)",
    "GarenaMSDK/4.0.42(realme RMX2189 ;Android 10;en;IN;app 2.130.0 2019118321;)",
]

UNITY_USER_AGENTS = [
    "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
    "UnityPlayer/2021.3.27f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
    "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
    "UnityPlayer/2020.3.45f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
]


def pick_msdk_ua():  return random.choice(MSDK_USER_AGENTS)
def pick_unity_ua(): return random.choice(UNITY_USER_AGENTS)


# ══════════════════════════════════════════════════════════════════════
#  DATADOME
# ══════════════════════════════════════════════════════════════════════

def generate_datadome_cookie(timeout: int = 15) -> str:
    data = {
        "cid": "",
        "ddv": "1.13.9",
        "ddvc": "4.0.42",
        "ddk": DDK,
        "request": OAUTH_REGISTER_URL,
        "os": "Android",
        "osr": "13",
        "osn": "TIRAMISU",
        "osv": "33",
        "ua": DATADOME_UA,
        "screen_x": 1280,
        "screen_y": 720,
        "screen_d": 320,
        "events": '[{"id":1, "message":"response validation", "source":"sdk", "date":1788491374294}]',
        "camera": '{"auth":"false", "info":"{}"}',
        "mdl": "CPH2577",
        "prd": "OP574FL1",
        "mnf": "OPPO",
        "dev": "OP574FL1",
        "hrd": "OP574FL1",
        "fgp": "OPPO/CPH2577/OP574FL1:13/AP3A.240617.008/T.R4T2.1d85dd9-1:user/release-keys",
        "tgs": "release-keys",
        "inte": "android-java-okhttp",
    }
    headers = {
        "Host": "api-sdk.datadome.co",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip",
        "User-Agent": DATADOME_UA,
    }
    r = requests.post(DATADOME_URL, data=data, headers=headers,
                      timeout=timeout, verify=False)
    if r.status_code != 200:
        raise Exception(f"Datadome HTTP {r.status_code}: {r.text[:200]}")
    j = r.json()
    if j.get("status") != 200:
        raise Exception(f"Datadome error: {j}")
    cookie_header = j.get("cookie", "")
    if not cookie_header:
        raise Exception("No cookie in datadome response")
    if cookie_header.startswith("datadome="):
        return cookie_header.split(";")[0].split("=", 1)[1]
    return cookie_header.split(";")[0]


def get_datadome_with_retry(retries: int = 3) -> str:
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            return generate_datadome_cookie()
        except Exception as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.2)
    raise Exception(f"datadome failed after {retries}: {last_err}")


# ══════════════════════════════════════════════════════════════════════
#  ACCOUNT FLOW FUNCTIONS
# ══════════════════════════════════════════════════════════════════════

def generate_signature(payload: dict) -> str:
    body = json.dumps(payload, separators=(",", ":"))
    return hmac.new(CLIENT_SECRET.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()


def register_guest(session, password, ua, cookie=None):
    ui_stage("Register Guest")
    payload = {"app_id": APP_ID, "client_type": 2, "password": password, "source": 2}
    signature = generate_signature(payload)
    body = json.dumps(payload, separators=(",", ":"))
    headers = {
        "User-Agent": ua,
        "Accept": "application/json",
        "Content-Type": "application/json; charset=utf-8",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip",
        "Authorization": f"Signature {signature}",
    }
    if cookie:
        headers["Cookie"] = f"datadome={cookie}"
    resp = session.post(OAUTH_REGISTER_URL, data=body, headers=headers, timeout=15)
    if resp.status_code != 200:
        raise Exception(f"Register HTTP {resp.status_code}: {resp.text[:200]}")
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"Register failed: {data}")
    uid = str(data["data"]["uid"])
    ui_ok(f"uid = {uid}")
    return uid


def get_token_legacy(session, uid, password, ua, cookie=None):
    ui_stage("Get Token")
    payload = {
        "uid": uid, "password": password,
        "response_type": "token", "client_type": "2",
        "client_secret": CLIENT_SECRET, "client_id": "100067",
    }
    headers = {
        "User-Agent": ua,
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "Connection": "Keep-Alive",
    }
    if cookie:
        headers["Cookie"] = f"datadome={cookie}"
    resp = session.post(OAUTH_TOKEN_URL, data=payload, headers=headers, timeout=30)
    if resp.status_code != 200:
        raise Exception(f"Token HTTP {resp.status_code}: {resp.text[:200]}")
    data = resp.json()
    at, oid = data.get("access_token"), data.get("open_id")
    if not at or not oid:
        raise Exception(f"Token grant failed: {data}")
    ui_ok(f"open_id = {oid[:30]}…")
    return at, oid


def generate_nickname(open_id, prefix=""):
    """Suffix removed — only prefix + random superscript core."""
    number = random.randint(10000, 99999)
    superscript = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    core = str(number).translate(superscript)
    return f"{prefix}{core}"


def send_major_register(session, name, access_token, open_id, ua, cookie=None):
    ui_stage("Major Register")
    field14_bytes = xor_open_id(open_id)
    fields = {
        1: name, 2: access_token, 3: open_id,
        5: 102000007, 6: 4, 7: 1, 13: 1,
        14: field14_bytes,
        15: "en", 16: 2, 20: "2.133.8", 21: 1,
        22: bytes.fromhex(FIELD_22_HEX),
    }
    plain = assemble_proto(fields)
    encrypted = aes_encrypt(plain)
    headers = {
        "Host": MAJOR_REGISTER_URL.split("/")[2],
        "User-Agent": ua,
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": X_GA_SV,
        "Authorization": "Bearer",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Content-Length": str(len(encrypted)),
    }
    if cookie:
        headers["Cookie"] = f"datadome={cookie}"
    resp = session.post(MAJOR_REGISTER_URL, data=encrypted, headers=headers,
                        timeout=30, verify=False)
    if resp.status_code != 200:
        raise Exception(f"MajorRegister HTTP {resp.status_code}: {resp.text[:200]}")
    return parse_proto(resp.content)


def send_newbie_choice(session, account_id, choice=3, ua=None, cookie=None):
    ui_stage("Newbie Choice")
    plain = assemble_proto({1: int(account_id), 2: 1, 3: int(choice)})
    encrypted = aes_encrypt(plain)
    headers = {
        "Host": "loginbp.ppmainecoonghj.com",
        "User-Agent": ua or "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": X_GA_SV,
        "Authorization": "Bearer",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Content-Length": str(len(encrypted)),
    }
    if cookie:
        headers["Cookie"] = f"datadome={cookie}"
    resp = session.post(NEWBIE_URL, headers=headers, data=encrypted,
                        timeout=30, verify=False)
    if resp.status_code != 200:
        raise Exception(f"ChooseNewbieChoice HTTP {resp.status_code}")
    return resp


def build_major_login_payload(access_token, open_id, platform_type=4):
    random_ip = ".".join(str(random.randint(1, 254)) for _ in range(4))
    return {
        3: time.strftime("%Y-%m-%d %H:%M:%S"),
        4: "free fire", 5: 1, 7: "2.133.9",
        8: "Android OS 10 / API-29 (QP1A.190711.020/1617006012)",
        9: "Handheld", 10: "Vi India", 11: "WIFI",
        12: 1600, 13: 720, 14: "320",
        15: "ARM64 FP ASIMD AES | 2301 | 8",
        16: 2799, 17: "PowerVR Rogue GE8320",
        18: "OpenGL ES 3.2 build 1.11@5425693",
        19: "Google|9f7d6b8b-b10c-454a-852d-06332cd498eb",
        20: random_ip, 21: "en",
        22: open_id, 23: str(platform_type),
        24: "Handheld", 25: "realme RMX2189", 26: "TW",
        29: access_token, 30: 1,
        41: "Vi India", 42: "WIFI",
        57: "1ac4b80ecf0478a44203bf8fac6120f5",
        60: 19799, 61: 2536, 62: 5056, 64: 2768,
        65: 19999, 66: 2536, 67: 19799,
        73: 1,
        74: "/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/lib/arm64",
        76: 2,
        77: "38f4751a330688ab124c2c804cec90a5|/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/base.apk",
        78: 2, 79: 2, 81: "64", 83: "2019118527",
        86: "OpenGLES3", 87: 3071, 88: 4,
        92: 67920, 93: "android_max",
        94: "KqsHT+UrR1HKqb6+1db+Ofei+NtZr2+hbiBo3yKDL8w+8E3S5qF2IgEEe1fFQFyHRzl4iyHjHp+QsfeLbjJ6+DidTiKxm0ak2uYYa6QR4nAUdlZR",
        95: 111107,
        96: '{"cur_rate":null,"support_etc2":true}',
        97: 1, 98: 1, 99: "4", 100: "4", 102: "",
        104: 83812, 105: 1,
        106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
        107: "1.9393e7b8e53e8aeb",
    }


def send_major_login(session, access_token, open_id, platform_type=4, ua=None, cookie=None):
    ui_stage("Major Login")
    body = build_major_login_payload(access_token, open_id, platform_type)
    plain = assemble_proto(body)
    encrypted = aes_encrypt(plain)
    headers = {
        "Host": "loginbp.ppmainecoonghj.com",
        "User-Agent": ua or "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": X_GA_SV,
        "Authorization": "Bearer",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Content-Length": str(len(encrypted)),
    }
    if cookie:
        headers["Cookie"] = f"datadome={cookie}"
    resp = session.post(MAJOR_LOGIN_URL, data=encrypted, headers=headers,
                        timeout=30, verify=False)
    if resp.status_code != 200:
        ui_err(f"body: {resp.text[:200]}")
        raise Exception(f"MajorLogin HTTP {resp.status_code}")
    PROTOBUF_OFFSET = 64
    if len(resp.content) <= PROTOBUF_OFFSET:
        raise Exception(f"MajorLogin response too short")
    parsed = parse_proto(resp.content[PROTOBUF_OFFSET:])
    return parsed


def build_getlogindata_payload(jwt, open_id, platform, region="IND"):
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    fields = {
        3: now, 4: "free fire", 5: 1, 7: "2.133.9",
        8: "Android OS 10 / API-29 (QP1A.190711.020/1617006012)",
        9: "Handheld", 10: "Vi India", 11: "WIFI",
        12: 1600, 13: 720, 14: "320",
        15: "ARM64 FP ASIMD AES | 2301 | 8",
        16: 2799, 17: "PowerVR Rogue GE8320",
        18: "OpenGL ES 3.2 build 1.11@5425693",
        19: "Google|9f7d6b8b-b10c-454a-852d-06332cd498eb",
        20: "151.158.158.220", 21: "en",
        22: open_id, 23: str(platform),
        24: "Handheld", 25: "realme RMX2189", 26: str(region).upper(),
        29: jwt, 30: 1,
        41: "Vi India", 42: "WIFI",
        57: "1ac4b80ecf0478a44203bf8fac6120f5",
        60: 19799, 61: 2536, 62: 5056, 64: 2768,
        65: 19999, 66: 2536, 67: 19799,
        73: 1,
        74: "/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/lib/arm64",
        76: 2,
        77: "38f4751a330688ab124c2c804cec90a5|/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/base.apk",
        78: 2, 79: 2, 81: "64", 83: "2019118527",
        86: "OpenGLES3", 87: 3071, 88: 4,
        92: 67920, 93: "android_max",
        94: "KqsHT+UrR1HKqb6+1db+Ofei+NtZr2+hbiBo3yKDL8w+8E3S5qF2IgEEe1fFQFyHRzl4iyHjHp+QsfeLbjJ6+DidTiKxm0ak2uYYa6QR4nAUdlZR",
        95: 111107,
        96: '{"cur_rate":null,"support_etc2":true}',
        97: 1, 98: 1, 99: "4", 100: "4", 102: "",
        104: 83812, 105: 1,
        106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
        107: "1.9393e7b8e53e8aeb",
    }
    return assemble_proto(fields)


def send_getlogindata(session, jwt, open_id, platform_type="4", region="IND", ua=None, cookie=None):
    ui_stage("Get Login Data")
    host = GETLOGIN_HOST_IND if region.upper() == "IND" else GETLOGIN_HOST_OTHER
    url = f"https://{host}/GetLoginData"
    plain = build_getlogindata_payload(jwt, open_id, platform_type, region)
    encrypted = aes_encrypt(plain)
    headers = {
        "Host": host,
        "User-Agent": ua or "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "Authorization": f"Bearer {jwt}",
        "X-GA": "v1 1",
        "ReleaseVersion": "OB55",
        "Content-Type": "application/octet-stream",
        "X-Unity-Version": "2022.3.47f1",
    }
    if cookie:
        headers["Cookie"] = f"datadome={cookie}"
    resp = session.post(url, headers=headers, data=encrypted,
                        verify=False, timeout=30)
    return resp.status_code, resp.content


def parse_getlogindata_response(data):
    p = parse_proto(data)
    return {
        "account_uid":     p.get(1, 0),
        "region":          p.get(3, ""),
        "account_name":    p.get(4, ""),
        "online_ip_port":  p.get(14, ""),
        "clan_id":         p.get(20, 0),
        "account_ip_port": p.get(32, ""),
    }


def build_social_basic_info(bio: str) -> bytes:
    spec = [
        (2,  "varint", 1), (5,  "string", ""), (6,  "string", ""),
        (8,  "string", bio), (9,  "varint", 1),
        (11, "string", ""), (12, "string", ""), (16, "string", ""),
    ]
    buf = b""
    for f, t, v in spec:
        if t == "varint":
            buf += write_varint((f << 3) | 0) + write_varint(v)
        else:
            b = v.encode("utf-8")
            buf += write_varint((f << 3) | 2) + write_varint(len(b)) + b
    return buf


def _post_action_bodies(bio: str):
    return [
        ("GiveNewbieRoles",  "/GiveAccountNewbieRoles",
            bytes.fromhex("ec91183def30aa26faef2bbbeb313789")),
        ("ClaimProficiency", "/ClaimAvatarProficiencyAward",
            bytes.fromhex("27d278c557914a29991290fc2dc8f6d2")),
        ("ChooseHeadPic",    "/ChooseHeadPic",
            bytes.fromhex("9bb7a317cd235254fed71ec2eba1e718")),
        ("SelectLoadout",    "/SelectPresetLoadout",
            bytes.fromhex(
                "d940f16bec52a77f3f627b4acb238f4e"
                "5583120a2c85fc3c3b680c7553dea56a"
                "4905de64a727f555b0ae891df34bd15e"
                "59c89a35073ea79dd877cca5e904ecf6"
                "4734384fd051101a651f0fcca1a308a7"
                "fd2a09e907e271fe7dd610faba81f6fb"
            )),
        ("ChooseEmote",      "/ChooseEmote",
            bytes.fromhex("caf683222a25c7befeb51f59544db313")),
        ("UpdateSocialBio",  "/UpdateSocialBasicInfo",
            aes_encrypt(build_social_basic_info(bio))),
    ]


def do_post_login_actions(session, jwt, bio, unity_ua, cookie=None):
    ui_stage("Post-Login Actions")
    base_headers = {
        "User-Agent": unity_ua or "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "Accept": "*/*",
        "Accept-Encoding": "deflate, gzip",
        "X-GA-SV": X_GA_SV_POST,
        "X-GA": "v1 1",
        "ReleaseVersion": "OB55",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.12f1",
        "Authorization": f"Bearer {jwt}",
    }
    if cookie:
        base_headers["Cookie"] = f"datadome={cookie}"
    results = {}
    all_ok = True
    for name, path, body in _post_action_bodies(bio):
        url = f"https://{POST_ACTION_HOST}{path}"
        headers = dict(base_headers)
        headers["Host"] = POST_ACTION_HOST
        headers["Content-Length"] = str(len(body))
        try:
            r = session.post(url, data=body, headers=headers, timeout=30, verify=False)
            ok = (r.status_code == 200)
            results[name] = ok
            if not ok:
                all_ok = False
                ui_warn(f"{name} → HTTP {r.status_code}")
            else:
                ui_ok(name)
        except Exception as e:
            results[name] = False
            all_ok = False
            ui_warn(f"{name} → {e}")
    return results, all_ok


# ══════════════════════════════════════════════════════════════════════
#  STORAGE
# ══════════════════════════════════════════════════════════════════════

def load_json(path, default=None):
    if default is None: default = []
    if not os.path.exists(path): return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, list) else default
    except Exception:
        return default


def save_account(account: dict, filename: str) -> bool:
    if not isinstance(account, dict): return False
    if not account.get("uid") or not account.get("password"): return False
    with file_lock:
        data = load_json(filename)
        data.append(account)
        tmp = filename + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, filename)
    return True


# ══════════════════════════════════════════════════════════════════════
#  STATUS BOARD (live)
# ══════════════════════════════════════════════════════════════════════

status_board = {}
board_lock   = threading.Lock()


def board_set(wid, **kw):
    with board_lock:
        entry = status_board.setdefault(wid, {
            "nickname": "—", "stage": "starting", "status": "running"
        })
        entry.update(kw)


def board_render():
    with board_lock:
        lines = []
        lines.append(f"  {GRAY}THREAD   NICKNAME        STAGE                 STATUS{RESET}")
        lines.append(f"  {DIM}{'─'*64}{RESET}")
        for wid in sorted(status_board):
            e = status_board[wid]
            status = e.get("status", "running")
            if status == "done":
                icon, col = "✓", GOLD
            elif status == "failed":
                icon, col = "✗", CORAL
            else:
                icon, col = "▸", TEAL
            nick = e.get("nickname", "—")[:15]
            stage = e.get("stage", "—")[:21]
            lines.append(
                f"  {WHITE}W-{wid:02d}{RESET}     "
                f"{GOLD}{nick:<15}{RESET} "
                f"{WHITE}{stage:<21}{RESET} "
                f"{col}{icon} {status}{RESET}"
            )
        return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════
#  WORKER
# ══════════════════════════════════════════════════════════════════════

def create_one_account(worker_id, total, counters, cfg, results_list):
    while not stop_flag.is_set():
        session = None
        nickname = "—"
        try:
            session = requests.Session()
            session.verify = False
            msdk_ua  = pick_msdk_ua()
            unity_ua = pick_unity_ua()

            board_set(worker_id, nickname="—", stage="datadome cookie", status="running")

            # STEP 0 — datadome
            cookie = None
            try:
                cookie = get_datadome_with_retry(retries=3)
                ui_ok(f"[W{worker_id}] datadome cookie ok")
            except Exception as e:
                ui_warn(f"[W{worker_id}] datadome failed, continuing: {e}")

            # STEP 1 — register_guest
            board_set(worker_id, stage="register guest")
            random_suffix = hashlib.sha256(os.urandom(16)).hexdigest()[:12].upper()
            password = f"MasteR_{random_suffix}"
            uid = register_guest(session, password, msdk_ua, cookie=cookie)

            # STEP 2 — token
            board_set(worker_id, stage="oauth token")
            access_token, open_id = get_token_legacy(
                session, uid, password, msdk_ua, cookie=cookie
            )

            # STEP 3 — major register
            board_set(worker_id, stage="major register")
            account_id = None
            for reg_attempt in range(1, 11):
                nickname = generate_nickname(open_id, cfg["prefix"])
                board_set(worker_id, nickname=nickname)
                try:
                    reg_resp = send_major_register(
                        session, nickname, access_token, open_id,
                        unity_ua, cookie=cookie
                    )
                    account_id = reg_resp.get(3)
                    if account_id:
                        ui_ok(f"[W{worker_id}] account_id = {account_id}")
                        break
                except Exception as e:
                    ui_warn(f"[W{worker_id}] reg attempt {reg_attempt} failed: {e}")
                    if reg_attempt < 10: time.sleep(0.5)

            if not account_id:
                raise RuntimeError("MajorRegister failed after retries")

            # STEP 4 — newbie
            board_set(worker_id, stage="newbie choice")
            send_newbie_choice(session, account_id, choice=3,
                               ua=unity_ua, cookie=cookie)

            # STEP 5 — major login
            board_set(worker_id, stage="major login")
            login_resp = send_major_login(session, access_token, open_id,
                                          platform_type=4, ua=unity_ua,
                                          cookie=cookie)
            jwt = login_resp.get(8)
            if isinstance(jwt, bytes):
                jwt = jwt.decode("utf-8", errors="ignore")
            if not jwt:
                raise RuntimeError("MajorLogin: JWT missing")
            ui_ok(f"[W{worker_id}] jwt acquired")

            # STEP 6 — get logindata
            board_set(worker_id, stage="get logindata")
            status, content = send_getlogindata(session, jwt, open_id,
                                                platform_type="4",
                                                region="IND",
                                                ua=unity_ua,
                                                cookie=cookie)
            online_ip, chat_ip = None, None
            if status == 200:
                info = parse_getlogindata_response(content)
                online_ip = info.get("online_ip_port")
                chat_ip   = info.get("account_ip_port")

            # STEP 7 — post login
            board_set(worker_id, stage="post-login actions")
            post_results, post_ok = do_post_login_actions(
                session, jwt, cfg["bio"], unity_ua, cookie=cookie
            )

            # STEP 8 — save
            board_set(worker_id, stage="saving account")
            account = {
                "uid": uid, "password": password, "nickname": nickname,
                "open_id": open_id, "access_token": access_token,
                "account_id": account_id, "jwt": jwt,
                "online_ip_port": online_ip, "chat_ip_port": chat_ip,
                "msdk_ua": msdk_ua, "unity_ua": unity_ua,
                "datadome": cookie,
                "bio": cfg["bio"],
                "post_actions": post_results,
                "post_actions_ok": post_ok,
                "created_at": datetime.now().isoformat(),
            }
            if not save_account(account, cfg["save_file"]):
                raise RuntimeError("Account could not be saved")

            with file_lock:
                counters["success"] += 1
                done = counters["success"]
                results_list.append({
                    "index": done,
                    "nickname": nickname,
                    "uid": uid,
                    "status": "✓",
                })

            board_set(worker_id, stage="done", status="done")
            ui_ok(f"[W{worker_id}] ACCOUNT #{done}/{total} CREATED ✓ {nickname}")

            if done >= total:
                stop_flag.set()
                break

        except Exception as e:
            board_set(worker_id, stage="error", status="failed")
            ui_err(f"[W{worker_id}] failed: {e}")
            with file_lock:
                counters["failed"] += 1
            if stop_flag.is_set(): break
            time.sleep(1.5)
        finally:
            if session is not None:
                try: session.close()
                except Exception: pass


# ══════════════════════════════════════════════════════════════════════
#  LIVE PROGRESS RENDERER
# ══════════════════════════════════════════════════════════════════════

def live_progress(total, threads, start_time):
    while not stop_flag.is_set():
        with file_lock:
            done = counters_ref["success"]
            failed = counters_ref["failed"]
        elapsed = time.time() - start_time
        pct = min(100, int(done * 100 / max(1, total)))
        filled = pct // 4
        bar = "▓" * filled + "░" * (25 - filled)

        if done > 0:
            avg = elapsed / done
            eta = max(0, avg * (total - done))
            eta_str = f"~{int(eta//60):02d}:{int(eta%60):02d}"
        else:
            eta_str = "--:--"

        sys.stdout.write("\033[2J\033[H")
        print(f"{TEAL}{'═'*W}═{RESET}")
        print(f"  {BOLD}{GOLD}GENERATING ACCOUNTS{RESET}")
        print(f"{TEAL}{'═'*W}═{RESET}\n")
        print(f"   {GRAY}Progress  {RESET} {TEAL}{bar}{RESET}  "
              f"{GOLD}{done:>3}/{total:<3}{RESET}  ({pct}%)")
        print(f"   {GRAY}Elapsed   {RESET} {WHITE}{int(elapsed//60):02d}:{int(elapsed%60):02d}{RESET}      "
              f"{GRAY}ETA{RESET}  {WHITE}{eta_str}{RESET}")
        print(f"   {GRAY}Success   {RESET} {GOLD}{done}{RESET}          "
              f"{GRAY}Failed{RESET}  {CORAL}{failed}{RESET}\n")
        print(f"{TEAL}{'─'*W}{RESET}")
        print(board_render())
        print(f"{TEAL}{'─'*W}{RESET}")
        sys.stdout.flush()
        time.sleep(0.8)


counters_ref = {"success": 0, "failed": 0}


# ══════════════════════════════════════════════════════════════════════
#  FINAL REPORT
# ══════════════════════════════════════════════════════════════════════

def final_report(cfg, counters, results_list, elapsed):
    sys.stdout.write("\033[2J\033[H")
    eq()
    print(f"  {BOLD}{GOLD}GENERATION COMPLETE{RESET}")
    eq()
    print()
    print(f"   {GRAY}Requested      {RESET} {WHITE}{cfg['qty']}{RESET}")
    print(f"   {GRAY}Success        {RESET} {GOLD}{counters['success']}{RESET}")
    print(f"   {GRAY}Failed         {RESET} {CORAL}{counters['failed']}{RESET}")
    print(f"   {GRAY}Total Time     {RESET} {WHITE}{int(elapsed//60):02d}:{int(elapsed%60):02d}{RESET}")
    if counters["success"] > 0:
        avg = elapsed / counters["success"]
        print(f"   {GRAY}Avg / Account  {RESET} {WHITE}{avg:.1f}s{RESET}")
    print()
    hr()
    print(f"   {GRAY}#    NICKNAME        UID              STATUS{RESET}")
    print(f"   {DIM}──   ─────────────   ──────────────   ──────{RESET}")
    for r in results_list:
        print(f"   {WHITE}{r['index']:<4}{RESET} "
              f"{GOLD}{r['nickname']:<15}{RESET} "
              f"{WHITE}{r['uid']:<16}{RESET} "
              f"{GOLD}{r['status']}{RESET}")
    hr()
    print()
    print(f"   {GRAY}Saved to       {RESET} {GOLD}{cfg['save_file']}{RESET}")
    print(f"   {GRAY}Log File       {RESET} {WHITE}{LOG_FILE_DEFAULT}{RESET}")
    print()
    eq()
    print(f"  {GRAY}Modified by  {RESET}{WHITE}@mas1er_official{RESET}   "
          f"{GRAY}·   Created by  {RESET}{WHITE}@rishu7068{RESET}")
    eq()
    print()


# ══════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════

def main():
    global counters_ref, status_board
    try:
        intro_animation()

        while True:
            cfg = run_wizard()

            stop_flag.clear()
            status_board.clear()
            counters = {"success": 0, "failed": 0}
            counters_ref = counters
            results_list = []

            total   = cfg["qty"]
            threads = cfg["threads"]

            sys.stdout.write("\033[2J\033[H")
            eq()
            print(f"  {BOLD}{GOLD}GENERATING ACCOUNTS{RESET}")
            eq()
            print(f"\n   {GRAY}Starting {threads} worker(s) for {total} account(s)…{RESET}\n")
            time.sleep(0.6)

            start_time = time.time()
            progress_th = threading.Thread(
                target=live_progress,
                args=(total, threads, start_time),
                daemon=True,
            )
            progress_th.start()

            try:
                with ThreadPoolExecutor(max_workers=threads) as executor:
                    for i in range(1, threads + 1):
                        executor.submit(
                            create_one_account, i, total, counters, cfg, results_list
                        )
                    while counters["success"] < total and not stop_flag.is_set():
                        time.sleep(0.5)
                    stop_flag.set()
            except KeyboardInterrupt:
                stop_flag.set()
            time.sleep(1.0)

            elapsed = time.time() - start_time
            final_report(cfg, counters, results_list, elapsed)

            try:
                again = input(f"  {GRAY}Generate again? (y/n){RESET} {TEAL}›{RESET} ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if again != "y":
                break

        print(f"\n  {GOLD} Thnx Yrr ✨ @Masterofficialchannel.{RESET}\n")

    except KeyboardInterrupt:
        print(f"\n\n  {CORAL} GUEST GENERATOR STOPPED 🚧{RESET}\n")
        sys.exit(0)
    except Exception as e:
        logger.exception("FATAL: %s", e)
        print(f"\n  {CORAL}✗ Fatal: {e}{RESET}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
