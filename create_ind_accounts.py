#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
create_ind_accounts.py

Registers Free Fire guest accounts, validates their region via MajorLogin,
and appends ONLY IND-region accounts to account_ind.txt in the exact
`uid:password` format app.py's load_accounts() expects.

Usage:
    python create_ind_accounts.py --count 50
    python create_ind_accounts.py --count 200 --concurrency 4
    python create_ind_accounts.py --count 100 --proxy-file proxies.txt
    python create_ind_accounts.py --count 20 --dry-run

Notes:
    - Region lock comes from the IP the account is CREATED from.
      No proxy = your own IP's region. Use Indian proxies for IND.
    - Non-matching regions go to account_rejected.txt (uid:password:region),
      never into account_ind.txt.
"""

import argparse
import asyncio
import base64
import gzip
import json
import random
import string
import sys
import time
from io import BytesIO

import aiohttp
import requests
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder

import MajoRLoGinrEs_pb2

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ============================================================
# CONFIG
# ============================================================
CLIENT_ID = 100067
CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

REGISTER_HOSTS = [
    "https://100067.connect.garena.com/oauth/guest/register",
    "https://ffmconnect.live.gop.garenanow.com/oauth/guest/register",
]

MAJOR_HOST = "loginbp.ppmainecoonghj.com"
MAJOR_PATH = "/MajorLogin"
VERSIONS = [("OB56", "1.132.4"), ("OB55", "1.132.1")]

AES_KEY = base64.b64decode("WWcmdGMlREV1aDYlWmNeOA==")
AES_IV = base64.b64decode("Nm95WkRyMjJFM3ljaGpNJQ==")

UA_UNITY = "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
UA_DEVICE = "Dalvik/2.1.0 (Linux; U; Android 14; CPH2095 Build/RKQ1.211119.001)"

# ============================================================
# INLINE FreeFire.proto DESCRIPTOR (same as app.py)
# ============================================================
_FF_DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(
    base64.b64decode(
        "Cg5GcmVlRmlyZS5wcm90byJjCghMb2dpblJlcRIPCgdvcGVuX2lkGBYgASgJEhQKDG9wZW5faWRfdHlwZRgXIAEoCRITCgtsb2dpbl90b2tlbhgdIAEoCRIbChNvcmlnbl9wbGF0Zm9ybV90eXBlGGMgASgJIl0KEEJsYWNrbGlzdEluZm9SZXMSHgoKYmFuX3JlYXNvbhgBIAEoDjIKLkJhblJlYXNvbhIXCg9leHBpcmVfZHVyYXRpb24YAiABKA0SEAoIYmFuX3RpbWUYAyABKA0iZgoOTG9naW5RdWV1ZUluZm8SDQoFYWxsb3cYASABKAgSFgoOcXVldWVfcG9zaXRpb24YAiABKA0SFgoObmVlZF93YWl0X3NlY3MYAyABKA0SFQoNcXVldWVfaXNfZnVsbBgEIAEoCCKgAwoITG9naW5SZXMSEgoKYWNjb3VudF9pZBgBIAEoBBITCgtsb2NrX3JlZ2lvbhgCIAEoCRITCgtub3RpX3JlZ2lvbhgDIAEoCRIRCglpcF9yZWdpb24YBCABKAkSGQoRYWdvcmFfZW52aXJvbm1lbnQYBSABKAkSGQoRbmV3X2FjdGl2ZV9yZWdpb24YBiABKAkSGQoRcmVjb21tZW5kX3JlZ2lvbnMYByADKAkSDQoFdG9rZW4YCCABKAkSCwoDdHRsGAkgASgNEhIKCnNlcnZlcl91cmwYCiABKAkSFgoOZW11bGF0b3Jfc2NvcmUYCyABKA0SJAoJYmxhY2tsaXN0GAwgASgLMhEuQmxhY2tsaXN0SW5mb1JlcxIjCgpxdWV1ZV9pbmZvGA0gASgLMg8uTG9naW5RdWV1ZUluZm8SDgoGdHBfdXJsGA4gASgJEhUKDWFwcF9zZXJ2ZXJfaWQYDyABKA0SDwoHYW5vX3VybBgQIAEoCRIPCgdpcF9jaXR5GBEgASgJEhYKDmlwX3N1YmRpdmlzaW9uGBIgASgJKqgBCglCYW5SZWFzb24SFgoSQkFOX1JFQVNPTl9VTktOT1dOEAASGwoXQkFOX1JFQVNPTl9JTl9HQU1FX0FVVE8QARIVChFCQU5fUkVBU09OX1JFRlVORBACEhUKEUJBTl9SRUFTT05fT1RIRVJTEAMSFgoSQkFOX1JFQVNPTl9TS0lOTU9EEAQSIAobQkFOX1JFQVNPTl9JTl9HQU1FX0FVVE9fTkVXEPYHYgZwcm90bzM="
    )
)
_ff_globals = {}
_builder.BuildMessageAndEnumDescriptors(_FF_DESCRIPTOR, _ff_globals)
_builder.BuildTopDescriptorsAndMessages(_FF_DESCRIPTOR, "FreeFire_pb2", _ff_globals)
FFLoginReq = _ff_globals["LoginReq"]

_session = requests.Session()
_session.verify = False


# ============================================================
# HELPERS
# ============================================================
def gen_uid() -> str:
    return str(random.randint(1000000000, 9999999999))


def gen_password() -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choices(alphabet, k=10))


def aes_encrypt(plaintext: bytes) -> bytes:
    cipher = AES.new(AES_KEY, AES.MODE_CBC, AES_IV)
    return cipher.encrypt(pad(plaintext, AES.block_size))


def build_login_payload(access_token: str, open_id: str) -> bytes:
    req = FFLoginReq()
    req.open_id = str(open_id)
    req.open_id_type = "4"
    req.login_token = str(access_token)
    req.orign_platform_type = "4"
    return aes_encrypt(req.SerializeToString())


def load_existing(path: str) -> set:
    seen = set()
    if not path or not __import__("os").path.exists(path):
        return seen
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and ":" in line:
                seen.add(line.split(":", 1)[0].strip())
    return seen


def append_line(path: str, line: str):
    new_file = not __import__("os").path.exists(path)
    with open(path, "a", encoding="utf-8") as f:
        if new_file:
            f.write("# Free Fire IND guest accounts (uid:password)\n")
        f.write(line + "\n")
        f.flush()


# ============================================================
# STEP 1: REGISTER
# ============================================================
async def register_guest(session: aiohttp.ClientSession, proxy=None):
    """Create one guest account. Returns (uid, password, access_token, open_id) or raises."""
    uid = gen_uid()
    password = gen_password()

    payload = {
        "uid": uid,
        "password": password,
        "client_id": str(CLIENT_ID),
        "client_secret": CLIENT_SECRET,
        "client_type": "2",
        "response_type": "token",
    }
    headers = {
        "User-Agent": UA_UNITY,
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip",
        "Connection": "Keep-Alive",
    }

    last_err = "no_host_tried"
    for host in REGISTER_HOSTS:
        try:
            async with session.post(
                host, data=payload, headers=headers, proxy=proxy,
                timeout=aiohttp.ClientTimeout(total=15, connect=5)
            ) as r:
                text = await r.text()
                if r.status not in (200, 201):
                    last_err = f"http_{r.status}:{text[:120]}"
                    continue
                try:
                    j = json.loads(text)
                except json.JSONDecodeError:
                    last_err = f"non_json:{text[:120]}"
                    continue

                body = j.get("data") if isinstance(j.get("data"), dict) else j
                at = body.get("access_token")
                oid = body.get("open_id")
                real_uid = str(body.get("uid") or uid)
                real_pw = str(body.get("password") or password)
                if at and oid:
                    return real_uid, real_pw, at, oid
                last_err = f"code_{j.get('code')}:{j.get('msg') or j.get('error')}"
        except Exception as e:
            last_err = f"exc:{type(e).__name__}"

    raise RuntimeError(last_err)


# ============================================================
# STEP 2: VALIDATE REGION VIA MAJOR LOGIN
# ============================================================
def major_login(access_token: str, open_id: str):
    """Returns parsed dict with region info, or None."""
    body = build_login_payload(access_token, open_id)

    for rel_ver, play_ver in VERSIONS:
        headers = {
            "User-Agent": UA_UNITY,
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "X-Ga-Sv": "1789534056",
            "Authorization": "Bearer",
            "X-Ga": "v1 1",
            "Releaseversion": rel_ver,
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1",
            "PlAy_VeR": play_ver,
            "Ob_VeR": rel_ver,
        }
        try:
            r = _session.post(
                f"https://{MAJOR_HOST}{MAJOR_PATH}",
                data=body, headers=headers, timeout=12
            )
            raw = r.content
            if r.headers.get("Content-Encoding") == "gzip" and raw[:2] == b"\x1f\x8b":
                with gzip.GzipFile(fileobj=BytesIO(raw)) as f:
                    raw = f.read()
            if r.status_code not in (200, 201) or not raw:
                continue

            m = MajoRLoGinrEs_pb2.MajorLoginRes()
            m.ParseFromString(raw)
            if not (m.account_id or m.token):
                continue

            return {
                "account_id": m.account_id,
                "lock_region": (m.lock_region or "").upper(),
                "noti_region": (m.noti_region or "").upper(),
                "ip_region": (m.ip_region or "").upper(),
                "token": m.token,
                "banned": m.blacklist.ban_reason > 0,
            }
        except Exception:
            continue
    return None


def warmup(uid: str, token: str, rel_ver: str = "OB56"):
    """Hit GetPlayerPersonalShow so the profile exists before it's used to like."""
    import binascii
    import uid_generator_pb2

    msg = uid_generator_pb2.uid_generator()
    msg.krishna_ = int(uid)
    msg.teamXdarks = 1
    enc = binascii.hexlify(aes_encrypt(msg.SerializeToString())).decode()

    headers = {
        "User-Agent": UA_DEVICE,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/x-www-form-urlencoded",
        "X-Unity-Version": "2018.4.11f1",
        "X-GA": "v1 1",
        "ReleaseVersion": rel_ver,
    }
    try:
        _session.post(
            "https://client.ind.freefiremobile.com/GetPlayerPersonalShow",
            data=bytes.fromhex(enc), headers=headers, timeout=8
        )
        return True
    except Exception:
        return False


# ============================================================
# WORKER
# ============================================================
async def worker(idx, args, targets, proxies, stats, lock):
    proxy = None
    if proxies:
        proxy = random.choice(proxies)

    for attempt in range(args.retries):
        try:
            uid, pw, at, oid = await register_guest(_CTX["session"], proxy=proxy)
        except Exception as e:
            stats["register_fail"] += 1
            print(f"[{idx}] register fail ({attempt+1}/{args.retries}): {e}")
            await asyncio.sleep(1.5 * (attempt + 1))
            continue

        info = await asyncio.get_running_loop().run_in_executor(
            None, major_login, at, oid
        )
        if not info:
            stats["validate_fail"] += 1
            print(f"[{idx}] {uid}: MajorLogin failed, dropped")
            await asyncio.sleep(0.6)
            continue

        if info.get("banned"):
            stats["banned"] += 1
            print(f"[{idx}] {uid}: banned on arrival, dropped")
            continue

        region = info.get("lock_region") or info.get("noti_region") or "?"

        if region not in targets:
            stats["wrong_region"] += 1
            print(f"[{idx}] {uid}: region {region} (wanted {targets}), -> rejected")
            if not args.dry_run:
                append_line(args.reject_out, f"{uid}:{pw}:{region}")
            return

        if args.warmup and not args.dry_run:
            warmup(uid, info.get("token", ""))

        if not args.dry_run:
            append_line(args.out, f"{uid}:{pw}")

        async with lock:
            stats["ok"] += 1
            done = stats["ok"]
        print(f"[{idx}] {uid}: IND OK ({done}/{args.count}) region={region}")
        return

    stats["gave_up"] += 1


async def main_async(args):
    targets = {r.strip().upper() for r in args.target_region.split(",") if r.strip()}
    proxies = []
    if args.proxy_file:
        with open(args.proxy_file) as f:
            proxies = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        if not proxies:
            print("Proxy file empty, falling back to direct connection.")

    existing = load_existing(args.out)
    print(f"Targets: {targets} | want {args.count} | already have {len(existing)} in {args.out}")
    if proxies:
        print(f"Proxies: {len(proxies)}")

    stats = {"ok": 0, "wrong_region": 0, "validate_fail": 0,
             "register_fail": 0, "banned": 0, "gave_up": 0}
    lock = asyncio.Lock()
    started = time.time()

    connector = aiohttp.TCPConnector(limit=args.concurrency * 2, ttl_dns_cache=1800)
    async with aiohttp.ClientSession(connector=connector) as session:
        _CTX["session"] = session
        pending = set()
        idx = 0
        while stats["ok"] < args.count:
            while len(pending) < args.concurrency and stats["ok"] + len(pending) <= args.count:
                idx += 1
                pending.add(asyncio.create_task(
                    worker(idx, args, targets, proxies, stats, lock)
                ))
            if not pending:
                break
            done, pending = await asyncio.wait(
                pending, return_when=asyncio.FIRST_COMPLETED
            )
            for t in done:
                if t.exception():
                    print(f"worker error: {t.exception()}")

    elapsed = round(time.time() - started, 1)
    print("\n" + "=" * 50)
    print(f"Collected : {stats['ok']}")
    print(f"Wrong region: {stats['wrong_region']}")
    print(f"Login failed: {stats['validate_fail']}")
    print(f"Register fail: {stats['register_fail']}")
    print(f"Banned     : {stats['banned']}")
    print(f"Elapsed    : {elapsed}s")
    if stats["ok"]:
        rate = round(elapsed / stats["ok"], 2)
        print(f"~{rate}s per valid IND account")
    print("=" * 50)


_CTX = {}


def main():
    p = argparse.ArgumentParser(description="Auto-create Free Fire IND guest accounts")
    p.add_argument("--count", type=int, default=50)
    p.add_argument("--concurrency", type=int, default=3)
    p.add_argument("--retries", type=int, default=3)
    p.add_argument("--out", default="account_ind.txt")
    p.add_argument("--reject-out", default="account_rejected.txt")
    p.add_argument("--target-region", default="IND,IN")
    p.add_argument("--proxy-file", default=None)
    p.add_argument("--warmup", action="store_true",
                   help="Initialize each profile with GetPlayerPersonalShow")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    try:
        asyncio.run(main_async(args))
    except KeyboardInterrupt:
        print("\nInterrupted. Accounts collected so far are already saved.")


if __name__ == "__main__":
    main()
