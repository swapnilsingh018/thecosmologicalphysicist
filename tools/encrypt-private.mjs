#!/usr/bin/env node
// Encrypt the research portfolio for private.html. Needs only Node.js (no installs).
//
//   node tools/encrypt-private.mjs              (asks for the password)
//   PRIVATE_PASSWORD='…' node tools/encrypt-private.mjs
//
// Reads content/private/workspace.json (git-ignored) and writes the only
// published copy, assets/private/workspace.bin:
//   workspace.bin = salt(16) | iv(12) | AES-256-GCM(JSON) | tag(16)
//   key           = PBKDF2-HMAC-SHA256(password, salt, 310000, 32 bytes)
import { randomBytes, pbkdf2Sync, createCipheriv } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, readdirSync, unlinkSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const SRC = join(ROOT, 'content', 'private', 'workspace.json');
const OUT = join(ROOT, 'assets', 'private');

function ask(question) {
  return new Promise(resolve => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: true });
    const write = rl._writeToOutput.bind(rl);
    rl._writeToOutput = s => write(s.startsWith(question) ? s : (s.length ? '*' : ''));
    rl.question(question, answer => { rl.close(); process.stdout.write('\n'); resolve(answer); });
  });
}

const read = f => JSON.parse(readFileSync(f, 'utf8'));   // fails loudly on a JSON typo
const workspace = read(SRC);
const password = process.env.PRIVATE_PASSWORD || await ask('Password for the private page: ');
if (password.length < 10) { console.error('Use a password of at least 10 characters.'); process.exit(1); }

const salt = randomBytes(16), iv = randomBytes(12);
const key = pbkdf2Sync(password, salt, 310000, 32, 'sha256');
const c = createCipheriv('aes-256-gcm', key, iv);
const body = Buffer.concat([c.update(JSON.stringify(workspace), 'utf8'), c.final(), c.getAuthTag()]);

mkdirSync(OUT, { recursive: true });
for (const f of readdirSync(OUT)) if (f.endsWith('.bin')) unlinkSync(join(OUT, f));
writeFileSync(join(OUT, 'workspace.bin'), Buffer.concat([salt, iv, body]));
console.log('Encrypted the portfolio into assets/private/workspace.bin');
