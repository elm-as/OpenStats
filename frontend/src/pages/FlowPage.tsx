import { lazy, Suspense } from 'react';
import { Loader2, Network, LayoutTemplate } from 'lucide-react';
import { useLocation, useSearchParams } from 'react-router-dom';
import ModuleFrame, { type ModuleTab } from '../components/shell/ModuleFrame';
import TemplatesPage from './TemplatesPage';

const CanvasFlow = lazy(() => import('../components/canvas/CanvasFlow'));

function FlowFallback() {
  return (
    <div className="flex items-center justify-center h-full ui-t-muted gap-2">
      <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
      <span>Chargement de l’éditeur…</span>
    </div>
  );
}

/**
 * Module Flux : l'éditeur de pipeline visuel et ses gabarits réutilisables.
 * Les gabarits s'ouvrent dans l'éditeur.
 */
export default function FlowPage() {
  const { pathname } = useLocation();
  const [params] = useSearchParams();
  const dataset = params.get('dataset');
  const suffix = dataset ? `?dataset=${encodeURIComponent(dataset)}` : '';
  const isTemplates = pathname.startsWith('/flow/gabarits');

  const tabs: ModuleTab[] = [
    { key: 'editor', label: 'Éditeur', icon: <Network aria-hidden="true" />, to: `/flow${suffix}` },
    { key: 'templates', label: 'Gabarits', icon: <LayoutTemplate aria-hidden="true" />, to: `/flow/gabarits${suffix}` },
  ];

  return (
    <ModuleFrame
      title="Flux"
      tabs={tabs}
      activeTab={isTemplates ? 'templates' : 'editor'}
      layout={isTemplates ? 'scroll' : 'fill'}
    >
      {isTemplates ? (
        <TemplatesPage />
      ) : (
        <Suspense fallback={<FlowFallback />}>
          <CanvasFlow />
        </Suspense>
      )}
    </ModuleFrame>
  );
}
