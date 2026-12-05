import { useGetDatasetQuery } from '../../store/api';
import { Dialog } from '../ui';
import ComputedVariableEditor from './ComputedVariableEditor';

interface Props {
  datasetId: string;
  onClose: () => void;
}

/** Fenêtre « Variable calculée », ouverte depuis l'en-tête du module Données. */
export default function ComputedVariableDialog({ datasetId, onClose }: Props) {
  const { data } = useGetDatasetQuery(datasetId);
  const columns = (data?.profile?.dictionary ?? []).map(col => col.nom_brut);

  return (
    <Dialog
      isOpen
      onClose={onClose}
      title="Variable calculée"
      description="Créez une variable à partir d’une expression, par exemple log(revenu_mensuel + 1)."
      width={640}
    >
      <ComputedVariableEditor datasetId={datasetId} columns={columns} onComputed={onClose} />
    </Dialog>
  );
}
