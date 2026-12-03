import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useListMarketplaceItemsQuery, useImportMarketplaceItemMutation } from '../store/api';
import { Search, Package, Upload, Star, Loader2, Network, Grid3X3, Zap } from 'lucide-react';
import {
  useToast,
  extractErrorMessage,
  SegmentedControl,
  SkeletonCard,
  EmptyState,
  ErrorState,
  SuccessState,
} from '../components/ui';
import { MarketplaceCard } from '../components/marketplace/MarketplaceCard';

type FilterMode = 'all' | 'featured' | 'template' | 'extension';

const FILTER_OPTIONS = [
  { value: 'all' as const, label: 'Tous' },
  { value: 'featured' as const, label: 'Vedettes', icon: <Star className="w-3 h-3" aria-hidden="true" /> },
  { value: 'template' as const, label: 'Templates', icon: <Grid3X3 className="w-3 h-3" aria-hidden="true" /> },
  { value: 'extension' as const, label: 'Extensions', icon: <Zap className="w-3 h-3" aria-hidden="true" /> },
];

export default function MarketplacePage() {
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState<FilterMode>('all');
  const [selectedItem, setSelectedItem] = useState<string | null>(null);
  const [importedName, setImportedName] = useState<string | null>(null);
  const toast = useToast();
  const navigate = useNavigate();

  const { data, isLoading, isError, error, refetch } = useListMarketplaceItemsQuery({
    featured: filter === 'featured' ? true : undefined,
    category: filter === 'template' || filter === 'extension' ? filter : undefined,
    search: search || undefined,
  });
  const [importItem, { isLoading: isImporting }] = useImportMarketplaceItemMutation();

  const items = data?.items ?? [];

  const handleImport = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = async (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (!file) return;
      try {
        const text = await file.text();
        const json = JSON.parse(text);
        await importItem(json).unwrap();
        const name = String(json.name ?? file.name);
        setImportedName(name);
        toast.success({ title: 'Import réussi', description: `« ${name} » ajouté au catalogue.` });
      } catch (err) {
        toast.error({ title: 'Import échoué', description: extractErrorMessage(err) });
      }
    };
    input.click();
  };

  return (
    <div className="space-y-4 animate-fade-in">
      {/* Barre unique d'outils et de filtrage */}
      <div className="flex flex-col lg:flex-row lg:items-center gap-2.5">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 ui-t-faint" aria-hidden="true" />
          <input
            type="text"
            placeholder="Filtrer les recettes ou extensions…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            aria-label="Filtrer les recettes ou extensions"
            className="ui-input w-full pl-8 pr-3"
          />
        </div>

        <SegmentedControl
          value={filter}
          options={FILTER_OPTIONS}
          onChange={setFilter}
          ariaLabel="Filtrer par catégorie"
        />

        <div className="flex items-center gap-2 shrink-0">
          <span className="ui-mono ui-t-muted ui-num">
            {items.length} élément{items.length > 1 ? 's' : ''}
          </span>
          <button
            type="button"
            onClick={handleImport}
            disabled={isImporting}
            className="ui-btn ui-btn-primary ui-focusable"
          >
            {isImporting ? <Loader2 className="w-3.5 h-3.5 animate-spin" aria-hidden="true" /> : <Upload className="w-3.5 h-3.5" aria-hidden="true" />}
            Importer (.json)
          </button>
          <button type="button" onClick={() => navigate('/canvas')} className="ui-btn ui-focusable">
            <Network className="w-3.5 h-3.5" aria-hidden="true" />
            Canvas
          </button>
        </div>
      </div>

      {importedName && (
        <SuccessState
          compact
          title={`Recette « ${importedName} » importée`}
          description="Elle est désormais disponible dans le catalogue local."
          action={
            <button type="button" onClick={() => setImportedName(null)} className="ui-btn ui-btn-ghost ui-focusable">
              Masquer
            </button>
          }
        />
      )}

      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {Array.from({ length: 6 }).map((_, idx) => (
            <SkeletonCard key={idx} lines={2} />
          ))}
        </div>
      ) : isError ? (
        <ErrorState
          title="Impossible de charger le catalogue"
          error={error}
          onRetry={refetch}
        />
      ) : items.length === 0 ? (
        <EmptyState
          icon={<Package />}
          title="Aucun élément trouvé"
          description={
            search
              ? `Aucune recette ne correspond à « ${search} ».`
              : 'Aucune recette ou extension disponible pour ce filtre.'
          }
          action={
            search ? (
              <button type="button" onClick={() => setSearch('')} className="ui-btn ui-focusable">
                Effacer la recherche
              </button>
            ) : undefined
          }
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {items.map((item) => (
            <MarketplaceCard
              key={item.id}
              item={item}
              isSelected={selectedItem === item.id}
              onSelect={() => setSelectedItem(selectedItem === item.id ? null : item.id)}
              navigate={navigate}
            />
          ))}
        </div>
      )}
    </div>
  );
}
