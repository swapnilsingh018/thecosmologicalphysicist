#!/usr/bin/env python3
"""Encrypt the private documents for private.html.

Sources live in content/private/ (git-ignored, never published):
  manifest.json  - title, note and the list of documents
  *.pdf          - the documents themselves

Usage:
  PRIVATE_PASSWORD='your password' python3 tools/encrypt_private.py
  (or run without the variable and type the password when asked)

Writes assets/private/index.bin and one .bin per document. Only these
encrypted files are published. Run again whenever the documents or the
password change.

Format (decrypted in the browser with WebCrypto):
  index.bin  = salt(16) | iv(12) | AES-256-GCM(manifest JSON)
  dN.bin     = iv(12)   | AES-256-GCM(file bytes)
  key        = PBKDF2-HMAC-SHA256(password, salt, 310000 iterations, 32 bytes)
"""
import getpass, json, os, secrets, sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "content" / "private"
OUT = ROOT / "assets" / "private"
ITER = 310_000


def main():
    password = os.environ.get("PRIVATE_PASSWORD") or getpass.getpass("Password for the private page: ")
    if len(password) < 10:
        sys.exit("Use a password of at least 10 characters.")
    manifest = json.loads((SRC / "manifest.json").read_text("utf8"))
    salt = secrets.token_bytes(16)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode("utf8"))
    aes = AESGCM(key)

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.bin"):
        old.unlink()

    public_docs = []
    for i, doc in enumerate(manifest["documents"], 1):
        data = (SRC / doc["file"]).read_bytes()
        iv = secrets.token_bytes(12)
        name = f"d{i}.bin"
        (OUT / name).write_bytes(iv + aes.encrypt(iv, data, None))
        public_docs.append({"bin": name, "title": doc["title"], "meta": doc.get("meta", ""),
                            "filename": doc["file"], "type": "application/pdf"})

    index = {"title": manifest["title"], "note": manifest.get("note", ""), "documents": public_docs}
    iv = secrets.token_bytes(12)
    (OUT / "index.bin").write_bytes(salt + iv + aes.encrypt(iv, json.dumps(index).encode("utf8"), None))
    print(f"Encrypted {len(public_docs)} documents into {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
