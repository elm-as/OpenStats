const { shell } = require('electron');
const { pathToFileURL } = require('url');

/** Vrai si l'adresse est la page de l'application, quel que soit l'écran (#/...). */
function estLaPage(adresse, pageLocale) {
  try {
    const visee = new URL(adresse);
    visee.hash = '';
    visee.search = '';
    return visee.href.toLowerCase() === pathToFileURL(pageLocale).href.toLowerCase();
  } catch {
    return false;
  }
}

/**
 * Garde la fenêtre sur l'application. Un lien « / » mène à la racine du disque
 * en `file://` : la fenêtre restait alors bloquée sur une page d'erreur.
 */
function garderSurApplication(contenu, pageLocale) {
  contenu.on('will-navigate', (evenement, adresse) => {
    if (estLaPage(adresse, pageLocale)) return;
    evenement.preventDefault();
    if (/^https?:/i.test(adresse)) {
      shell.openExternal(adresse);
      return;
    }
    console.error('[OpenStats] Navigation refusée : ' + adresse);
    contenu.loadFile(pageLocale);
  });
}

module.exports = { garderSurApplication, estLaPage };
