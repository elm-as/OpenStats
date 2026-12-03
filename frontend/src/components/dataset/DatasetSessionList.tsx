import { Link } from 'react-router-dom';
import { Upload, Trash2 } from 'lucide-react';
import type { DatasetSummary } from '../../types';

export interface DatasetSessionListProps {
  datasets: DatasetSummary[];
  activeId: string | null;
  isLoading: boolean;
  isDeleting: boolean;
  onSelect: (id: string) => void;
  onDelete: (id: string, name: string) => Promise<void>;
}

/**
 * Liste des jeux de données chargés en session dans le volet gauche.
 * Met en relief le jeu actif par palier de surface sans bordure superflue.
 */
export default function DatasetSessionList(props: DatasetSessionListProps) {
  return (
    <div className="flex flex-col max-h-[38%] shrink-0">
      <div
        className="px-3 flex items-center justify-between shrink-0"
        style={{ height: 34, borderBottom: '1px solid var(--ui-border)' }}
      >
        <div className="flex items-center gap-2 min-w-0">
          <span className="ui-label">Jeux de données</span>
          <span className="ui-mono ui-num" style={{ color: 'var(--ui-text-faint)' }}>
            {props.datasets.length}
          </span>
        </div>

        <Link
          to="/workflow"
          className="ui-focusable inline-flex items-center gap-1 rounded-[var(--ui-radius-sm)] px-1.5 py-0.5 transition-colors hover:bg-[var(--ui-bg-raised)]"
          style={{
            fontSize: 'var(--ui-fs-xs)',
            fontWeight: 500,
            color: 'var(--ui-accent-text)',
          }}
        >
          <Upload className="w-3 h-3" />
          <span>Importer</span>
        </Link>
      </div>

      <ul className="overflow-y-auto ui-scroll p-1.5 space-y-0.5">
        {props.isLoading && (
          <li className="px-2 py-2 space-y-1.5" aria-label="Chargement de la liste des jeux">
            <div className="ui-skeleton h-6 w-full" />
            <div className="ui-skeleton h-6 w-4/5" />
          </li>
        )}

        {!props.isLoading && props.datasets.length === 0 && (
          <li className="px-2 py-4 text-center" style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-faint)' }}>
            Aucun jeu en session
          </li>
        )}

        {props.datasets.map(ds => {
          const isCurrent = ds.id === props.activeId;
          return (
            <li key={ds.id} className="group flex items-center gap-1">
              <button
                type="button"
                onClick={() => props.onSelect(ds.id)}
                className="ui-focusable flex-1 min-w-0 flex items-center gap-2 px-2 rounded-[var(--ui-radius-sm)] text-left transition-colors"
                style={{
                  height: 30,
                  background: isCurrent ? 'var(--ui-bg-panel)' : 'transparent',
                  color: isCurrent ? 'var(--ui-text)' : 'var(--ui-text-secondary)',
                  boxShadow: isCurrent ? 'inset 2px 0 0 var(--ui-accent)' : undefined,
                }}
              >
                <span
                  className="flex-1 min-w-0 truncate"
                  style={{ fontSize: 'var(--ui-fs-sm)', fontWeight: isCurrent ? 600 : 400 }}
                  title={ds.name}
                >
                  {ds.name}
                </span>
                <span className="ui-mono ui-num shrink-0" style={{ color: 'var(--ui-text-faint)' }}>
                  {ds.shape.rows.toLocaleString('fr-FR')}×{ds.shape.columns}
                </span>
              </button>

              <button
                type="button"
                onClick={() => props.onDelete(ds.id, ds.name)}
                disabled={props.isDeleting}
                className="opacity-0 group-hover:opacity-100 focus-visible:opacity-100 p-1 rounded-[var(--ui-radius-sm)] ui-t-faint hover:text-[var(--ui-danger)] transition-opacity ui-focusable"
                title={`Supprimer ${ds.name}`}
                aria-label={`Supprimer ${ds.name}`}
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
