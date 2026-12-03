import type { ReactNode } from 'react';

export interface KbdProps {
  /** Combinaison lisible, ex. « Ctrl K » ou « Alt+Maj+4 ». */
  children: ReactNode;
}

/** Raccourci clavier affiché en police à chasse fixe. */
export function Kbd({ children }: KbdProps) {
  return <kbd className="ui-kbd">{children}</kbd>;
}
