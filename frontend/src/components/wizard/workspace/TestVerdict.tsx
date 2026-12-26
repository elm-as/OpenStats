import { useState } from 'react';
import { useDispatch } from 'react-redux';
import { Bookmark, Check, Minus } from 'lucide-react';
import type { TestResult } from '../../../types';
import { addPinnedItem } from '../../../store/slices/pinnedNotesSlice';
import { verdictSentence } from './verdict-sentence';

interface Props {
  analysisKey: string;
  result: TestResult;
  config: Record<string, string>;
}

const EFFECT_NAMES: Record<string, string> = {
  d_cohen: 'd de Cohen',
  r: 'r',
  eta_squared: 'η²',
  eta_squared_h: 'η² (H)',
  cramers_v: 'V de Cramér',
};

/** Niveau 0-3 de la taille d'effet, d'après le libellé du backend. */
const EFFECT_LEVEL: Record<string, number> = { négligeable: 0, faible: 1, modéré: 2, grand: 3, fort: 3 };

const fmt = (value: number, digits = 3) =>
  Number.isFinite(value) ? value.toLocaleString('fr-FR', { maximumFractionDigits: digits }) : '–';

const formatP = (p: number) => (p < 0.0001 ? '< 0,0001' : fmt(p, 4));

/** Phrase-verdict lisible, construite à partir des variables choisies. */
function verdictTitle(key: string, significant: boolean, config: Record<string, string>): string {
  if (key === 'test_compare_means') {
    return significant
      ? `${config.value_col} diffère selon ${config.group_col}`
      : `Pas de différence nette de ${config.value_col} selon ${config.group_col}`;
  }
  if (key === 'test_independence') {
    return significant
      ? `${config.col1} et ${config.col2} sont liées`
      : `Rien n’indique de lien entre ${config.col1} et ${config.col2}`;
  }
  return significant
    ? `${config.col1} et ${config.col2} sont corrélées`
    : `Pas de corrélation nette entre ${config.col1} et ${config.col2}`;
}

/** Résultat d'un test : verdict, chiffres clés, moyennes par groupe si disponibles. */
export function TestVerdict({ analysisKey, result, config }: Props) {
  const dispatch = useDispatch();
  const [pinned, setPinned] = useState(false);
  const effectKey = Object.keys(result.effect_size ?? {}).find(k => k in EFFECT_NAMES);
  const effectValue = effectKey ? Number(result.effect_size[effectKey]) : NaN;
  const effectLabel = String(result.effect_size?.interpretation ?? '');
  const level = EFFECT_LEVEL[effectLabel] ?? -1;
  const title = verdictTitle(analysisKey, result.significant, config);
  const sentence = verdictSentence(analysisKey, result);

  const pin = () => {
    dispatch(addPinnedItem({
      title,
      category: 'test',
      badge: `p ${formatP(result.p_value)} · ${result.significant ? 'H₀ rejetée' : 'H₀ non rejetée'}`,
      details: `${result.test} · statistique ${fmt(result.statistic, 4)} · ${sentence}`,
    }));
    setPinned(true);
    window.setTimeout(() => setPinned(false), 2000);
  };

  return (
    <div className="os-verdict-wrap">
      <header className={`os-verdict${result.significant ? ' is-significant' : ''}`}>
        <span className="os-verdict-mark" aria-hidden="true">{result.significant ? <Check /> : <Minus />}</span>
        <div>
          <h3>{title}</h3>
          <p>{sentence}</p>
        </div>
        <button type="button" className="ui-btn ui-focusable os-verdict-pin" onClick={pin}>
          {pinned ? <Check className="w-4 h-4" aria-hidden="true" /> : <Bookmark className="w-4 h-4" aria-hidden="true" />}
          {pinned ? 'Épinglé' : 'Épingler'}
        </button>
      </header>

      <dl className="os-kpis ui-num">
        <div><dt>Test</dt><dd className="is-text">{result.test}</dd>
          {result.normality_assumed != null && <small>{result.normality_assumed ? 'choisi pour vous' : 'choisi pour vous, sur les rangs'}</small>}</div>
        <div><dt>Statistique</dt><dd>{fmt(result.statistic)}</dd></div>
        <div><dt>Valeur p</dt><dd>{formatP(result.p_value)}</dd><small>net sous 0,05</small></div>
        <div>
          <dt className="is-symbol">{effectKey ? EFFECT_NAMES[effectKey] : 'Taille d’effet'}</dt><dd>{fmt(effectValue)}</dd>
          {level >= 0 && (
            <span className="os-kpi-gauge" aria-label={`Effet ${effectLabel}`}>
              {[1, 2, 3].map(step => <i key={step} className={level >= step ? 'is-on' : ''} />)}
            </span>
          )}
        </div>
      </dl>

      {result.groups && result.groups.length > 0 && <GroupMeans groups={result.groups} valueLabel={config.value_col} />}
    </div>
  );
}

/** Moyenne de chaque groupe, barre ± un écart-type, effectif à droite. */
function GroupMeans({ groups, valueLabel }: { groups: NonNullable<TestResult['groups']>; valueLabel?: string }) {
  const max = Math.max(...groups.map(g => g.mean + (g.std ?? 0)), 0) || 1;
  const pct = (value: number) => `${Math.max(0, Math.min(100, (value / max) * 100))}%`;
  const sorted = [...groups].sort((a, b) => a.mean - b.mean);

  return (
    <section className="os-groups">
      <h4>Moyenne de {valueLabel ?? 'la variable'} par groupe <span>± 1 écart-type</span></h4>
      <ul>
        {sorted.map(group => (
          <li key={group.group}>
            <span className="os-groups-name" title={group.group}>{group.group}</span>
            <span className="os-groups-track" aria-hidden="true">
              <span className="os-groups-bar" style={{ width: pct(group.mean) }} />
              {group.std != null && (
                <span className="os-groups-sd" style={{ left: pct(group.mean - group.std), width: `calc(${pct(group.mean + group.std)} - ${pct(group.mean - group.std)})` }} />
              )}
              <span className="os-groups-mean" style={{ left: pct(group.mean) }} />
            </span>
            <span className="os-groups-value ui-num">{fmt(group.mean, Math.abs(group.mean) < 10 ? 2 : 1)} <small>n = {group.n.toLocaleString('fr-FR')}</small></span>
          </li>
        ))}
      </ul>
    </section>
  );
}
