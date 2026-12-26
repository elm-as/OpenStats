import { Link } from 'react-router-dom';
import { Database, LayoutTemplate } from 'lucide-react';

interface Props {
  onAddDataset: () => void;
}

const STEPS = [
  'Ajoutez vos données',
  'Ajoutez une analyse, puis reliez les deux blocs',
  'Appuyez sur Exécuter',
];

/** Plan vide : dit par où commencer, au lieu de laisser une grille muette. */
export function CanvasEmptyState({ onAddDataset }: Props) {
  return (
    <div className="os-flux-vide">
      <div className="os-flux-vide-carte">
        <h2>Construisez votre analyse, bloc par bloc</h2>
        <ol>
          {STEPS.map(step => <li key={step}>{step}</li>)}
        </ol>
        <div className="os-flux-vide-actions">
          <button type="button" className="ui-btn ui-btn-primary ui-focusable" onClick={onAddDataset}>
            <Database size={14} aria-hidden="true" /> Ajouter mes données
          </button>
          <Link to="/flow/gabarits" className="ui-btn ui-focusable">
            <LayoutTemplate size={14} aria-hidden="true" /> Voir les gabarits tout prêts
          </Link>
        </div>
      </div>
    </div>
  );
}
