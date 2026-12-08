#!/usr/bin/env node
/**
 * Contrôle du design system (refonte UI, ELMAS.md §2 et §4).
 *
 * Signale dans src/ :
 *  - les classes Tailwind de palette brute (bg-red-400, text-surface-300…),
 *    qui contournent les tokens sémantiques `--ui-*` ;
 *  - les blancs/noirs codés en dur (text-white, bg-black…) ;
 *  - les couleurs hexadécimales littérales dans le code TS/TSX ;
 *  - les fichiers de plus de 350 lignes.
 *
 * Usage : node scripts/check-design-tokens.mjs [--strict] [--top N]
 * Sans --strict le script informe (code 0) ; avec --strict il échoue (code 1)
 * dès qu'une violation existe — mode prévu pour la fin de la migration (phase 7).
 */
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('..', import.meta.url));
const SRC = join(ROOT, 'src');
const MAX_LINES = 350;

// Fichiers qui DÉFINISSENT la palette : les hex y sont la source, pas une fuite.
const HEX_ALLOWLIST = new Set(['src/components/viz/chartPalette.ts', 'src/components/viz/plotlyTheme.ts']);

const RULES = [
  {
    id: 'palette-class',
    label: 'Classe de palette brute (utiliser ui-* ou var(--ui-…))',
    pattern:
      /\b(?:bg|text|border|ring|fill|stroke|divide|outline|from|via|to|placeholder|decoration|shadow)-(?:surface|accent|primary|secondary|red|rose|emerald|green|amber|yellow|orange|blue|sky|cyan|teal|slate)-\d{2,3}\b/g,
    appliesTo: file => /\.(tsx?|jsx?)$/.test(file),
  },
  {
    id: 'absolute-color-class',
    label: 'Blanc/noir codé en dur (text-white, bg-black…)',
    pattern: /\b(?:bg|text|border|fill|stroke)-(?:white|black)\b/g,
    appliesTo: file => /\.(tsx?|jsx?)$/.test(file),
  },
  {
    id: 'hex-literal',
    label: 'Couleur hexadécimale littérale',
    pattern: /['"`]#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b/g,
    appliesTo: file => /\.(tsx?|jsx?)$/.test(file) && !HEX_ALLOWLIST.has(file),
  },
];

function listSourceFiles(directory) {
  return readdirSync(directory).flatMap(entry => {
    const path = join(directory, entry);
    if (statSync(path).isDirectory()) return listSourceFiles(path);
    return /\.(tsx?|jsx?|css)$/.test(entry) ? [path] : [];
  });
}

function isTestFile(file) {
  return /\.test\.(tsx?|jsx?)$/.test(file) || file.includes('/test/');
}

/** Analyse un fichier et renvoie ses violations par règle, plus son nombre de lignes. */
function inspectFile(absolutePath) {
  const file = relative(ROOT, absolutePath).split(sep).join('/');
  const content = readFileSync(absolutePath, 'utf-8');
  const counts = {};
  for (const rule of RULES) {
    if (!rule.appliesTo(file)) continue;
    const matches = content.match(rule.pattern);
    if (matches?.length) counts[rule.id] = matches.length;
  }
  return { file, counts, lineCount: content.split('\n').length };
}

function parseArgs(argv) {
  const topIndex = argv.indexOf('--top');
  return {
    isStrict: argv.includes('--strict'),
    top: topIndex >= 0 ? Number(argv[topIndex + 1]) || 10 : 10,
  };
}

function printReport(reports, oversized, top) {
  let total = 0;
  for (const rule of RULES) {
    const offenders = reports
      .filter(report => report.counts[rule.id])
      .sort((a, b) => b.counts[rule.id] - a.counts[rule.id]);
    const occurrences = offenders.reduce((sum, report) => sum + report.counts[rule.id], 0);
    total += occurrences;
    console.log(`\n■ ${rule.label} — ${occurrences} occurrence(s) dans ${offenders.length} fichier(s)`);
    offenders.slice(0, top).forEach(report => console.log(`   ${String(report.counts[rule.id]).padStart(4)}  ${report.file}`));
  }
  console.log(`\n■ Fichiers de plus de ${MAX_LINES} lignes — ${oversized.length}`);
  oversized.forEach(report => console.log(`   ${String(report.lineCount).padStart(4)}  ${report.file}`));
  return total + oversized.length;
}

const { isStrict, top } = parseArgs(process.argv.slice(2));
const reports = listSourceFiles(SRC)
  .filter(path => !isTestFile(path.split(sep).join('/')))
  .map(inspectFile);
const oversized = reports.filter(report => report.lineCount > MAX_LINES).sort((a, b) => b.lineCount - a.lineCount);

console.log('Contrôle du design system OpenStats');
const violations = printReport(reports, oversized, top);
console.log(`\nTotal : ${violations} violation(s).${isStrict ? '' : ' (mode informatif : --strict pour échouer)'}`);
process.exit(isStrict && violations > 0 ? 1 : 0);
