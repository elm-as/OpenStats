import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { useDeleteDatasetMutation, useGetDatasetQuery, usePreviewDatasetQuery } from '../store/api';
import { useWorkspace } from '../components/shell/useWorkspace';
import { useStatus } from '../components/shell/StatusBar';
import { useToast } from '../components/ui/Toast';
import { extractErrorMessage } from '../components/ui/errorMessage';
import DatasetSessionList from '../components/dataset/DatasetSessionList';
import VariableDockList from '../components/dataset/VariableDockList';
import ColumnQuickSummary from '../components/dataset/ColumnQuickSummary';
import SpreadsheetWorkbench from '../components/dataset/SpreadsheetWorkbench';
import SpreadsheetSkeleton from '../components/dataset/SpreadsheetSkeleton';
import FileUpload from '../components/dataset/FileUpload';

/**
 * Poste de travail Données & Variables (direction Instrument de laboratoire).
 */
export default function Dashboard() {
  const navigate = useNavigate();
  const { datasets, active, activeId, isLoading, selectDataset } = useWorkspace();
  const [deleteDataset, { isLoading: isDeleting }] = useDeleteDatasetMutation();
  const [selectedColumn, setSelectedColumn] = useState<string | null>(null);
  const { setStatus } = useStatus();
  const toast = useToast();

  const { data: datasetDetail, isFetching: isDetailFetching } = useGetDatasetQuery(activeId!, {
    skip: !activeId,
  });

  const { data: quickPreview } = usePreviewDatasetQuery(
    { id: activeId!, n: 100, cleaned: true },
    { skip: !activeId || !selectedColumn },
  );

  useEffect(() => {
    setSelectedColumn(null);
  }, [activeId]);

  useEffect(() => {
    if (!active) {
      setStatus({ busy: false, message: 'Aucune session active', items: [] });
      return;
    }
    const colsCount = datasetDetail?.profile?.dictionary?.length ?? active.shape.columns;
    setStatus({
      busy: isDetailFetching,
      message: 'Tableur prêt',
      items: [
        { id: 'vars', label: `${colsCount} variables`, tone: 'accent' },
        ...(datasetDetail?.profile?.memory_usage_mb != null
          ? [{ id: 'ram', label: `${datasetDetail.profile.memory_usage_mb.toFixed(1)} Mo`, tone: 'neutral' as const }]
          : []),
      ],
    });
  }, [active, datasetDetail, isDetailFetching, setStatus]);

  const handleDelete = async (datasetId: string, datasetName: string) => {
    const confirmed = window.confirm(`Supprimer définitivement le dataset « ${datasetName} » ?`);
    if (!confirmed) return;
    try {
      await deleteDataset(datasetId).unwrap();
      toast.success({ title: 'Dataset supprimé', description: `« ${datasetName} » retiré de la session locale.` });
    } catch (error) {
      toast.error({ title: 'Suppression impossible', description: extractErrorMessage(error) });
    }
  };

  const dictionary = datasetDetail?.profile?.dictionary ?? [];
  const sheetName = datasetDetail?.profile?.selected_sheet;
  const memoryMb = datasetDetail?.profile?.memory_usage_mb;

  const selectedProfile = useMemo(
    () => (selectedColumn ? dictionary.find(c => c.nom_brut === selectedColumn) ?? null : null),
    [dictionary, selectedColumn],
  );

  const selectedSampleValues = useMemo(() => {
    if (!selectedColumn || !quickPreview?.data) return [];
    return quickPreview.data.map(row => row[selectedColumn]);
  }, [quickPreview, selectedColumn]);

  const columnsWithMissing = useMemo(
    () => dictionary.filter(col => (col.taux_nullite ?? 0) > 0).length,
    [dictionary],
  );

  return (
    <div className="h-full flex min-h-0 overflow-hidden">
      <aside
        className="hidden md:flex w-[268px] shrink-0 flex-col min-h-0"
        style={{ background: 'var(--ui-bg-sunken)', borderRight: '1px solid var(--ui-border)' }}
        aria-label="Inspecteur de session et variables"
      >
        <DatasetSessionList
          datasets={datasets}
          activeId={activeId}
          isLoading={isLoading}
          isDeleting={isDeleting}
          onSelect={selectDataset}
          onDelete={handleDelete}
        />

        {active && (
          <div className="flex-1 min-h-0 flex flex-col" style={{ borderTop: '1px solid var(--ui-border)' }}>
            <VariableDockList
              columns={dictionary}
              selectedColumn={selectedColumn}
              onSelectColumn={col => setSelectedColumn(col || null)}
            />
          </div>
        )}

        {selectedProfile && (
          <ColumnQuickSummary
            column={selectedProfile}
            sampleValues={selectedSampleValues}
            onClose={() => setSelectedColumn(null)}
          />
        )}
      </aside>

      <section className="flex-1 min-w-0 flex flex-col min-h-0 overflow-hidden" style={{ background: 'var(--ui-bg-app)' }}>
        {isLoading ? (
          <SpreadsheetSkeleton />
        ) : active ? (
          <>
            <div
              className="px-3 flex items-center justify-between gap-3 shrink-0"
              style={{
                height: 36,
                background: 'var(--ui-bg-app)',
                borderBottom: '1px solid var(--ui-border)',
              }}
            >
              <div className="flex items-center gap-3 min-w-0">
                <h1
                  className="font-semibold truncate"
                  style={{ fontSize: 'var(--ui-fs-base)', color: 'var(--ui-text)' }}
                  title={active.name}
                >
                  {active.name}
                </h1>
                <span className="ui-mono ui-num shrink-0" style={{ color: 'var(--ui-text-muted)' }}>
                  {active.shape.rows.toLocaleString('fr-FR')} lignes · {active.shape.columns} variables
                  {memoryMb != null ? ` · ${memoryMb.toFixed(1)} Mo` : ''}
                </span>
                {sheetName && (
                  <span className="ui-mono shrink-0" style={{ color: 'var(--ui-accent-text)' }}>
                    {sheetName}
                  </span>
                )}
              </div>

              {columnsWithMissing > 0 && (
                <Link
                  to={`/workflow/${encodeURIComponent(active.id)}/profile?dataset=${encodeURIComponent(active.id)}`}
                  className="ui-focusable inline-flex items-center gap-1.5 shrink-0 rounded-[var(--ui-radius-sm)] px-2 py-0.5 transition-colors hover:bg-[var(--ui-bg-raised)]"
                  style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-muted)' }}
                >
                  <span className="w-1.5 h-1.5 rounded-full shrink-0" style={{ background: 'var(--ui-warning)' }} />
                  <span className="ui-num">{columnsWithMissing} col. avec NA</span>
                  <ArrowRight className="w-3 h-3" />
                </Link>
              )}
            </div>

            <SpreadsheetWorkbench
              datasetId={active.id}
              dictionary={dictionary}
              selectedColumn={selectedColumn}
              onSelectColumn={col => setSelectedColumn(col || null)}
            />
          </>
        ) : (
          <div className="flex-1 overflow-y-auto ui-scroll p-6 flex flex-col">
            <div className="max-w-2xl w-full mx-auto my-auto">
              <FileUpload onUploaded={id => navigate(`/workflow/${id}/profile`)} />
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
