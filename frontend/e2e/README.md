# Suite E2E & Vérification Visuelle (4 Tiers)

Suite opaque-box Playwright (`channel: 'msedge'`) + vérifications statiques pour la refonte « Instrument de Laboratoire » d'OpenStats.

## Prérequis

- Frontend actif sur `http://localhost:3000` (ou démarré automatiquement par `webServer`)
- Backend local actif sur `http://127.0.0.1:5000` avec les jeux de démo (`openstats_panel`, `openstats_series`, `openstats_clients`) pour le client `snap0001`
- Microsoft Edge installé localement (`channel: 'msedge'`)

## Commandes

```powershell
# Tier 1 — Conformité statique (tsc, vitest, <= 350 lignes, frontière R1, scan R2)
node e2e/tier1-compliance.mjs

# Tier 2 + Tier 4 — Parcours métier & captures light/dark (captures/final-redesign/)
npx playwright test donnees-cleaning.spec.ts explorer-guide.spec.ts analyzer-results.spec.ts canvas-shell.spec.ts

# Tier 3 — Invariants stricts post-refonte (R2/R3/R4) en light et dark
npx playwright test redesign-invariants.spec.ts redesign-canvas-wizard.spec.ts

# Suite Playwright complète
npm run test:e2e
```

> **À jour :** `tailles-ecran.spec.ts`. Les autres fichiers `.spec.ts` décrivent l'interface d'avant la refonte du 5 décembre 2026 (Explorateur, `/analyzer`, `/canvas`) et échouent : à réécrire ou à retirer.

## Architecture des fichiers

- `tier1-compliance.mjs` : Runner ESM de conformité statique (`tsc`, `vitest`, `<= 350` lignes, R1 git diff, scan R2)
- `workspace-session.ts` : Initialisation `localStorage` (`snap0001`), collecte erreurs console/5xx, export captures PNG
- `presentation-assertions.ts` : Assertions DOM & styles calculés (zéro pastille bordée, casse normale, focus clavier `Tab`, `tabular-nums`, palette papier/graphite)
- `donnees-cleaning.spec.ts` : `/` (`Données`), `/workflow`, `/workflow/:id/profile`, `/workflow/:id/clean`, états skeleton & erreur HTTP 500
- `explorer-guide.spec.ts` : `/explorer` (`Rapide`, `ReasoningTrace`) & `/docs` (`ANOVA`, KaTeX)
- `analyzer-results.spec.ts` : `/analyzer` (Méthodologie, Studio stationnarité) & AutoPipeline → `/analyzer/results`
- `canvas-shell.spec.ts` : `/canvas` (modèle `"Analyse des Ventes"`, exécution complète) & palette `Ctrl+K`
- `redesign-invariants.spec.ts` : Gate strict R2/R3/R4 (Shell/Données, Typage & Nettoyage, Guide, Explorateur FDR) en `light` & `dark`
- `redesign-canvas-wizard.spec.ts` : Gate strict R4 (Tests & Séries, Résultats, Canvas Nodal) en `light` & `dark`
- `tailles-ecran.spec.ts` : 11 écrans en 17 tailles, un graphique réel, la panne du serveur
