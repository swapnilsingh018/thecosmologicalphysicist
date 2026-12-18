#!/usr/bin/env python3
"""Zero-dependency AES-256-GCM + PBKDF2-HMAC-SHA256 encryptor for os.html.

Matches the exact binary format decrypted by WebCrypto in assets/v3/private.js
and assets/v3/skilltree-os.js:
  skilltree_os.bin = salt(16) | iv(12) | AES-256-GCM(UTF-8 JSON) | tag(16)
  key              = PBKDF2-HMAC-SHA256(password, salt, 310000, 32 bytes)

Pure Python 3.10+ stdlib implementation of FIPS-197 AES-256 and NIST SP 800-38D
GCM mode (verified against official NIST test vectors in tests/test_periastra_os.py).
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

DEFAULT_OUT = ROOT / "assets" / "private" / "skilltree_os.bin"
PBKDF2_ITERS = 310_000

# --- FIPS-197 AES-256 ---
_SBOX = (
    0x63,0x7C,0x77,0x7B,0xF2,0x6B,0x6F,0xC5,0x30,0x01,0x67,0x2B,0xFE,0xD7,0xAB,0x76,
    0xCA,0x82,0xC9,0x7D,0xFA,0x59,0x47,0xF0,0xAD,0xD4,0xA2,0xAF,0x9C,0xA4,0x72,0xC0,
    0xB7,0xFD,0x93,0x26,0x36,0x3F,0xF7,0xCC,0x34,0xA5,0xE5,0xF1,0x71,0xD8,0x31,0x15,
    0x04,0xC7,0x23,0xC3,0x18,0x96,0x05,0x9A,0x07,0x12,0x80,0xE2,0xEB,0x27,0xB2,0x75,
    0x09,0x83,0x2C,0x1A,0x1B,0x6E,0x5A,0xA0,0x52,0x3B,0xD6,0xB3,0x29,0xE3,0x2F,0x84,
    0x53,0xD1,0x00,0xED,0x20,0xFC,0xB1,0x5B,0x6A,0xCB,0xBE,0x39,0x4A,0x4C,0x58,0xCF,
    0xD0,0xEF,0xAA,0xFB,0x43,0x4D,0x33,0x85,0x45,0xF9,0x02,0x7F,0x50,0x3C,0x9F,0xA8,
    0x51,0xA3,0x40,0x8F,0x92,0x9D,0x38,0xF5,0xBC,0xB6,0xDA,0x21,0x10,0xFF,0xF3,0xD2,
    0xCD,0x0C,0x13,0xEC,0x5F,0x97,0x44,0x17,0xC4,0xA7,0x7E,0x3D,0x64,0x5D,0x19,0x73,
    0x60,0x81,0x4F,0xDC,0x22,0x2A,0x90,0x88,0x46,0xEE,0xB8,0x14,0xDE,0x5E,0x0B,0xDB,
    0xE0,0x32,0x3A,0x0A,0x49,0x06,0x24,0x5C,0xC2,0xD3,0xAC,0x62,0x91,0x95,0xE4,0x79,
    0xE7,0xC8,0x37,0x6D,0x8D,0xD5,0x4E,0xA9,0x6C,0x56,0xF4,0xEA,0x65,0x7A,0xAE,0x08,
    0xBA,0x78,0x25,0x2E,0x1C,0xA6,0xB4,0xC6,0xE8,0xDD,0x74,0x1F,0x4B,0xBD,0x8B,0x8A,
    0x70,0x3E,0xB5,0x66,0x48,0x03,0xF6,0x0E,0x61,0x35,0x57,0xB9,0x86,0xC1,0x1D,0x9E,
    0xE1,0xF8,0x98,0x11,0x69,0xD9,0x8E,0x94,0x9B,0x1E,0x87,0xE9,0xCE,0x55,0x28,0xDF,
    0x8C,0xA1,0x89,0x0D,0xBF,0xE6,0x42,0x68,0x41,0x99,0x2D,0x0F,0xB0,0x54,0xBB,0x16,
)
_RCON = (0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36)
_XTIME = tuple(((i << 1) ^ 0x1B) & 0xFF if (i & 0x80) else (i << 1) for i in range(256))


def _expand_key_256(key: bytes) -> list[list[int]]:
    if len(key) != 32:
        raise ValueError("AES-256 requires a 32-byte key")
    w = [list(key[i : i + 4]) for i in range(0, 32, 4)]
    for i in range(8, 60):
        t = w[i - 1][:]
        if i % 8 == 0:
            t = [_SBOX[t[1]] ^ _RCON[i // 8], _SBOX[t[2]], _SBOX[t[3]], _SBOX[t[0]]]
        elif i % 8 == 4:
            t = [_SBOX[b] for b in t]
        w.append([w[i - 8][j] ^ t[j] for j in range(4)])
    rks: list[list[int]] = []
    for r in range(15):
        blk: list[int] = []
        for col in range(4):
            blk.extend(w[r * 4 + col])
        rks.append(blk)
    return rks


def _aes256_encrypt_block(block: bytes, rks: list[list[int]]) -> bytes:
    s = [block[i] ^ rks[0][i] for i in range(16)]
    sb = _SBOX
    xt = _XTIME
    for r in range(1, 14):
        # SubBytes + ShiftRows
        t0, t1, t2, t3 = sb[s[0]], sb[s[5]], sb[s[10]], sb[s[15]]
        t4, t5, t6, t7 = sb[s[4]], sb[s[9]], sb[s[14]], sb[s[3]]
        t8, t9, t10, t11 = sb[s[8]], sb[s[13]], sb[s[2]], sb[s[7]]
        t12, t13, t14, t15 = sb[s[12]], sb[s[1]], sb[s[6]], sb[s[11]]
        rk = rks[r]
        # MixColumns + AddRoundKey
        u = t0 ^ t1 ^ t2 ^ t3
        s[0] = t0 ^ u ^ xt[t0 ^ t1] ^ rk[0]
        s[1] = t1 ^ u ^ xt[t1 ^ t2] ^ rk[1]
        s[2] = t2 ^ u ^ xt[t2 ^ t3] ^ rk[2]
        s[3] = t3 ^ u ^ xt[t3 ^ t0] ^ rk[3]

        u = t4 ^ t5 ^ t6 ^ t7
        s[4] = t4 ^ u ^ xt[t4 ^ t5] ^ rk[4]
        s[5] = t5 ^ u ^ xt[t5 ^ t6] ^ rk[5]
        s[6] = t6 ^ u ^ xt[t6 ^ t7] ^ rk[6]
        s[7] = t7 ^ u ^ xt[t7 ^ t4] ^ rk[7]

        u = t8 ^ t9 ^ t10 ^ t11
        s[8] = t8 ^ u ^ xt[t8 ^ t9] ^ rk[8]
        s[9] = t9 ^ u ^ xt[t9 ^ t10] ^ rk[9]
        s[10] = t10 ^ u ^ xt[t10 ^ t11] ^ rk[10]
        s[11] = t11 ^ u ^ xt[t11 ^ t8] ^ rk[11]

        u = t12 ^ t13 ^ t14 ^ t15
        s[12] = t12 ^ u ^ xt[t12 ^ t13] ^ rk[12]
        s[13] = t13 ^ u ^ xt[t13 ^ t14] ^ rk[13]
        s[14] = t14 ^ u ^ xt[t14 ^ t15] ^ rk[14]
        s[15] = t15 ^ u ^ xt[t15 ^ t12] ^ rk[15]

    rk = rks[14]
    out = [
        sb[s[0]] ^ rk[0], sb[s[5]] ^ rk[1], sb[s[10]] ^ rk[2], sb[s[15]] ^ rk[3],
        sb[s[4]] ^ rk[4], sb[s[9]] ^ rk[5], sb[s[14]] ^ rk[6], sb[s[3]] ^ rk[7],
        sb[s[8]] ^ rk[8], sb[s[13]] ^ rk[9], sb[s[2]] ^ rk[10], sb[s[7]] ^ rk[11],
        sb[s[12]] ^ rk[12], sb[s[1]] ^ rk[13], sb[s[6]] ^ rk[14], sb[s[11]] ^ rk[15],
    ]
    return bytes(out)


# --- NIST SP 800-38D GHASH & AES-256-GCM ---
_GCM_R = 0xE1000000000000000000000000000000


def _gf_mul(x: int, y: int) -> int:
    z = 0
    v = y
    for i in range(127, -1, -1):
        if (x >> i) & 1:
            z ^= v
        if v & 1:
            v = (v >> 1) ^ _GCM_R
        else:
            v >>= 1
    return z


def _ghash(h_int: int, aad: bytes, ct: bytes) -> bytes:
    y = 0
    for buf in (aad, ct):
        for off in range(0, len(buf), 16):
            blk = buf[off : off + 16]
            if len(blk) < 16:
                blk = blk + b"\x00" * (16 - len(blk))
            y = _gf_mul(y ^ int.from_bytes(blk, "big"), h_int)
    lengths = ((len(aad) * 8) << 64) | (len(ct) * 8)
    y = _gf_mul(y ^ lengths, h_int)
    return y.to_bytes(16, "big")


def aes256_gcm_encrypt(key: bytes, iv: bytes, plaintext: bytes, aad: bytes = b"") -> tuple[bytes, bytes]:
    if len(iv) != 12:
        raise ValueError("AES-GCM requires a 12-byte IV")
    rks = _expand_key_256(key)
    h_int = int.from_bytes(_aes256_encrypt_block(b"\x00" * 16, rks), "big")

    j0 = iv + b"\x00\x00\x00\x01"
    s0 = _aes256_encrypt_block(j0, rks)

    ct = bytearray(len(plaintext))
    ctr = 2
    for off in range(0, len(plaintext), 16):
        cb = iv + ctr.to_bytes(4, "big")
        ks = _aes256_encrypt_block(cb, rks)
        chunk = plaintext[off : off + 16]
        for i, b in enumerate(chunk):
            ct[off + i] = b ^ ks[i]
        ctr = (ctr + 1) & 0xFFFFFFFF

    ct_bytes = bytes(ct)
    gh = _ghash(h_int, aad, ct_bytes)
    tag = bytes(a ^ b for a, b in zip(s0, gh))
    return ct_bytes, tag


def aes256_gcm_decrypt(key: bytes, iv: bytes, ciphertext: bytes, tag: bytes, aad: bytes = b"") -> bytes:
    if len(iv) != 12 or len(tag) != 16:
        raise ValueError("Invalid IV or tag length")
    rks = _expand_key_256(key)
    h_int = int.from_bytes(_aes256_encrypt_block(b"\x00" * 16, rks), "big")
    j0 = iv + b"\x00\x00\x00\x01"
    s0 = _aes256_encrypt_block(j0, rks)
    expected_tag = bytes(a ^ b for a, b in zip(s0, _ghash(h_int, aad, ciphertext)))
    if expected_tag != tag:
        raise ValueError("AES-256-GCM authentication tag mismatch")

    pt = bytearray(len(ciphertext))
    ctr = 2
    for off in range(0, len(ciphertext), 16):
        cb = iv + ctr.to_bytes(4, "big")
        ks = _aes256_encrypt_block(cb, rks)
        chunk = ciphertext[off : off + 16]
        for i, b in enumerate(chunk):
            pt[off + i] = b ^ ks[i]
        ctr = (ctr + 1) & 0xFFFFFFFF
    return bytes(pt)


def encrypt_payload_bytes(password: str, payload: dict) -> bytes:
    if len(password) < 10:
        raise ValueError("Passphrase must be at least 10 characters.")
    salt = os.urandom(16)
    iv = os.urandom(12)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERS, dklen=32)
    pt = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ct, tag = aes256_gcm_encrypt(key, iv, pt)
    return salt + iv + ct + tag


def decrypt_payload_bytes(password: str, blob: bytes) -> dict:
    salt, iv, ct, tag = blob[:16], blob[16:28], blob[28:-16], blob[-16:]
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERS, dklen=32)
    pt = aes256_gcm_decrypt(key, iv, ct, tag)
    return json.loads(pt.decode("utf-8"))


def encrypt_skilltree_state(ops_dir: pathlib.Path, out_path: pathlib.Path, password: str) -> dict:
    import periastra_notify
    import periastra_os  # local module in tools/

    periastra_os.bootstrap_skilltree(ops_dir, force=False)
    state = periastra_os.collect_os_state(ops_dir)
    sync_tok = periastra_notify._env_or_secret(ops_dir, "OS_SYNC_TOKEN")
    worker_url = periastra_notify._env_or_secret(ops_dir, "CLOUDFLARE_WORKER_URL") or "https://periastra-exact-cron.periastra-swapnil.workers.dev"
    if sync_tok:
        state["cloud_sync"] = {"url": worker_url.rstrip("/"), "token": sync_tok}
    blob = encrypt_payload_bytes(password, state)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(blob)
    # Self-verify round-trip immediately
    dec = decrypt_payload_bytes(password, blob)
    assert dec["scoreboard"]["total_agents"] == state["scoreboard"]["total_agents"]
    return {
        "out_path": str(out_path),
        "bytes": len(blob),
        "agents": dec["scoreboard"]["total_agents"],
        "knowledge_docs": dec["scoreboard"]["knowledge_docs"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Encrypt Periastra SkillTree OS state into assets/private/skilltree_os.bin.")
    parser.add_argument("--ops-dir", type=pathlib.Path, default=ROOT / "ops")
    parser.add_argument("--out", type=pathlib.Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)

    pw = os.environ.get("SKILLTREE_PASSWORD")
    if not pw:
        pw1 = getpass.getpass("New passphrase for os.html (min 10 chars): ")
        pw2 = getpass.getpass("Confirm passphrase: ")
        if pw1 != pw2:
            print("Error: passphrases did not match. Nothing was changed.", file=sys.stderr)
            return 1
        pw = pw1
    res = encrypt_skilltree_state(args.ops_dir, args.out, pw)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
