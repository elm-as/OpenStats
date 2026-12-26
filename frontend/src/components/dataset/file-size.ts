/** Taille lisible d'un fichier : « 2 Ko », « 4,3 Mo ». Un petit fichier n'affiche jamais « 0,0 Mo ». */
export function formatFileSize(bytes: number): string {
  const ko = bytes / 1024;
  if (ko < 1000) return `${Math.max(1, Math.round(ko)).toLocaleString('fr-FR')} Ko`;
  const mo = ko / 1024;
  return `${mo.toLocaleString('fr-FR', { maximumFractionDigits: mo < 10 ? 1 : 0 })} Mo`;
}
