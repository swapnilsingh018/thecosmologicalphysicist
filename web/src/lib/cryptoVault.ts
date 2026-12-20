/**
 * Browser WebCrypto AES-256-GCM + PBKDF2-HMAC-SHA256 vault decryption.
 * 100% wire-compatible with `tools/encrypt_skilltree.py` and `assets/private/skilltree_os.bin`.
 */

export interface EncryptedVaultEnvelope {
  v?: number;
  alg?: string;
  kdf?: string;
  iter: number;
  salt: string;
  iv: string;
  ct: string;
}

function base64ToBytes(b64: string): Uint8Array<ArrayBuffer> {
  const clean = b64.replace(/\s+/g, '');
  const bin = atob(clean);
  const buf = new ArrayBuffer(bin.length);
  const out = new Uint8Array(buf);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

export async function decryptVaultEnvelope<T = Record<string, unknown>>(
  envelope: EncryptedVaultEnvelope,
  passphrase: string
): Promise<T> {
  if (!passphrase || passphrase.length < 6) {
    throw new Error('Passphrase is too short.');
  }
  const subtle = globalThis.crypto?.subtle;
  if (!subtle) {
    throw new Error('WebCrypto API requires HTTPS or localhost.');
  }
  const enc = new TextEncoder();
  const salt = base64ToBytes(envelope.salt);
  const iv = base64ToBytes(envelope.iv);
  const ciphertext = base64ToBytes(envelope.ct);
  const iterations = Math.max(100_000, Number(envelope.iter || 310_000));

  const keyMaterial = await subtle.importKey(
    'raw',
    enc.encode(passphrase),
    { name: 'PBKDF2' },
    false,
    ['deriveKey']
  );

  const aesKey = await subtle.deriveKey(
    { name: 'PBKDF2', salt, iterations, hash: 'SHA-256' },
    keyMaterial,
    { name: 'AES-GCM', length: 256 },
    false,
    ['decrypt']
  );

  try {
    const plainBuf = await subtle.decrypt({ name: 'AES-GCM', iv }, aesKey, ciphertext);
    const jsonText = new TextDecoder().decode(plainBuf);
    return JSON.parse(jsonText) as T;
  } catch {
    throw new Error('Incorrect passphrase or corrupted vault envelope.');
  }
}

export async function fetchAndDecryptVault<T = Record<string, unknown>>(
  vaultUrl: string,
  passphrase: string
): Promise<T> {
  const res = await fetch(`${vaultUrl}?_t=${Date.now()}`, { cache: 'no-store' });
  if (!res.ok) {
    throw new Error(`Vault file unavailable (HTTP ${res.status}).`);
  }
  const envelope = (await res.json()) as EncryptedVaultEnvelope;
  return decryptVaultEnvelope<T>(envelope, passphrase);
}
