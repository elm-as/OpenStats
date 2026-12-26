import { Link, Navigate, useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { AuthCard } from '../components/auth/AuthCard';
import { setAuthToken } from '../lib/apiBase';
import { isLoggedIn } from '../lib/saas';

/** Page /connexion, pour les liens directs : la même carte que la fenêtre d'inscription. */
export default function ConnexionPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [params] = useSearchParams();
  const retour = (location.state as { from?: string } | null)?.from || '/';

  if (isLoggedIn()) return <Navigate to={retour} replace />;

  return (
    <main className="os-auth-page">
      <AuthCard
        etapeInitiale={params.get('mode') === 'inscription' ? 'inscription' : 'connexion'}
        onSession={token => {
          setAuthToken(token);
          navigate(retour, { replace: true });
        }}
      />
      <Link to="/" className="os-auth-visite ui-focusable">Continuer sans compte</Link>
    </main>
  );
}
