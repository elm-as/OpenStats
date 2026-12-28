import type { Edge } from '@xyflow/react';

/**
 * Complète un lien venu d'un gabarit ou d'une sauvegarde.
 *
 * - Ports : les blocs exposent des ports nommés (« in », « out ») ; sans eux,
 *   certains liens ne se rattachent pas.
 * - Identifiant : sans lui, tous les liens se dessinent au même endroit et en
 *   supprimer un les supprime tous.
 */
export function completerLien(edge: Edge): Edge {
  const sourceHandle = edge.sourceHandle ?? 'out';
  const targetHandle = edge.targetHandle ?? 'in';
  return {
    ...edge,
    id: edge.id ?? `lien-${edge.source}-${sourceHandle}-${edge.target}-${targetHandle}`,
    sourceHandle,
    targetHandle,
  };
}
