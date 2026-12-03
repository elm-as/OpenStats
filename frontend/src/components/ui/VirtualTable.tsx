import { useRef, type CSSProperties, type ReactNode } from 'react';
import { useVirtualRows } from './useVirtualRows';

export interface VirtualColumn<Row> {
  id: string;
  header: ReactNode;
  /** Largeur en px ; la dernière colonne sans largeur prend l'espace restant. */
  width?: number;
  align?: 'start' | 'end';
  /** Chiffres tabulaires alignés à droite. */
  isNumeric?: boolean;
  renderCell: (row: Row, rowIndex: number) => ReactNode;
}

export interface VirtualTableProps<Row> {
  rows: readonly Row[];
  columns: readonly VirtualColumn<Row>[];
  getRowKey: (row: Row, rowIndex: number) => string;
  ariaLabel: string;
  /** Hauteur de ligne en px ; par défaut celle de la densité compacte. */
  rowHeight?: number;
  /** Colonne d'indices de ligne (1, 2, 3…) façon tableur. */
  showRowNumbers?: boolean;
  selectedRowIndex?: number | null;
  onRowClick?: (row: Row, rowIndex: number) => void;
  emptyState?: ReactNode;
}

const DEFAULT_ROW_HEIGHT = 30;
const ROW_NUMBER_WIDTH = 56;

function buildGridTemplate<Row>(columns: readonly VirtualColumn<Row>[], showRowNumbers: boolean) {
  const tracks = columns.map(column => (column.width ? `${column.width}px` : 'minmax(120px, 1fr)'));
  return (showRowNumbers ? [`${ROW_NUMBER_WIDTH}px`, ...tracks] : tracks).join(' ');
}

/**
 * Tableau de données virtualisé : seules les lignes visibles sont dans le DOM,
 * ce qui garde le défilement fluide sur des centaines de milliers d'observations.
 */
export function VirtualTable<Row>({
  rows,
  columns,
  getRowKey,
  ariaLabel,
  rowHeight = DEFAULT_ROW_HEIGHT,
  showRowNumbers = false,
  selectedRowIndex = null,
  onRowClick,
  emptyState,
}: VirtualTableProps<Row>) {
  const scrollRef = useRef<HTMLDivElement>(null);
  const windowed = useVirtualRows(scrollRef, rows.length, rowHeight);
  const gridTemplateColumns = buildGridTemplate(columns, showRowNumbers);
  const rowStyle: CSSProperties = { gridTemplateColumns, height: rowHeight };

  return (
    <div
      ref={scrollRef}
      role="grid"
      aria-label={ariaLabel}
      aria-rowcount={rows.length + 1}
      aria-colcount={columns.length + (showRowNumbers ? 1 : 0)}
      className="ui-vtable ui-scroll"
    >
      <div role="row" aria-rowindex={1} className="ui-vtable-row ui-vtable-head" style={rowStyle}>
        {showRowNumbers && <span role="columnheader" className="ui-vtable-cell is-rownum">#</span>}
        {columns.map(column => (
          <span
            key={column.id}
            role="columnheader"
            className={`ui-vtable-cell${column.isNumeric || column.align === 'end' ? ' is-end' : ''}`}
          >
            {column.header}
          </span>
        ))}
      </div>

      {rows.length === 0 && emptyState}

      <div style={{ height: windowed.totalHeight, position: 'relative' }}>
        <div style={{ transform: `translateY(${windowed.offsetTop}px)` }}>
          {rows.slice(windowed.startIndex, windowed.endIndex).map((row, offset) => {
            const rowIndex = windowed.startIndex + offset;
            const isSelected = rowIndex === selectedRowIndex;
            return (
              <div
                key={getRowKey(row, rowIndex)}
                role="row"
                aria-rowindex={rowIndex + 2}
                aria-selected={isSelected || undefined}
                className={`ui-vtable-row${isSelected ? ' is-selected' : ''}${onRowClick ? ' is-clickable' : ''}`}
                style={rowStyle}
                onClick={onRowClick ? () => onRowClick(row, rowIndex) : undefined}
              >
                {showRowNumbers && <span role="rowheader" className="ui-vtable-cell is-rownum">{rowIndex + 1}</span>}
                {columns.map(column => (
                  <span
                    key={column.id}
                    role="gridcell"
                    className={`ui-vtable-cell${column.isNumeric ? ' is-numeric' : ''}${column.align === 'end' ? ' is-end' : ''}`}
                  >
                    {column.renderCell(row, rowIndex)}
                  </span>
                ))}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
