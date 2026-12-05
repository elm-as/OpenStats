import { Link } from 'react-router-dom';
import { Home, AlertCircle } from 'lucide-react';
import ModuleFrame from '../components/shell/ModuleFrame';

export default function NotFound() {
  return (
    <ModuleFrame title="Page introuvable">
      <div className="flex flex-col items-center justify-center py-20">
        <div className="ui-panel px-8 py-7 text-center max-w-sm space-y-4">
          <div className="flex items-center justify-center gap-2" style={{ color: 'var(--ui-danger)' }}>
            <AlertCircle className="w-5 h-5" aria-hidden="true" />
            <h1 className="font-bold ui-t ui-num" style={{ fontSize: 'var(--ui-fs-xl)' }}>
              404
            </h1>
          </div>
          <p className="ui-t-muted" style={{ fontSize: 'var(--ui-fs-xs)' }}>
            Cette page n’existe pas dans l’espace de travail.
          </p>
          <div className="flex items-center justify-center gap-2">
            <Link to="/" className="ui-btn ui-btn-primary ui-focusable inline-flex items-center gap-2">
              <Home className="w-3.5 h-3.5" aria-hidden="true" />
              Retour aux données
            </Link>
            <Link to="/guide" className="ui-btn ui-focusable">
              Guide
            </Link>
          </div>
        </div>
      </div>
    </ModuleFrame>
  );
}
