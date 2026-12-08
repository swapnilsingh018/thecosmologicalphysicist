#!/usr/bin/env node
// Encrypt DiffCool-3D PyTorch FVM/Adjoint Solver, Benchmarks, Tests, and Telemetry
// into assets/private/datacenter_reproducibles.bin using client-side zero-knowledge encryption.
//
// Usage:
//   node tools/encrypt-datacenter-reproducibles.mjs
//   DATACENTER_PASSWORD='...' node tools/encrypt-datacenter-reproducibles.mjs
import { randomBytes, pbkdf2Sync, createCipheriv, createHash } from 'node:crypto';
import { readFileSync, writeFileSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const OUT_DIR = join(ROOT, 'assets', 'private');
const OUT_FILE = join(OUT_DIR, 'datacenter_reproducibles.bin');

const ARTIFACTS = [
  {
    id: 'solver_py',
    path: 'gpu-datacenter/diff_dc_solver.py',
    name: 'diff_dc_solver.py',
    kind: 'PyTorch 3-Tier FVM + IFT Adjoint',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Vectorized Darcy porous cold plate, CMOS leakage, JEDEC tREFI refresh, Arrhenius retention, and O(1)-memory Implicit Adjoint solver.',
  },
  {
    id: 'bench_py',
    path: 'gpu-datacenter/run_benchmarks.py',
    name: 'run_benchmarks.py',
    kind: 'Python V&V + Pareto + SciML',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Runs analytical Darcy check, AD-vs-FD probe audit, 3-grid Roache GCI (32/64/128), 3-way co-design, 8-Hi->32-Hi sweep, and PhysicsConstrainedDCNO.',
  },
  {
    id: 'tests_py',
    path: 'gpu-datacenter/test_invariants.py',
    name: 'test_invariants.py',
    kind: 'Unittest Adjoint & Conservation Suite',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Automated analytical Darcy pressure, mass-divergence, energy conservation, and IFT-vs-FD adjoint gradient verification suite.',
  },
  {
    id: 'readme_md',
    path: 'gpu-datacenter/README.md',
    name: 'README.md',
    kind: 'Documentation',
    mime: 'text/plain;charset=utf-8',
    text: true,
    desc: 'Mathematical formulation, solver architecture, and reproduction guide for DiffCool-3D.',
  },
  {
    id: 'pareto_json',
    path: 'gpu-datacenter/data/codesign_pareto.json',
    name: 'codesign_pareto.json',
    kind: 'Solved Co-Design Tensors (JSON)',
    mime: 'application/json;charset=utf-8',
    text: true,
    desc: '20-Hi 2.15 kW adjoint trajectory, uniform vs flow-only vs coupled metrics, and 20x20 spatial fields.',
  },
  {
    id: 'storage_json',
    path: 'gpu-datacenter/data/storage_scaling.json',
    name: 'storage_scaling.json',
    kind: '8-Hi -> 32-Hi Sweep Data (JSON)',
    mime: 'application/json;charset=utf-8',
    text: true,
    desc: 'Vertical memory/storage scaling metrics (256 GB -> 1,024 GB per module) vs 85 C JEDEC threshold.',
  },
  {
    id: 'verif_json',
    path: 'gpu-datacenter/data/verification.json',
    name: 'verification.json',
    kind: 'V&V & GCI Ledger (JSON)',
    mime: 'application/json;charset=utf-8',
    text: true,
    desc: 'Analytical Darcy error, random AD-vs-FD probes, and 3-grid Richardson GCI results.',
  },
  {
    id: 'sciml_json',
    path: 'gpu-datacenter/data/sciml_benchmark.json',
    name: 'sciml_benchmark.json',
    kind: 'DC-NO vs CNN Audit (JSON)',
    mime: 'application/json;charset=utf-8',
    text: true,
    desc: 'PhysicsConstrainedDCNO vs Baseline CNN ID/OOD error metrics and 5D Mahalanobis Trust Gate AUROC.',
  },
];

function askHidden(question) {
  return new Promise((resolve) => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout, terminal: true });
    const write = rl._writeToOutput.bind(rl);
    rl._writeToOutput = (s) => write(s.startsWith(question) ? s : (s.length ? '*' : ''));
    rl.question(question, (answer) => {
      rl.close();
      process.stdout.write('\n');
      resolve(answer);
    });
  });
}

async function main() {
  const password =
    process.env.DATACENTER_PASSWORD ||
    (await askHidden('Enter DiffCool-3D Vault password (min 10 chars, stays local): '));
  if (!password || password.length < 10) {
    console.error('Password must be >= 10 chars.');
    process.exit(1);
  }
  if (!process.env.DATACENTER_PASSWORD) {
    const confirm = await askHidden('Confirm password: ');
    if (confirm !== password) {
      console.error('Passwords do not match.');
      process.exit(1);
    }
  }
  const entries = [];
  for (const item of ARTIFACTS) {
    const full = join(ROOT, item.path);
    if (!existsSync(full)) {
      console.warn(`Skipping missing: ${item.path}`);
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
      content: item.text ? raw.toString('utf8') : raw.toString('base64'),
    });
    console.log(`  + Packed ${item.name} (${(st.size / 1024).toFixed(1)} KB)`);
  }
  const gz = gzipSync(Buffer.from(JSON.stringify({ version: 1, files: entries }), 'utf8'), { level: 9 });
  const salt = randomBytes(16);
  const iv = randomBytes(12);
  const key = pbkdf2Sync(password, salt, 310000, 32, 'sha256');
  const cipher = createCipheriv('aes-256-gcm', key, iv);
  const encrypted = Buffer.concat([cipher.update(gz), cipher.final(), cipher.getAuthTag()]);
  mkdirSync(OUT_DIR, { recursive: true });
  writeFileSync(OUT_FILE, Buffer.concat([salt, iv, encrypted]));
  console.log(
    `\nEncrypted ${entries.length} artifacts -> assets/private/datacenter_reproducibles.bin (${(statSync(OUT_FILE).size / 1024).toFixed(1)} KB)`
  );
}

main();
