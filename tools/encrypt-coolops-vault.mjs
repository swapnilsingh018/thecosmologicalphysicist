#!/usr/bin/env node
// Encrypt Periastra CoolOps v1.2.0 confidential dossier, PDF treatise, PPT executive deck,
// and verification report into assets/private/coolops_vault.bin using 600,000-round PBKDF2 + AES-256-GCM.
//
// Usage:
//   COOLOPS_VAULT_PASSWORD='...' node tools/encrypt-coolops-vault.mjs
import { randomBytes, pbkdf2Sync, createCipheriv, createHash } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const DOSSIER_PATH = join(ROOT, 'content', 'private', 'coolops_dossier.json');
const OUT_DIR = join(ROOT, 'assets', 'private');
const OUT_FILE = join(OUT_DIR, 'coolops_vault.bin');

const DOCS = [
  {
    id: 'treatise',
    path: 'docs/Periastra_CoolOps_v1.2.0_Complete_Technical_Treatise.pdf',
    title: 'Complete Technical Treatise (v1.2.0)',
    subtitle: '134-Page Exhaustive Monograph: Thermodynamics, 3D FVM-CHT, MGX CAD & 29-Module Software',
    badge: '134 PAGES · PDF',
    filename: 'Periastra_CoolOps_v1.2.0_Complete_Technical_Treatise.pdf',
  },
  {
    id: 'deck',
    path: 'docs/Periastra_CoolOps_v1.2.0_Executive_Pitch_Deck.pdf',
    title: 'Executive Acquisition & Investor Deck (PPT)',
    subtitle: '8-Slide Strategic Briefing: Commercial Economics, 140k-Hour Resilience & Acquisition Moat',
    badge: '8 SLIDES · PPT DECK',
    filename: 'Periastra_CoolOps_v1.2.0_Executive_Pitch_Deck.pdf',
  },
  {
    id: 'sim_report',
    path: 'docs/Periastra_CoolOps_v1.2.0_Simulation_Verification_Report.pdf',
    title: 'Independent Simulation Verification Report',
    subtitle: '14-Page V&V 20 Roache GCI Audit, 60-Case Parity & Architectural Novelty Differentiation',
    badge: '14 PAGES · V&V PDF',
    filename: 'Periastra_CoolOps_v1.2.0_Simulation_Verification_Report.pdf',
  },
];

function ask(question) {
  return new Promise(resolve => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: true });
    const write = rl._writeToOutput.bind(rl);
    rl._writeToOutput = s => write(s.startsWith(question) ? s : (s.length ? '*' : ''));
    rl.question(question, answer => { rl.close(); process.stdout.write('\n'); resolve(answer); });
  });
}

if (!existsSync(DOSSIER_PATH)) {
  console.error('Missing content/private/coolops_dossier.json — run python3 tools/generate-coolops-vault-content.py first.');
  process.exit(1);
}

const password = process.env.COOLOPS_VAULT_PASSWORD || await ask('Passphrase for CoolOps confidential vault (>=12 chars): ');
if (password.length < 12) {
  console.error('Security requirement: passphrase must be at least 12 characters.');
  process.exit(1);
}

const dossier = JSON.parse(readFileSync(DOSSIER_PATH, 'utf8'));
const documents = DOCS.map(spec => {
  const full = join(ROOT, spec.path);
  if (!existsSync(full)) {
    console.error('Missing PDF artifact:', full);
    process.exit(1);
  }
  const bytes = readFileSync(full);
  return {
    id: spec.id,
    title: spec.title,
    subtitle: spec.subtitle,
    badge: spec.badge,
    filename: spec.filename,
    bytes_len: bytes.length,
    sha256: createHash('sha256').update(bytes).digest('hex'),
    b64: bytes.toString('base64'),
  };
});

const payload = {
  schema: 'periastra.coolops.vault.v1',
  iterations: 600000,
  meta: dossier.meta,
  chapters: dossier.chapters,
  documents,
};

const plainJson = Buffer.from(JSON.stringify(payload), 'utf8');
const compressed = gzipSync(plainJson, { level: 9 });
const salt = randomBytes(16);
const iv = randomBytes(12);
const key = pbkdf2Sync(password, salt, 600000, 32, 'sha256');
const cipher = createCipheriv('aes-256-gcm', key, iv);
const encrypted = Buffer.concat([cipher.update(compressed), cipher.final(), cipher.getAuthTag()]);

mkdirSync(OUT_DIR, { recursive: true });
writeFileSync(OUT_FILE, Buffer.concat([salt, iv, encrypted]));
console.log(
  `Encrypted CoolOps Vault -> assets/private/coolops_vault.bin ` +
  `(${plainJson.length.toLocaleString()} B raw -> ${compressed.length.toLocaleString()} B gzip -> ` +
  `${(encrypted.length + 28).toLocaleString()} B AES-256-GCM)`
);
