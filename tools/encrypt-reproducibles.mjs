#!/usr/bin/env node
// Encrypt Cryo-TPMS CAD, C++17 Solver, SciML weights, Python scripts & Beamer PDF
// into assets/private/reproducibles.bin using client-side zero-knowledge encryption.
//
// Usage:
//   node tools/encrypt-reproducibles.mjs        (prompts cleanly in terminal; masked input)
//
// Format:
//   reproducibles.bin = salt(16) | iv(12) | AES-256-GCM(gzip(JSON)) | authTag(16)
//   key               = PBKDF2-HMAC-SHA256(password, salt, 310000, 32 bytes)

import { randomBytes, pbkdf2Sync, createCipheriv, createHash } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT_DIR = join(ROOT, 'assets', 'private');
const OUT_FILE = join(OUT_DIR, 'reproducibles.bin');

const ARTIFACTS = [
  {
    id: 'cad_cpp',
    path: 'quantum-cfd/cad/tpms_cad_gen.cpp',
    name: 'tpms_cad_gen.cpp',
    kind: 'C++17 CAD Kernel',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Implicit Helical Gyroid-Tesla level-set manifold & 6-tet Marching Tetrahedra STL synthesizer.'
  },
  {
    id: 'solver_cpp',
    path: 'quantum-cfd/solver/quantum_ns_solver.cpp',
    name: 'quantum_ns_solver.cpp',
    kind: 'C++17 CFD Solver',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: '5-level cut-wall Multigrid Navier-Stokes + Debye/Casimir/Kapitza ILU(0)-BiCGSTAB solver.'
  },
  {
    id: 'doe_py',
    path: 'quantum-cfd/scripts/run_validation_and_doe.py',
    name: 'run_validation_and_doe.py',
    kind: 'Python V&V + DoE',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Analytical Poiseuille check, 3-grid Roache GCI harness, and 156-run 10D LHS worker pool.'
  },
  {
    id: 'sciml_py',
    path: 'quantum-cfd/scripts/train_neural_operator.py',
    name: 'train_neural_operator.py',
    kind: 'PyTorch SciML Trainer',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Darcy-Forchheimer normalized PC-UFNO vs Baseline-UNet trainer + 10D Mahalanobis OOD gate.'
  },
  {
    id: 'export_py',
    path: 'quantum-cfd/scripts/export_web_bundle.py',
    name: 'export_web_bundle.py',
    kind: 'Python Bundle Exporter',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Distills STL facet samples, 2D FVM tensors, and SciML evaluation arrays for web display.'
  },
  {
    id: 'cad_stl',
    path: 'quantum-cfd/data/gyroid_tesla_coldplate.stl',
    name: 'gyroid_tesla_coldplate.stl',
    kind: '3D Watertight CAD STL',
    mime: 'application/octet-stream',
    text: false,
    desc: '160,804-triangle watertight binary STL manifold (36 x 12 x 4 mm cold plate).'
  },
  {
    id: 'ml_pt',
    path: 'quantum-cfd/data/ml_checkpoints.pt',
    name: 'ml_checkpoints.pt',
    kind: 'PyTorch Weights',
    mime: 'application/octet-stream',
    text: false,
    desc: 'Trained PC-UFNO (392,704 params) & Baseline-UNet (183,764 params) state dicts.'
  },
  {
    id: 'beamer_pdf',
    path: 'quantum-cfd/beamer/Cryo_TPMS_Presentation.pdf',
    name: 'Cryo_TPMS_Presentation.pdf',
    kind: 'Conference Deck (24 Slides)',
    mime: 'application/pdf',
    text: false,
    desc: 'Academic white-background 24-slide LaTeX Beamer presentation deck.'
  }
];

function askHidden(question) {
  return new Promise(resolve => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: true });
    const write = rl._writeToOutput.bind(rl);
    rl._writeToOutput = s => write(s.startsWith(question) ? s : (s.length ? '*' : ''));
    rl.question(question, answer => { rl.close(); process.stdout.write('\n'); resolve(answer); });
  });
}

async function main() {
  const skipBinaries = process.argv.includes('--code-only');
  const password = process.env.REPRO_PASSWORD || await askHidden('Enter Reproducibles Vault password (min 10 chars, stays local): ');
  if (!password || password.length < 10) {
    console.error('Error: Password must be at least 10 characters.');
    process.exit(1);
  }
  if (!process.env.REPRO_PASSWORD) {
    const confirm = await askHidden('Confirm password: ');
    if (confirm !== password) {
      console.error('Error: Passwords do not match.');
      process.exit(1);
    }
  }

  const entries = [];
  for (const item of ARTIFACTS) {
    if (skipBinaries && !item.text) continue;
    const full = join(ROOT, item.path);
    if (!existsSync(full)) {
      console.warn(`Skipping missing optional file: ${item.path}`);
      continue;
    }
    const raw = readFileSync(full);
    const sha256 = createHash('sha256').update(raw).digest('hex');
    const st = statSync(full);
    entries.push({
      id: item.id,
      name: item.name,
      kind: item.kind,
      mime: item.mime,
      desc: item.desc,
      sizeBytes: st.size,
      sha256,
      isText: item.text,
      content: item.text ? raw.toString('utf8') : raw.toString('base64')
    });
    console.log(`  + Packed ${item.name} (${(st.size / 1024).toFixed(1)} KB, sha256=${sha256.slice(0, 12)}...)`);
  }

  const payload = {
    version: 1,
    generatedAt: new Date().toISOString(),
    compression: 'gzip',
    files: entries
  };

  const gz = gzipSync(Buffer.from(JSON.stringify(payload), 'utf8'), { level: 9 });
  const salt = randomBytes(16);
  const iv = randomBytes(12);
  const key = pbkdf2Sync(password, salt, 310000, 32, 'sha256');
  const cipher = createCipheriv('aes-256-gcm', key, iv);
  const encrypted = Buffer.concat([cipher.update(gz), cipher.final(), cipher.getAuthTag()]);
  const blob = Buffer.concat([salt, iv, encrypted]);

  mkdirSync(OUT_DIR, { recursive: true });
  writeFileSync(OUT_FILE, blob);
  console.log(`\nEncrypted ${entries.length} artifacts -> assets/private/reproducibles.bin (${(blob.length / (1024 * 1024)).toFixed(2)} MB)`);
  console.log('Your password was never stored or written to disk.');
}

main();
