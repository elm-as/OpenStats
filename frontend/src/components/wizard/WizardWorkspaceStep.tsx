import type { ComponentProps, Dispatch, SetStateAction } from 'react';
import type { AnalysisCapability, DataCapabilities } from '../../types';
import { AnalysisWorkspace, WorkspaceEmpty } from './workspace/AnalysisWorkspace';
import { RolePicker } from './workspace/RolePicker';
import { ModelingSettings } from './workspace/ModelingSettings';
import { StationarityBadge } from './HypothesisResultsView';
import { WizardResultsStep } from './WizardResultsStep';

/** Méthodes qui embarquent leur propre interface de réglage : pas de colonne de gauche. */
export const SELF_CONFIGURED = new Set([
  'chart_builder', 'transforms', 'pca', 'ca', 'mca', 'simulation', 'scenarios', 'user_extension',
]);

type ResultProps = ComponentProps<typeof WizardResultsStep>;

interface Props extends Omit<ResultProps, 'capabilities'> {
  capabilities: DataCapabilities;
  setConfigValues: Dispatch<SetStateAction<Record<string, string>>>;
  selectedModels: string[];
  setSelectedModels: Dispatch<SetStateAction<string[]>>;
  candidateTargets: { column: string }[];
  allColumns: string[];
  excludedSet: Set<string>;
  pipelineDetection?: any;
  hasResult: boolean;
  onRun: () => void;
}

/** Premier réglage obligatoire encore vide, pour guider l'utilisateur. */
function missingField(analysis: AnalysisCapability, values: Record<string, string>): string | null {
  if (analysis.key.startsWith('modeling_') && !values.target_column) return 'la variable à prédire';
  const requis = (analysis.config_fields ?? []).filter(f => !f.optional);
  const vide = requis.find(f => !values[f.key]);
  if (vide) return vide.label.toLowerCase();
  // Un choix multiple obligatoire compare des variables entre elles : il en faut au moins deux.
  const seul = requis.find(f => f.type === 'multiselect' && values[f.key].split(',').filter(Boolean).length < 2);
  return seul ? `une deuxième variable (${seul.label.toLowerCase()})` : null;
}

/**
 * Atelier d'une analyse : réglages et résultat sur le même écran.
 * Changer une variable puis « Relancer » met le résultat à jour sur place.
 */
export function WizardWorkspaceStep(props: Props) {
  const { selectedAnalysis: analysis, configValues } = props;
  const selfConfigured = SELF_CONFIGURED.has(analysis.key);
  const isModeling = analysis.key.startsWith('modeling_');
  const fields = analysis.config_fields ?? [];
  const hasSettings = !selfConfigured && (fields.length > 0 || isModeling);
  const missing = missingField(analysis, configValues);
  const stationarity = props.pipelineDetection?.profile?.stationarity_summary;

  const settings = hasSettings ? (
    <>
      {isModeling ? (
        <ModelingSettings
          analysis={analysis}
          capabilities={props.capabilities}
          candidateTargets={props.candidateTargets}
          allColumns={props.allColumns}
          excludedSet={props.excludedSet}
          values={configValues}
          onChange={props.setConfigValues}
          selectedModels={props.selectedModels}
          onModelsChange={props.setSelectedModels}
        />
      ) : (
        <RolePicker fields={fields} values={configValues} capabilities={props.capabilities} onChange={props.setConfigValues} />
      )}
      {analysis.key.startsWith('timeseries') && stationarity && stationarity !== 'unknown' && (
        <StationarityBadge
          summary={stationarity}
          orders={props.pipelineDetection.profile.integration_orders ?? {}}
          cointegrationLikely={props.pipelineDetection.profile.cointegration_likely ?? false}
          configCol={configValues.value_col ?? configValues.value_cols?.split(',')[0]}
        />
      )}
    </>
  ) : undefined;

  const showEmpty = hasSettings && !props.hasResult && !props.isLoading && !props.error;

  return (
    <AnalysisWorkspace
      analysis={analysis}
      onBack={props.onReset}
      settings={settings}
      hasResult={props.hasResult}
      run={hasSettings ? {
        label: props.hasResult ? 'Relancer' : 'Exécuter',
        disabled: missing !== null,
        busy: props.isLoading,
        onRun: props.onRun,
      } : undefined}
    >
      {showEmpty ? (
        <WorkspaceEmpty
          analysis={analysis}
          title={missing ? `Il manque : ${missing}` : 'Prêt à lancer'}
          hint={missing ? 'Cliquez les variables dans la colonne de gauche.' : 'Exécutez l’analyse : le résultat s’affichera ici.'}
        />
      ) : (
        <WizardResultsStep {...props} />
      )}
    </AnalysisWorkspace>
  );
}
