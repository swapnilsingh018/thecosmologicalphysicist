#!/usr/bin/env node
// Encrypt the private documents for private.html. Needs only Node.js (no installs).
//
//   node tools/encrypt-private.mjs              (asks for the password)
//   PRIVATE_PASSWORD='…' node tools/encrypt-private.mjs
//
// Reads content/private/manifest.json and the PDFs it lists (git-ignored),
// writes assets/private/index.bin and d1.bin, d2.bin, … (published).
// Same format as tools/encrypt_private.py:
//   index.bin = salt(16) | iv(12) | AES-256-GCM(manifest JSON) | tag(16)
//   dN.bin    = iv(12)   | AES-256-GCM(file bytes)            | tag(16)
//   key       = PBKDF2-HMAC-SHA256(password, salt, 310000, 32 bytes)
import { randomBytes, pbkdf2Sync, createCipheriv } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, readdirSync, unlinkSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SRC = join(ROOT, 'content', 'private');
const OUT = join(ROOT, 'assets', 'private');

function ask(question) {
  return new Promise(resolve => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: true });
    const write = rl._writeToOutput.bind(rl);
    rl._writeToOutput = s => write(s.startsWith(question) ? s : '*'.repeat(s.length ? 1 : 0));
    rl.question(question, answer => { rl.close(); process.stdout.write('\n'); resolve(answer); });
  });
}

function seal(key, iv, data) {
  const c = createCipheriv('aes-256-gcm', key, iv);
  return Buffer.concat([c.update(data), c.final(), c.getAuthTag()]);
}

const password = process.env.PRIVATE_PASSWORD || await ask('Password for the private page: ');
if (password.length < 10) { console.error('Use a password of at least 10 characters.'); process.exit(1); }

const manifest = JSON.parse(readFileSync(join(SRC, 'manifest.json'), 'utf8'));
const salt = randomBytes(16);
const key = pbkdf2Sync(password, salt, 310000, 32, 'sha256');

mkdirSync(OUT, { recursive: true });
for (const f of readdirSync(OUT)) if (f.endsWith('.bin')) unlinkSync(join(OUT, f));

const documents = manifest.documents.map((doc, i) => {
  const iv = randomBytes(12), name = `d${i + 1}.bin`;
  writeFileSync(join(OUT, name), Buffer.concat([iv, seal(key, iv, readFileSync(join(SRC, doc.file)))]));
  return { bin: name, title: doc.title, meta: doc.meta || '', filename: doc.file, type: 'application/pdf' };
});

const iv = randomBytes(12);
const index = Buffer.from(JSON.stringify({ title: manifest.title, note: manifest.note || '', documents }), 'utf8');
writeFileSync(join(OUT, 'index.bin'), Buffer.concat([salt, iv, seal(key, iv, index)]));
console.log(`Encrypted ${documents.length} documents into assets/private/`);
