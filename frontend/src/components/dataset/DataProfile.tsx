import { useState } from 'react';
import { Pencil, Check, X, FileSpreadsheet, Loader2 } from 'lucide-react';
import type { DatasetProfile, ColumnProfile } from '../../types';
import { useUpdateColumnTypeMutation, useSwitchDatasetSheetMutation } from '../../store/api';
import VariableTypeGlyph, { getVariableTypeMeta } from './VariableTypeGlyph';
import ColumnMiniHistogram from './ColumnMiniHistogram';
import TimingSelect from './TimingSelect';

interface Props {
  profile: DatasetProfile;
  datasetId?: string;
}

const STAT_TYPES = ['continu', 'discret', 'temporel', 'catégoriel_nominal', 'binaire', 'identifiant'] as const;

function formatBound(value: unknown): string {
  const num = Number(value);
  if (!Number.isFinite(num)) return '—';
  if (Math.abs(num) >= 1000) return num.toLocaleString('fr-FR', { maximumFractionDigits: 1 });
  return num.toLocaleString('fr-FR', { maximumFractionDigits: 2 });
}

function getNullityColor(rate: number): string {
  if (rate >= 0.1) return 'var(--ui-danger)';
  if (rate > 0) return 'var(--ui-warning)';
  return 'var(--ui-success)';
}

/** « Canal Prefere » n'apporte rien à côté de canal_prefere : on n'affiche que les vrais libellés. */
function sameName(label: string, raw: string): boolean {
  const norm = (text: string) => text.toLowerCase().replace(/[_\s-]+/g, ' ').trim();
  return norm(label) === norm(raw);
}

function NullityBar({ rate }: { rate: number }) {
  const clamped = Math.max(0, Math.min(1, rate || 0));
  const pct = (clamped * 100).toFixed(1);
  const color = getNullityColor(clamped);
  const fillWidth = clamped > 0 ? Math.max(6, Math.round(clamped * 100)) : 0;

  return (
    <div className="inline-flex items-center justify-end gap-2">
      <div
        role="progressbar"
        aria-valuenow={Math.round(clamped * 100)}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label={`${pct} % de valeurs manquantes`}
        className="overflow-hidden rounded-full shrink-0"
        style={{ width: 48, height: 4, background: 'var(--ui-bg-raised)' }}
      >
        <div
          style={{
            width: `${fillWidth}%`,
            height: '100%',
            background: color,
          }}
        />
      </div>
      <span className="ui-mono ui-num w-11 text-right" style={{ color: clamped > 0 ? color : 'var(--ui-text-muted)' }}>
        {pct} %
      </span>
    </div>
  );
}

/**
 * Dictionnaire des variables & profilage statistique.
 * Affiche le glyphe d'échelle, une barre fine de nullité et une sparkline SVG par colonne.
 */
export default function DataProfile({ profile, datasetId }: Props) {
  const [editingCol, setEditingCol] = useState<string | null>(null);
  const [selectedType, setSelectedType] = useState('');
  const [updateColumnType, { isLoading: isUpdating }] = useUpdateColumnTypeMutation();
  const [switchSheet, { isLoading: isSwitchingSheet }] = useSwitchDatasetSheetMutation();
  const [sheetErrorMessage, setSheetErrorMessage] = useState<string | null>(null);

  const handleEdit = (col: ColumnProfile) => {
    setEditingCol(col.nom_brut);
    setSelectedType(col.type_statistique);
  };

  const handleCancel = () => {
    setEditingCol(null);
    setSelectedType('');
  };

  const handleConfirm = async (colName: string) => {
    if (!datasetId) return;
    try {
      await updateColumnType({ id: datasetId, column: colName, new_type: selectedType }).unwrap();
    } catch {
      /* le type affiché reste inchangé en cas d'échec réseau */
    }
    setEditingCol(null);
    setSelectedType('');
  };

  const handleSheetChange = async (sheetName: string) => {
    if (!datasetId || sheetName === profile.selected_sheet || isSwitchingSheet) return;
    setSheetErrorMessage(null);
    try {
      await switchSheet({ datasetId, sheetName }).unwrap();
    } catch (err: unknown) {
      const msg = (err as { data?: { error?: string } })?.data?.error;
      setSheetErrorMessage(msg || 'Erreur lors du changement de feuille.');
    }
  };

  return (
    <div className="space-y-3 pb-6 animate-fade-in">
      {profile.excel_sheets && profile.excel_sheets.length > 0 && (
        <section
          className="ui-panel px-4 py-3 space-y-2.5"
          style={{ borderLeft: '2px solid var(--ui-accent)' }}
        >
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-semibold" style={{ fontSize: 'var(--ui-fs-sm)', color: 'var(--ui-text)' }}>
              <FileSpreadsheet className="w-4 h-4" style={{ color: 'var(--ui-accent)' }} />
              <span>Feuilles du classeur Excel</span>
            </div>
            {isSwitchingSheet && (
              <span className="inline-flex items-center gap-1.5" style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-accent-text)' }}>
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                Chargement de la feuille…
              </span>
            )}
          </div>

          <div className="flex flex-wrap gap-1.5">
            {profile.excel_sheets.map(sheet => {
              const isSelected = sheet === profile.selected_sheet;
              return (
                <button
                  key={sheet}
                  type="button"
                  disabled={isSwitchingSheet}
                  onClick={() => handleSheetChange(sheet)}
                  className={`ui-btn ui-focusable ${isSelected ? 'ui-btn-primary' : ''}`}
                >
                  <FileSpreadsheet className="w-3.5 h-3.5" />
                  <span>{sheet}</span>
                </button>
              );
            })}
          </div>

          {sheetErrorMessage && (
            <p className="ui-t-danger" style={{ fontSize: 'var(--ui-fs-xs)' }}>
              {sheetErrorMessage}
            </p>
          )}
        </section>
      )}

      <div className="ui-panel overflow-hidden">
        <div
          tabIndex={0}
          role="region"
          aria-label="Dictionnaire des variables et profil statistique"
          className="overflow-x-auto ui-scroll ui-focusable"
        >
          <table className="ui-table w-full">
            <thead>
              <tr>
                <th>Variable</th>
                <th>Type statistique</th>
                <th>Unité</th>
                {datasetId && <th title="Connue avant l'événement à prédire, ou seulement après">Connue</th>}
                <th className="ui-th-num">Manquants</th>
                <th className="ui-th-num">Cardinalité</th>
                <th className="ui-th-num">Distribution</th>
              </tr>
            </thead>
            <tbody>
              {profile.dictionary.map((col: ColumnProfile) => {
                const meta = getVariableTypeMeta(col.type_statistique);
                const hasBounds = col.stats.min != null && col.stats.max != null;

                return (
                  <tr key={col.nom_brut} className="group">
                    <td className="py-2">
                      <div className="ui-mono font-medium" style={{ color: 'var(--ui-text)' }}>
                        {col.nom_brut}
                      </div>
                      {col.nom_lisible && !sameName(col.nom_lisible, col.nom_brut) && (
                        <div style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-faint)' }}>
                          {col.nom_lisible}
                        </div>
                      )}
                    </td>

                    <td className="py-2">
                      {editingCol === col.nom_brut ? (
                        <div className="flex items-center gap-1.5">
                          <select
                            value={selectedType}
                            onChange={e => setSelectedType(e.target.value)}
                            className="ui-select"
                            style={{ width: 156, height: 26 }}
                            disabled={isUpdating}
                            aria-label={`Type de ${col.nom_brut}`}
                          >
                            {STAT_TYPES.map(t => (
                              <option key={t} value={t}>
                                {getVariableTypeMeta(t).shortLabel}
                              </option>
                            ))}
                          </select>
                          <button
                            type="button"
                            onClick={() => handleConfirm(col.nom_brut)}
                            disabled={isUpdating}
                            className="ui-btn ui-btn-ghost ui-focusable"
                            style={{ width: 26, height: 26, padding: 0, color: 'var(--ui-success)' }}
                            title="Valider le type"
                            aria-label="Valider le type"
                          >
                            <Check className="w-3.5 h-3.5" />
                          </button>
                          <button
                            type="button"
                            onClick={handleCancel}
                            className="ui-btn ui-btn-ghost ui-focusable"
                            style={{ width: 26, height: 26, padding: 0 }}
                            title="Annuler"
                            aria-label="Annuler la modification"
                          >
                            <X className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      ) : (
                        <div className="flex items-center gap-2">
                          <VariableTypeGlyph statType={col.type_statistique} size={13} />
                          <span style={{ fontSize: 'var(--ui-fs-sm)', color: 'var(--ui-text-secondary)' }}>
                            {meta.shortLabel}
                          </span>
                          {datasetId && (
                            <button
                              type="button"
                              onClick={() => handleEdit(col)}
                              className="ui-btn ui-btn-ghost ui-focusable opacity-0 group-hover:opacity-100 focus-visible:opacity-100"
                              style={{ width: 24, height: 24, padding: 0 }}
                              title={`Modifier le type de ${col.nom_brut}`}
                              aria-label={`Modifier le type de ${col.nom_brut}`}
                            >
                              <Pencil className="w-3 h-3" />
                            </button>
                          )}
                        </div>
                      )}
                    </td>

                    <td className="py-2">
                      {col.unite_mesure ? (
                        <span className="ui-mono" style={{ color: 'var(--ui-text-secondary)' }}>
                          {col.unite_mesure}
                        </span>
                      ) : (
                        <span style={{ color: 'var(--ui-text-faint)' }}>—</span>
                      )}
                    </td>
                    {datasetId && (
                      <td className="py-2">
                        <TimingSelect datasetId={datasetId} column={col.nom_brut} />
                      </td>
                    )}

                    <td className="py-2 ui-td-num">
                      {col.taux_nullite > 0
                        ? <NullityBar rate={col.taux_nullite} />
                        : <span style={{ color: 'var(--ui-text-faint)' }}>—</span>}
                    </td>

                    <td className="py-2 ui-td-num">
                      <span style={{ color: 'var(--ui-text)' }}>
                        {col.cardinalite.toLocaleString('fr-FR')}
                      </span>
                    </td>

                    <td className="py-2 ui-td-num">
                      <div className="inline-flex items-center justify-end gap-2.5">
                        {hasBounds && (
                          <span className="ui-mono ui-num" style={{ color: 'var(--ui-text-faint)' }}>
                            {formatBound(col.stats.min)}
                          </span>
                        )}
                        <div style={{ width: 64 }} className="shrink-0">
                          <ColumnMiniHistogram profile={col} values={[]} height={20} />
                        </div>
                        {hasBounds && (
                          <span className="ui-mono ui-num" style={{ color: 'var(--ui-text-secondary)' }}>
                            {formatBound(col.stats.max)}
                          </span>
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
