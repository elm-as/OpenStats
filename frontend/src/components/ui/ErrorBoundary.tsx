import { Component } from 'react';
import type { ErrorInfo, ReactNode } from 'react';
import { AlertTriangle, RefreshCw, Home } from 'lucide-react';
import { retourAccueil } from '../../lib/accueil';

interface Props {
  children: ReactNode;
  /** Rendu de secours personnalisé recevant l'erreur et la fonction reset(). */
  fallback?: (err: Error, reset: () => void) => ReactNode;
  /** Callback optionnel de journalisation. */
  onError?: (err: Error, info: ErrorInfo) => void;
  /** L'erreur s'efface quand cette valeur change (par exemple en changeant de page). */
  resetKey?: string;
}

interface State {
  error: Error | null;
}

/**
 * Barrière d'erreur applicative : isole les plantages de rendu dans une surface
 * instrumentale claire sans écran blanc.
 */
export default class ErrorBoundary extends Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    // eslint-disable-next-line no-console
    console.error('[ErrorBoundary]', error, info);
    this.props.onError?.(error, info);
  }

  componentDidUpdate(avant: Props) {
    if (this.state.error && avant.resetKey !== this.props.resetKey) this.reset();
  }

  reset = () => this.setState({ error: null });

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;

    if (this.props.fallback) {
      return this.props.fallback(error, this.reset);
    }

    return (
      <div
        role="alert"
        aria-live="assertive"
        className="container-app py-12 flex flex-col items-center justify-center min-h-[60vh]"
      >
        <div
          className="ui-panel-raised p-6 max-w-lg w-full text-center animate-fade-in-up"
          style={{ borderLeft: '2px solid var(--ui-danger)' }}
        >
          <div
            className="mx-auto mb-3 inline-flex items-center justify-center w-10 h-10 rounded-[var(--ui-radius-sm)]"
            style={{ background: 'var(--ui-danger-soft)' }}
          >
            <AlertTriangle className="w-5 h-5" style={{ color: 'var(--ui-danger)' }} aria-hidden="true" />
          </div>
          <h2 className="font-semibold ui-t mb-1.5" style={{ fontSize: 'var(--ui-fs-md)' }}>
            Une erreur d’affichage est survenue
          </h2>
          <p className="ui-t-muted mb-4 break-words" style={{ fontSize: 'var(--ui-fs-sm)' }}>
            {error.message || 'Une erreur inattendue est survenue dans cette section.'}
          </p>
          {import.meta.env.DEV && error.stack && (
            <details className="text-left mb-4">
              <summary className="ui-t-muted cursor-pointer hover:text-[var(--ui-text)]" style={{ fontSize: 'var(--ui-fs-xs)' }}>
                Détails techniques
              </summary>
              <pre
                className="ui-mono ui-t-muted whitespace-pre-wrap mt-2 max-h-48 overflow-auto p-2.5 rounded-[var(--ui-radius-sm)]"
                style={{ background: 'var(--ui-bg-sunken)', border: '1px solid var(--ui-border)' }}
              >
                {error.stack}
              </pre>
            </details>
          )}
          <div className="flex items-center justify-center gap-2 flex-wrap">
            <button type="button" onClick={this.reset} className="ui-btn ui-btn-primary ui-focusable">
              <RefreshCw className="w-3.5 h-3.5" aria-hidden="true" />
              Réessayer
            </button>
            <button type="button" onClick={retourAccueil} className="ui-btn ui-focusable">
              <Home className="w-3.5 h-3.5" aria-hidden="true" />
              Accueil
            </button>
          </div>
        </div>
      </div>
    );
  }
}
