import { useGetInformationContractQuery, useSetInformationContractMutation } from '../../store/api';

interface Props {
  datasetId: string;
  column: string;
}

/**
 * Contrat d'information : la variable est-elle connue avant l'événement à
 * prédire, ou seulement après ? « Après » l'écarte de tout modèle ; sans
 * déclaration, OpenStats suggère et le dit dans le résultat.
 */
export default function TimingSelect({ datasetId, column }: Props) {
  const { data } = useGetInformationContractQuery({ id: datasetId });
  const [save, { isLoading }] = useSetInformationContractMutation();
  const declared = data?.declared ?? {};
  const value = declared[column] ?? '';

  const onChange = (next: string) => {
    const updated = { ...declared };
    if (next) updated[column] = next as 'avant' | 'apres';
    else delete updated[column];
    void save({ id: datasetId, declared: updated });
  };

  return (
    <select
      className="os-timing-select ui-focusable"
      value={value}
      disabled={isLoading}
      onChange={e => onChange(e.target.value)}
      title="Connue avant l'événement à prédire, ou seulement après ? « Après » l'écarte des modèles."
      aria-label={`Moment où ${column} est connue`}
    >
      <option value="">À préciser</option>
      <option value="avant">Oui</option>
      <option value="apres">Non, après coup</option>
    </select>
  );
}
