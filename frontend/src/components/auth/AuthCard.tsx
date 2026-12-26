import { useState, type FormEvent } from 'react';
import { BarChart3, Check, Eye, EyeOff, FileCode, Lock } from 'lucide-react';
import { Button } from '../ui/Button';
import { Field, Input } from '../ui/Field';
import { resolveApiV1Url } from '../../lib/apiBase';
import logoOpenStats from '../../assets/logo/openstats-64.png';
import './auth.css';

const SITE_URL = (import.meta.env.VITE_SITE_URL ?? '').replace(/\/+$/, '');

export type EtapeCompte = 'inscription' | 'connexion' | 'code-email' | 'code-saisie';

async function appeler(chemin: string, corps: object): Promise<{ ok: boolean; data: any }> {
  try {
    const res = await fetch(resolveApiV1Url(chemin), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(corps),
    });
    const data = await res.json().catch(() => ({}));
    if (res.status === 429) return { ok: false, data: { error: 'Trop de tentatives. Réessayez dans quelques minutes.' } };
    return { ok: res.ok, data };
  } catch {
    return { ok: false, data: { error: 'Serveur injoignable. Vérifiez votre connexion internet.' } };
  }
}

const ATOUTS = [
  { icone: BarChart3, texte: 'Gratuit pour commencer : 2 projets, sans carte bancaire.' },
  { icone: FileCode, texte: 'Rapports et scripts Python ou R qui refont vos résultats.' },
  { icone: Lock, texte: 'Vos projets ne sont visibles que par vous.' },
];

interface Props {
  etapeInitiale?: EtapeCompte;
  /** Phrase au-dessus du formulaire, par exemple ce que l'on allait faire. */
  accroche?: string;
  onSession: (token: string) => void;
}

/** Carte d'accès au service en ligne : présentation à gauche, formulaire à droite. */
export function AuthCard({ etapeInitiale = 'inscription', accroche, onSession }: Props) {
  const [etape, setEtape] = useState<EtapeCompte>(etapeInitiale);
  const [email, setEmail] = useState('');
  const [motDePasse, setMotDePasse] = useState('');
  const [visible, setVisible] = useState(false);
  const [code, setCode] = useState('');
  const [erreur, setErreur] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);
  const [envoi, setEnvoi] = useState(false);

  const aller = (suivante: EtapeCompte) => {
    setEtape(suivante);
    setErreur(null);
    setInfo(null);
  };

  const soumettre = async (e: FormEvent) => {
    e.preventDefault();
    setErreur(null);
    setEnvoi(true);
    try {
      if (etape === 'connexion' || etape === 'inscription') {
        const chemin = etape === 'connexion' ? '/auth/login' : '/auth/register';
        const { ok, data } = await appeler(chemin, { email, password: motDePasse });
        if (ok && data.token) onSession(data.token);
        else setErreur(data.error || 'Une erreur est survenue.');
      } else if (etape === 'code-email') {
        const { ok, data } = await appeler('/auth/code/request', { email });
        if (ok) {
          aller('code-saisie');
          setInfo(`Si un compte existe pour ${email}, un code à 6 chiffres vient d'y être envoyé. Il est valable 10 minutes.`);
        } else setErreur(data.error || 'Une erreur est survenue.');
      } else {
        const { ok, data } = await appeler('/auth/code/verify', { email, code: code.trim() });
        if (ok && data.token) onSession(data.token);
        else setErreur(data.error || 'Code invalide ou expiré.');
      }
    } finally {
      setEnvoi(false);
    }
  };

  const titre = {
    inscription: 'Créer votre compte gratuit',
    connexion: 'Bon retour parmi nous',
    'code-email': 'Recevoir un code par e-mail',
    'code-saisie': 'Entrer le code reçu',
  }[etape];
  const bouton = {
    inscription: 'Créer mon compte',
    connexion: 'Se connecter',
    'code-email': 'Envoyer le code',
    'code-saisie': 'Valider le code',
  }[etape];
  const avecOnglets = etape === 'inscription' || etape === 'connexion';

  return (
    <div className="os-auth">
      <aside className="os-auth-vitrine" aria-hidden="true">
        <div className="os-auth-marque">
          <img src={logoOpenStats} alt="" width={28} height={28} />
          <span>OpenStats</span>
        </div>
        <p className="os-auth-slogan">Vos analyses statistiques, prêtes en quelques minutes.</p>
        <ul className="os-auth-atouts">
          {ATOUTS.map(({ icone: Icone, texte }) => (
            <li key={texte}>
              <span className="os-auth-puce"><Icone /></span>
              <span>{texte}</span>
            </li>
          ))}
        </ul>
        <svg className="os-auth-courbe" viewBox="0 0 320 90" preserveAspectRatio="none">
          <path d="M0 70 C 40 62, 60 30, 100 38 S 160 78, 200 50 S 270 10, 320 22" />
          <path className="os-auth-courbe-2" d="M0 82 C 50 80, 90 60, 130 64 S 210 86, 250 70 S 300 52, 320 56" />
        </svg>
      </aside>

      <form className="os-auth-formulaire" onSubmit={soumettre} noValidate>
        {avecOnglets && (
          <div className="os-auth-onglets" role="tablist" aria-label="Compte">
            <button type="button" role="tab" aria-selected={etape === 'inscription'}
              className={etape === 'inscription' ? 'is-actif' : ''} onClick={() => aller('inscription')}>
              Créer un compte
            </button>
            <button type="button" role="tab" aria-selected={etape === 'connexion'}
              className={etape === 'connexion' ? 'is-actif' : ''} onClick={() => aller('connexion')}>
              Se connecter
            </button>
          </div>
        )}

        <div className="os-auth-entete">
          <h2>{titre}</h2>
          {accroche && etape === 'inscription' && <p>{accroche}</p>}
          {info && <p role="status">{info}</p>}
        </div>

        {etape !== 'code-saisie' && (
          <Field label="Adresse e-mail">
            {ids => (
              <Input {...ids} type="email" autoComplete="email" required autoFocus
                placeholder="vous@exemple.com" value={email} onChange={e => setEmail(e.target.value)} />
            )}
          </Field>
        )}

        {avecOnglets && (
          <Field label="Mot de passe" hint={etape === 'inscription' ? 'Au moins 8 caractères.' : undefined}>
            {ids => (
              <span className="os-auth-secret">
                <Input {...ids} type={visible ? 'text' : 'password'} required minLength={etape === 'inscription' ? 8 : undefined}
                  autoComplete={etape === 'inscription' ? 'new-password' : 'current-password'}
                  value={motDePasse} onChange={e => setMotDePasse(e.target.value)} />
                <button type="button" className="ui-focusable" onClick={() => setVisible(v => !v)}
                  aria-label={visible ? 'Masquer le mot de passe' : 'Afficher le mot de passe'} aria-pressed={visible}>
                  {visible ? <EyeOff aria-hidden="true" /> : <Eye aria-hidden="true" />}
                </button>
              </span>
            )}
          </Field>
        )}

        {etape === 'code-saisie' && (
          <Field label="Code à 6 chiffres">
            {ids => (
              <Input {...ids} inputMode="numeric" autoComplete="one-time-code" maxLength={6} required autoFocus
                pattern="[0-9]{6}" className="os-auth-code" value={code}
                onChange={e => setCode(e.target.value.replace(/\D/g, ''))} />
            )}
          </Field>
        )}

        {erreur && <p role="alert" className="os-auth-erreur">{erreur}</p>}

        <Button type="submit" fullWidth disabled={envoi}>
          {envoi ? 'Un instant…' : bouton}
        </Button>

        {etape === 'inscription' && (
          <ul className="os-auth-inclus">
            <li><Check aria-hidden="true" /> Formule Découverte, sans engagement</li>
            <li><Check aria-hidden="true" /> Passez à Étudiant ou Pro quand vous voulez</li>
          </ul>
        )}

        <div className="os-auth-liens">
          {etape === 'connexion' && (
            <button type="button" onClick={() => aller('code-email')}>Mot de passe oublié ? Recevoir un code</button>
          )}
          {etape === 'code-saisie' && (
            <button type="button" onClick={() => aller('code-email')}>Je n'ai rien reçu, renvoyer un code</button>
          )}
          {!avecOnglets && (
            <button type="button" onClick={() => aller('connexion')}>Retour à la connexion</button>
          )}
          {SITE_URL && (
            <a href={`${SITE_URL}/confidentialite`} target="_blank" rel="noreferrer">Confidentialité</a>
          )}
        </div>
      </form>
    </div>
  );
}
