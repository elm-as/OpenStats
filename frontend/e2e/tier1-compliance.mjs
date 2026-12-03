import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const E2E_DIR = path.dirname(fileURLToPath(import.meta.url));
const FRONTEND_DIR = path.resolve(E2E_DIR, '..');
const REPO_ROOT = path.resolve(FRONTEND_DIR, '..');
const MAX_LINES = 350;
const CAUSAL_PATH = 'backend/app/core/causal_inference.py';
const CAUSAL_BASELINE_HASH = '06977e3a721b64a6c7e7bea605816cfb36c6e307';

const TEXT_EXTS = new Set(['.ts', '.tsx', '.js', '.jsx', '.mjs', '.cjs', '.css', '.html']);
const FORBIDDEN_DIRS = new Set(['utils', 'helpers', 'misc', 'common']);

const R1_FORBIDDEN_EXACT = new Set([
  'frontend/src/App.tsx',
  'frontend/src/main.tsx',
  'frontend/src/hooks.ts',
  'frontend/src/vite-env.d.ts',
  'frontend/src/lib/apiBase.ts',
  'frontend/src/lib/apiBase.test.ts',
  'frontend/src/docs/analysesData.ts',
  'frontend/src/docs/types.ts',
  'frontend/src/components/shell/useWorkspace.ts',
  'frontend/src/components/shell/sessionPersistence.test.ts',
  'frontend/src/components/explorer/explorerSessionStore.ts',
  'frontend/src/components/explorer/useExplorer.ts',
  'frontend/src/components/explorer/explorerTypes.ts',
  'frontend/src/components/methodology/methodologySessionStore.ts',
  'frontend/src/components/methodology/useMethodology.ts',
  'frontend/src/components/methodology/methodologyTypes.ts',
  'frontend/src/components/wizard/wizardSessionStore.ts',
  'frontend/src/components/wizard/useAnalysisExecutor.ts',
  'frontend/src/components/pipeline/useAutoPipeline.ts',
  'frontend/src/components/pipeline/usePipelineRecipe.ts',
  'frontend/src/components/pipeline/usePipelineSelection.ts',
  'frontend/src/components/pipeline/PipelineTypes.ts',
  'frontend/src/components/multivariateTS/useMultivariateRun.ts',
  'frontend/src/components/multivariateTS/usePerModelExploration.ts',
  'frontend/src/components/canvas/canvasSessionStore.ts',
  'frontend/src/components/canvas/canvasCodeExport.ts',
  'frontend/src/components/canvas/templates.ts',
  'frontend/src/components/canvas/useCanvasGraph.ts',
  'frontend/src/components/canvas/useCanvasPipeline.ts',
  'frontend/src/components/canvas/useCanvasHistory.ts',
  'frontend/src/components/canvas/useCanvasLayout.ts',
  'frontend/src/components/canvas/useCanvasExport.ts',
  'frontend/src/components/canvas/useCanvasWorkspace.ts',
  'frontend/src/components/canvas/nodes/canvasColumnResolver.ts',
  'frontend/src/components/viz/chartAnalyticsExport.ts',
  'frontend/src/components/canvas/results/resultChartGeometry.ts',
  'frontend/src/components/ui/errorMessage.ts',
  'frontend/src/components/ui/errorMessage.test.ts',
  'frontend/src/components/canvas/results/ResultAtoms.test.ts',
]);

const R1_FORBIDDEN_PREFIXES = [
  'backend/',
  'frontend/electron/',
  'frontend/src/store/',
  'frontend/src/types/',
  'frontend/src/docs/data/',
];

const R2_PATTERNS = [
  { name: 'spaced-uppercase', regex: /\b(?:uppercase|tracking-wider|tracking-widest)\b/ },
  { name: 'css-uppercase', regex: /text-transform\s*:\s*uppercase/i },
  {
    name: 'indigo-violet-purple',
    regex: /\b(?:from|to|via|border|text|bg|ring|fill|stroke|outline|shadow|divide|accent)-(?:indigo|violet|purple)(?:-\d+\b|-\[[^\]]+\]|\b)|\b(?:indigo|violet|purple)-(?:\d+\b|\[[^\]]+\])/,
  },
  {
    name: 'tailwind-purple-key',
    regex: /['"]?(?:indigo|violet|purple)['"]?\s*:/,
    fileOnly: 'frontend/tailwind.config.js',
  },
  { name: 'cyber-dark-hex', regex: /#0c0f1a|#020610/i },
  { name: 'cyber-dark-rgb', regex: /rgb\(\s*12\s*,\s*15\s*,\s*26\s*\)/i },
  { name: 'cyber-cyan-hex', regex: /#06b6d4/i },
  { name: 'cyber-cyan-rgb', regex: /rgb\(\s*6\s*,\s*182\s*,\s*212\s*\)/i },
  { name: 'slate-950-class', regex: /\b(?:from|to|via|border|text|bg|ring|fill|stroke)-slate-950\b/ },
  { name: 'gradient-class', regex: /\bbg-gradient-/ },
];

function runShell(cmd, cwd) {
  try {
    const out = execSync(cmd, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });
    return { ok: true, output: out.trim() };
  } catch (err) {
    const stdout = err.stdout ? String(err.stdout) : '';
    const stderr = err.stderr ? String(err.stderr) : '';
    return { ok: false, output: `${stdout}\n${stderr}`.trim() };
  }
}

function walkFiles(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (entry.name !== 'node_modules' && entry.name !== 'dist') walkFiles(full, out);
      continue;
    }
    out.push(full);
  }
  return out;
}

function findForbiddenDirs(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const full = path.join(dir, entry.name);
    if (FORBIDDEN_DIRS.has(entry.name.toLowerCase())) out.push(path.relative(FRONTEND_DIR, full));
    findForbiddenDirs(full, out);
  }
  return out;
}

function checkLineCounts() {
  const candidates = [
    ...walkFiles(path.join(FRONTEND_DIR, 'src')),
    ...walkFiles(E2E_DIR),
    path.join(FRONTEND_DIR, 'playwright.config.ts'),
    path.join(FRONTEND_DIR, 'tailwind.config.js'),
    path.join(FRONTEND_DIR, 'index.html'),
  ];
  const violations = [];
  let scanned = 0;
  for (const file of candidates) {
    if (!fs.existsSync(file)) continue;
    if (!TEXT_EXTS.has(path.extname(file).toLowerCase())) continue;
    scanned += 1;
    const raw = fs.readFileSync(file, 'utf8');
    const lines = raw.length === 0 ? 0 : raw.replace(/\r?\n$/, '').split(/\r?\n/).length;
    if (lines > MAX_LINES) {
      violations.push(`${path.relative(FRONTEND_DIR, file).replace(/\\/g, '/')}: ${lines} lines (> ${MAX_LINES})`);
    }
  }
  return { ok: violations.length === 0, summary: `${scanned} files checked`, violations };
}

function isR1Forbidden(repoRel) {
  if (repoRel === CAUSAL_PATH) return false;
  if (R1_FORBIDDEN_EXACT.has(repoRel)) return true;
  return R1_FORBIDDEN_PREFIXES.some((prefix) => repoRel.startsWith(prefix));
}

function extractGitPaths() {
  const statusRes = runShell('git -c core.quotepath=false status --porcelain -uall', REPO_ROOT);
  const diffRes = runShell('git -c core.quotepath=false diff --name-only HEAD', REPO_ROOT);
  if (!statusRes.ok || !diffRes.ok) {
    return { ok: false, paths: [], error: statusRes.output || diffRes.output };
  }
  const set = new Set();
  for (const line of statusRes.output.split(/\r?\n/)) {
    if (!line.trim()) continue;
    const raw = line.slice(3).trim();
    const clean = raw.includes(' -> ') ? raw.split(' -> ').pop().trim() : raw;
    set.add(clean.replace(/^"|"$/g, '').replace(/\\/g, '/'));
  }
  for (const line of diffRes.output.split(/\r?\n/)) {
    if (line.trim()) set.add(line.trim().replace(/\\/g, '/'));
  }
  return { ok: true, paths: [...set] };
}

function checkR1Boundary() {
  const violations = [];
  const gitPaths = extractGitPaths();
  if (!gitPaths.ok) {
    return { ok: false, summary: 'git inspection failed', violations: [gitPaths.error] };
  }
  const hashRes = runShell(`git hash-object ${CAUSAL_PATH}`, REPO_ROOT);
  if (!hashRes.ok || hashRes.output !== CAUSAL_BASELINE_HASH) {
    violations.push(`${CAUSAL_PATH} hash mismatch: got "${hashRes.output}", expected "${CAUSAL_BASELINE_HASH}"`);
  }
  for (const p of gitPaths.paths) {
    if (isR1Forbidden(p)) violations.push(`Forbidden file modified/untracked: ${p}`);
  }
  for (const dir of [...findForbiddenDirs(path.join(FRONTEND_DIR, 'src')), ...findForbiddenDirs(E2E_DIR)]) {
    violations.push(`Forbidden ELMAS.md directory: ${dir.replace(/\\/g, '/')}`);
  }
  return {
    ok: violations.length === 0,
    summary: `causal_inference.py pinned (${CAUSAL_BASELINE_HASH.slice(0, 8)}), ${gitPaths.paths.length} changed paths`,
    violations,
  };
}

function isR2Excluded(repoRel) {
  if (isR1Forbidden(repoRel)) return true;
  if (repoRel.includes('/src/test/') || /\.test\.[tj]sx?$/.test(repoRel)) return true;
  return false;
}

function matchR2Patterns(line, repoRel) {
  const hits = [];
  for (const pat of R2_PATTERNS) {
    if (pat.fileOnly && repoRel !== pat.fileOnly) continue;
    if (pat.regex.test(line)) hits.push(pat.name);
  }
  return hits;
}

function scanFileLines(file, repoRel) {
  const lines = fs.readFileSync(file, 'utf8').split(/\r?\n/);
  const hits = [];
  for (let idx = 0; idx < lines.length; idx += 1) {
    const matched = matchR2Patterns(lines[idx], repoRel);
    for (const patName of matched) {
      hits.push(`${repoRel}:${idx + 1} [${patName}] ${lines[idx].trim().slice(0, 90)}`);
    }
  }
  return hits;
}

function checkR2StaticScan() {
  const srcFiles = walkFiles(path.join(FRONTEND_DIR, 'src')).filter((f) => /\.(ts|tsx|css)$/.test(f));
  const files = [
    ...srcFiles,
    path.join(FRONTEND_DIR, 'tailwind.config.js'),
    path.join(FRONTEND_DIR, 'index.html'),
  ];
  const violations = [];
  for (const file of files) {
    if (!fs.existsSync(file)) continue;
    const repoRel = path.relative(REPO_ROOT, file).replace(/\\/g, '/');
    if (isR2Excluded(repoRel)) continue;
    violations.push(...scanFileLines(file, repoRel));
  }
  return { ok: violations.length === 0, summary: `${violations.length} R2 violation(s)`, violations };
}

function printResult(label, res) {
  const tag = res.ok ? 'PASS' : 'FAIL';
  console.log(`[${tag}] ${label} — ${res.summary}`);
  for (const v of res.violations ?? []) console.log(`       - ${v}`);
}

const tscRes = runShell('npx tsc -b --noEmit', FRONTEND_DIR);
const vitestRes = runShell('npm test -- --run', FRONTEND_DIR);
const lineRes = checkLineCounts();
const r1Res = checkR1Boundary();
const r2Res = checkR2StaticScan();

const checks = [
  ['TypeScript (tsc -b --noEmit)', { ok: tscRes.ok, summary: tscRes.ok ? '0 errors' : 'type errors', violations: tscRes.ok ? [] : tscRes.output.split(/\r?\n/).slice(0, 20) }],
  ['Vitest (npm test -- --run)', { ok: vitestRes.ok, summary: vitestRes.ok ? 'all tests passed' : 'test failures', violations: vitestRes.ok ? [] : vitestRes.output.split(/\r?\n/).slice(-20) }],
  ['Line Count (<= 350 lines)', lineRes],
  ['R1 Forbidden Boundary & Dirs', r1Res],
  ['R2 Static Token/Style Scan', r2Res],
];

console.log('=== OpenStats Tier 1 Compliance Report ===');
let allPassed = true;
for (const [label, res] of checks) {
  printResult(label, res);
  if (!res.ok) allPassed = false;
}
console.log(`=== Overall Tier 1: ${allPassed ? 'PASS' : 'FAIL'} ===`);
process.exit(allPassed ? 0 : 1);
