import { useEffect, useRef, useState } from 'react';
import { useSelector } from 'react-redux';
import { NodeProps, Node } from '@xyflow/react';
import { Database, Upload, Link, Server, Loader2, CheckCircle2, XCircle, FileText } from 'lucide-react';
import type { RootState } from '../../../store';
import { useListDatasetsQuery, useUploadDatasetMutation } from '../../../store/api';
import { CanvasNodeData, NodeShell, NodeLabel, NodeSelect, NodeInput, useNodeUpdate } from './_shared';

const ALLOWED_EXT = '.csv,.xlsx,.xls,.sav,.zsav,.dta,.json,.jsonl,.parquet,.tsv';
const EXT_LABELS = 'CSV, XLSX, XLS, JSON, JSONL, Parquet, TSV';

export function DatasetNode({ id, data }: NodeProps<Node<CanvasNodeData>>) {
  const handleChange = useNodeUpdate(id, data);
  const { data: result } = useListDatasetsQuery();
  const datasets = result?.datasets ?? [];
  const [uploadDataset, { isLoading: isUploading }] = useUploadDatasetMutation();

  const fileInputRef = useRef<HTMLInputElement>(null);

  const [uploadStatus, setUploadStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle');
  const [uploadError, setUploadError] = useState('');
  const [previewFileName, setPreviewFileName] = useState('');
  const [urlInput, setUrlInput] = useState((data.file as string) || '');

  const importMode = (data.importMode as string) || 'existing';

  // Un bloc neuf part du jeu déjà ouvert : c'est presque toujours celui qu'on veut.
  const openedId = useSelector((state: RootState) => state.dataset.currentDatasetId);
  const opened = datasets.find(d => d.id === openedId);
  const isNew = data.file === undefined && importMode === 'existing';
  useEffect(() => {
    if (!isNew || !opened || !data.onChange) return;
    data.onChange(id, 'file', opened.id);
    data.onChange(id, 'fileName', opened.name);
  }, [isNew, opened, data, id]);

  const handleModeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setUploadStatus('idle');
    setUploadError('');
    setPreviewFileName('');
    handleChange(e);
  };

  const handleFileClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileSelected = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const ext = '.' + file.name.split('.').pop()?.toLowerCase();
    if (!ALLOWED_EXT.split(',').includes(ext)) {
      setUploadStatus('error');
      setUploadError(`Format non reconnu : ${ext}. Formats acceptés : ${EXT_LABELS}`);
      return;
    }

    setPreviewFileName(file.name);
    setUploadStatus('uploading');
    setUploadError('');

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('name', file.name);

      const response = await uploadDataset(formData).unwrap();

      if (data.onChange) {
        data.onChange(id, 'importMode', 'existing');
        data.onChange(id, 'file', response.dataset_id);
        data.onChange(id, 'fileName', file.name);
      }

      setUploadStatus('success');
      setTimeout(() => setUploadStatus('idle'), 3000);
    } catch (err: any) {
      const message = err?.data?.error || err?.message || 'L’envoi du fichier a échoué. Réessayez.';
      setUploadStatus('error');
      setUploadError(message);
    } finally {
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleDatasetSelect = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const selectedId = e.target.value;
    const selectedDs = datasets.find((d: any) => d.id === selectedId);
    if (data.onChange) {
      data.onChange(id, 'file', selectedId);
      if (selectedDs?.name) {
        data.onChange(id, 'fileName', selectedDs.name);
      }
    }
  };

  const handleUrlFetch = () => {
    if (!urlInput.trim()) return;
    if (data.onChange) {
      data.onChange(id, 'importMode', 'url');
      data.onChange(id, 'file', urlInput.trim());
      data.onChange(id, 'fileName', urlInput.trim().split('/').pop() || 'dataset.csv');
    }
  };

  return (
    <NodeShell id={id} data={data} color="#10b981" icon={Database} title="Source de données" hasInput={false}>
      <div>
        <NodeLabel>D’où viennent les données ?</NodeLabel>
        <NodeSelect name="importMode" value={importMode} onChange={handleModeChange}>
          <option value="existing">Un jeu déjà importé</option>
          <option value="csv">Un fichier de mon appareil</option>
          <option value="url">Une adresse web</option>
          <option value="sql">Une base PostgreSQL</option>
        </NodeSelect>
      </div>

      {importMode === 'existing' && (
        <div>
          <NodeLabel>Jeu de données</NodeLabel>
          {datasets.length === 0 ? (
            <div className="text-xs text-surface-500 bg-black/20 rounded-lg p-3 text-center border border-white/[0.04]">
              Aucun jeu importé. Choisissez « Un fichier de mon appareil » au-dessus.
            </div>
          ) : (
            // La liste ne lit sa valeur qu'au montage : la clé la remonte quand le jeu ouvert est présélectionné.
            <NodeSelect key={isNew ? 'neuf' : 'choisi'} name="file" value={(data.file as string) || ''} onChange={handleDatasetSelect}>
              <option value="">Choisir un jeu de données</option>
              {datasets.map((ds: any) => (
                <option key={ds.id} value={ds.id}>{ds.name}</option>
              ))}
            </NodeSelect>
          )}
        </div>
      )}

      {importMode === 'csv' && (
        <div className="space-y-2">
          <input
            ref={fileInputRef}
            type="file"
            accept={ALLOWED_EXT}
            onChange={handleFileSelected}
            className="hidden"
          />
          <button
            type="button"
            onClick={handleFileClick}
            disabled={isUploading}
            className={`w-full py-3 rounded-xl border border-dashed transition-all flex flex-col items-center gap-2 ${
              uploadStatus === 'success'
                ? 'border-emerald-500/40 bg-emerald-500/[0.04]'
                : uploadStatus === 'error'
                ? 'border-red-500/40 bg-red-500/[0.04]'
                : 'border-white/[0.08] bg-white/[0.02] hover:border-accent-500/30 hover:bg-accent-500/[0.04] cursor-pointer'
            }`}
          >
            {uploadStatus === 'uploading' ? (
              <div className="flex flex-col items-center gap-1.5 py-1">
                <Loader2 size={22} className="text-accent-400 animate-spin" />
                <span className="text-xs text-accent-300 font-medium">Envoi du fichier...</span>
                <span className="text-xs text-surface-500 truncate max-w-[180px]">{previewFileName}</span>
              </div>
            ) : uploadStatus === 'success' ? (
              <div className="flex flex-col items-center gap-1 py-1">
                <CheckCircle2 size={22} className="text-emerald-400" />
                <span className="text-xs text-emerald-300 font-medium">Fichier importé</span>
                <span className="text-xs text-surface-500 truncate max-w-[180px]">{previewFileName}</span>
              </div>
            ) : uploadStatus === 'error' ? (
              <div className="flex flex-col items-center gap-1 py-1 w-full px-2">
                <XCircle size={22} className="text-red-400" />
                <span className="text-xs text-red-300 font-medium">L’import a échoué</span>
                <span className="text-xs text-red-400/70 text-center leading-tight">{uploadError}</span>
              </div>
            ) : (
              <div className="flex flex-col items-center gap-1.5 py-1">
                <div className="w-10 h-10 rounded-full bg-accent-500/10 flex items-center justify-center">
                  <Upload size={18} className="text-accent-400" />
                </div>
                <span className="text-[12px] text-surface-300 font-medium">Cliquer pour parcourir</span>
                <span className="text-xs text-surface-600">{EXT_LABELS}</span>
              </div>
            )}
          </button>
        </div>
      )}

      {importMode === 'url' && (
        <div className="space-y-2">
          <NodeLabel>Adresse du fichier</NodeLabel>
          <div className="flex gap-1.5">
            <input
              type="text"
              value={urlInput}
              onChange={(e) => setUrlInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleUrlFetch()}
              placeholder="https://example.com/data.csv"
              className="flex-1 px-3 py-2 rounded-lg bg-black/30 border border-white/[0.08] text-surface-100 text-[12px] font-medium placeholder:text-surface-600 focus:outline-none focus:border-accent-500/50 focus:ring-1 focus:ring-accent-500/20 transition-colors"
            />
            <button
              type="button"
              onClick={handleUrlFetch}
              className="px-3 py-2 rounded-lg bg-accent-500/10 hover:bg-accent-500/20 border border-accent-500/20 text-accent-300 text-xs font-semibold transition-colors shrink-0"
            >
              Ok
            </button>
          </div>
          <p className="text-xs text-surface-600 leading-relaxed">
            Collez l’adresse directe d’un fichier CSV, XLSX, JSON ou Parquet ouvert à tous.
          </p>
        </div>
      )}

      {importMode === 'sql' && (
        <div className="space-y-2">
          <NodeLabel>Chaîne de connexion</NodeLabel>
          <NodeInput
            name="file"
            placeholder="postgresql://user:password@host:5432/dbname"
            value={(data.file as string) || ''}
            onChange={handleChange}
          />
          <div className="grid grid-cols-2 gap-2">
            <NodeInput
              name="sqlTable"
              placeholder="Nom de la table"
              value={(data.sqlTable as string) || ''}
              onChange={handleChange}
            />
            <NodeInput
              name="sqlQuery"
              placeholder="Requête SQL (facultatif)"
              value={(data.sqlQuery as string) || ''}
              onChange={handleChange}
            />
          </div>
          <p className="text-xs text-surface-600 leading-relaxed">
            OpenStats lit la table indiquée, ou le résultat de la requête.
          </p>
        </div>
      )}

      {importMode !== 'existing' && importMode !== 'csv' && (
        <div className="mt-2 pt-2 border-t border-white/[0.06]">
          <button
            type="button"
            onClick={() => {
              if (data.onChange) {
                data.onChange(id, 'importMode', 'existing');
              }
            }}
            className="w-full py-1.5 rounded-lg bg-white/[0.03] hover:bg-white/[0.06] text-surface-400 hover:text-surface-200 text-xs font-medium transition-colors flex items-center justify-center gap-1.5"
          >
            <Database size={12} />
            Revenir à un jeu déjà importé
          </button>
        </div>
      )}
    </NodeShell>
  );
}
