/**
 * Recharge l'application sur son accueil.
 *
 * Dans la version bureau, la page est un fichier (`file://`) : l'adresse « / »
 * y désigne la racine du disque, pas l'accueil.
 */
export function retourAccueil(): void {
  if (window.location.protocol === 'file:') {
    window.location.hash = '#/';
    window.location.reload();
    return;
  }
  window.location.assign('/');
}
