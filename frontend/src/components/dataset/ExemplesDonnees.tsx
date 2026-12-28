import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Building2, LineChart, Users, Loader2 } from 'lucide-react';
import { apiFetch, getAuthToken } from '../../lib/apiBase';
import { SAAS_MODE } from '../../lib/saas';
import { useAppDispatch } from '../../hooks';
import { baseApi } from '../../store/baseApi';
import { setCurrentDataset } from '../../store/slices/datasetSlice';

const EXEMPLES = [
  { cle: 'clients', icone: Users, titre: 'Clients d’une banque', texte: 'Comparer, expliquer et prédire le départ des clients.' },
  { cle: 'series', icone: LineChart, titre: 'Ventes quotidiennes', texte: 'Stationnarité, cointégration et prévision sur 4 ans.' },
  { cle: 'panel', icone: Building2, titre: 'Agences suivies par mois', texte: 'Données de panel et effet d’un lancement.' },
] as const;

/** Exemple choisi par un visiteur : il s'ouvre une fois le compte créé. */
const CLE_ATTENTE = 'openstats:exemple-en-attente';

/** Trois jeux fictifs pour essayer OpenStats sans fichier à soi. */
export default function ExemplesDonnees() {
  const navigate = useNavigate();
  const dispatch = useAppDispatch();
  const [enCours, setEnCours] = useState<string | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);

  const ouvrir = async (cle: string) => {
    setErreur(null);
    if (SAAS_MODE && !getAuthToken()) localStorage.setItem(CLE_ATTENTE, cle);
    setEnCours(cle);
    try {
      const rep = await apiFetch(`/exemples/${cle}`, { method: 'POST' });
      if (rep.status === 401) return; // la fenêtre d'inscription est ouverte
      const data = await rep.json().catch(() => ({}));
      if (!rep.ok) {
        setErreur(data.error || 'Impossible d’ouvrir cet exemple.');
        return;
      }
      localStorage.removeItem(CLE_ATTENTE);
      // Appel hors RTK Query : sans ceci, la liste des jeux reste celle d'avant.
      dispatch(baseApi.util.invalidateTags(['Dataset']));
      dispatch(setCurrentDataset(data.dataset_id));
      navigate(`/data/dictionnaire?dataset=${encodeURIComponent(data.dataset_id)}&nouveau=1`);
    } catch {
      setErreur('OpenStats ne répond pas. Vérifiez la connexion, puis réessayez.');
    } finally {
      setEnCours(null);
    }
  };

  // Retour après inscription : on ouvre l'exemple demandé avant.
  useEffect(() => {
    const attente = localStorage.getItem(CLE_ATTENTE);
    if (attente && (!SAAS_MODE || getAuthToken())) void ouvrir(attente);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <section className="os-exemples" aria-labelledby="os-exemples-titre">
      <h3 id="os-exemples-titre" className="os-exemples-titre">Pas de fichier sous la main ? Essayez un exemple</h3>
      <div className="os-exemples-grille">
        {EXEMPLES.map(({ cle, icone: Icone, titre, texte }) => (
          <button key={cle} type="button" className="os-exemple ui-focusable" disabled={enCours !== null}
            onClick={() => void ouvrir(cle)}>
            <span className="os-exemple-icone">
              {enCours === cle ? <Loader2 className="animate-spin" aria-hidden="true" /> : <Icone aria-hidden="true" />}
            </span>
            <span className="os-exemple-titre">{titre}</span>
            <span className="os-exemple-texte">{texte}</span>
          </button>
        ))}
      </div>
      {erreur && <p role="alert" className="os-exemples-erreur">{erreur}</p>}
      <p className="os-exemples-note">Données fictives, fabriquées pour OpenStats.</p>
    </section>
  );
}
