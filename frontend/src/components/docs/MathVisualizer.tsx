import React from 'react';
import 'katex/dist/katex.min.css';
import { InlineMath, BlockMath } from 'react-katex';

/** Symbole mathématique inline rendu via KaTeX, adapté aux thèmes clair et sombre. */
export const MathSymbol: React.FC<{ symbol: string; className?: string }> = ({
  symbol,
  className = '',
}) => (
  <span className={`inline-flex items-baseline ui-t-accent ${className}`}>
    <InlineMath math={symbol} />
  </span>
);

/** Bloc d'équation KaTeX sobre (instrument de laboratoire) avec légende des termes. */
export const FormulaCard: React.FC<{
  title: string;
  formulaTex: string;
  variables?: { symbol: string; label: string }[];
  note?: string;
}> = ({ title, formulaTex, variables, note }) => {
  return (
    <div
      className="rounded-[var(--ui-radius)] overflow-hidden"
      style={{
        background: 'var(--ui-bg-sunken)',
        border: '1px solid var(--ui-border)',
      }}
    >
      <div
        className="px-4 py-2 flex items-center justify-between gap-2"
        style={{ borderBottom: '1px solid var(--ui-border)' }}
      >
        <h4 className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-xs)' }}>
          {title}
        </h4>
        <span className="ui-mono ui-t-faint">Équation</span>
      </div>

      <div
        className="py-5 px-4 flex items-center justify-center overflow-x-auto ui-scroll"
        style={{ background: 'var(--ui-bg-panel)', color: 'var(--ui-text)' }}
      >
        <div className="text-[15px]">
          <BlockMath math={formulaTex} />
        </div>
      </div>

      {variables && variables.length > 0 && (
        <div className="px-4 py-3 space-y-2" style={{ borderTop: '1px solid var(--ui-border)' }}>
          <p className="ui-label">Légende des termes</p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-x-4 gap-y-1.5">
            {variables.map((v, i) => (
              <div key={i} className="flex items-baseline gap-2.5">
                <span className="min-w-[28px] text-right shrink-0" style={{ color: 'var(--ui-accent-text)' }}>
                  <InlineMath math={v.symbol} />
                </span>
                <span style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-secondary)', lineHeight: 1.45 }}>
                  {v.label}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {note && (
        <div
          className="px-4 py-2.5"
          style={{
            borderTop: '1px solid var(--ui-border)',
            fontSize: 'var(--ui-fs-xs)',
            color: 'var(--ui-text-muted)',
            lineHeight: 1.5,
          }}
        >
          <strong className="ui-t">Remarque :</strong> {note}
        </div>
      )}
    </div>
  );
};
