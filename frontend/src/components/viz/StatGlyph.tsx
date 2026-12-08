import { GLYPH_SHAPES, type GlyphName } from './statGlyphShapes';

interface Props {
  name: GlyphName;
  className?: string;
}

/** Pictogramme statistique décoratif ; sa couleur vient de `color` du parent. */
export function StatGlyph({ name, className }: Props) {
  const Shape = GLYPH_SHAPES[name];
  return (
    <svg className={className} viewBox="0 0 64 40" aria-hidden="true" focusable="false">
      <Shape />
    </svg>
  );
}

export type { GlyphName };
