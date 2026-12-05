import { useMemo, useState } from 'react';
import { Search, HelpCircle } from 'lucide-react';
import {
  ANALYSES_DATA,
  ANALYSES_CATEGORIES,
  type AnalysisDoc,
} from '../docs/analysesData';
import { AnalysisDocDetail } from '../components/docs/AnalysisDocDetail';
import { EmptyState } from '../components/ui';
import ModuleFrame from '../components/shell/ModuleFrame';

/**
 * Guide des méthodes statistiques en deux panneaux :
 * liste filtrable à gauche et aperçu détaillé avec formules KaTeX à droite.
 */
export default function GuidePage() {
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [selectedId, setSelectedId] = useState<string>(ANALYSES_DATA[0]?.id ?? '');

  const filteredAnalyses = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    return ANALYSES_DATA.filter(item => {
      if (selectedCategory !== 'all' && item.category !== selectedCategory) return false;
      if (!query) return true;
      return (
        item.title.toLowerCase().includes(query)
        || item.summary.toLowerCase().includes(query)
        || item.useCase.toLowerCase().includes(query)
        || item.categoryLabel.toLowerCase().includes(query)
        || item.interpretationGuide.some(
          g => g.metric.toLowerCase().includes(query) || g.description?.toLowerCase().includes(query),
        )
      );
    });
  }, [selectedCategory, searchQuery]);

  const activeAnalysis: AnalysisDoc | null = useMemo(() => {
    if (filteredAnalyses.length === 0) return null;
    return filteredAnalyses.find(item => item.id === selectedId) ?? filteredAnalyses[0];
  }, [filteredAnalyses, selectedId]);

  return (
    <ModuleFrame title="Guide des méthodes">
      <div className="grid grid-cols-1 lg:grid-cols-[300px_minmax(0,1fr)] gap-6 items-start">
        <aside
          className="ui-panel overflow-hidden flex flex-col lg:sticky lg:top-0"
          style={{ maxHeight: 'calc(100vh - 124px)' }}
          aria-label="Liste des fiches méthodologiques"
        >
          <div
            className="p-2.5 space-y-2 shrink-0"
            style={{ borderBottom: '1px solid var(--ui-border)', background: 'var(--ui-bg-sunken)' }}
          >
            <div className="flex items-center justify-between gap-2">
              <h1 className="font-semibold ui-t" style={{ fontSize: 'var(--ui-fs-sm)' }}>
                Guide des méthodes
              </h1>
              <span className="ui-mono ui-num ui-t-faint">
                {filteredAnalyses.length}/{ANALYSES_DATA.length}
              </span>
            </div>

            <div className="relative">
              <Search
                className="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none"
                style={{ color: 'var(--ui-text-faint)' }}
              />
              <input
                type="text"
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                placeholder="Rechercher : Student, ANOVA, VIF, ARIMA, SHAP…"
                className="ui-input w-full"
                style={{ paddingLeft: 30, fontSize: 'var(--ui-fs-xs)' }}
                aria-label="Rechercher une fiche statistique"
              />
            </div>

            <select
              value={selectedCategory}
              onChange={e => setSelectedCategory(e.target.value)}
              className="ui-select w-full"
              style={{ fontSize: 'var(--ui-fs-xs)' }}
              aria-label="Filtrer par catégorie statistique"
            >
              {ANALYSES_CATEGORIES.map(cat => (
                <option key={cat.id} value={cat.id}>
                  {cat.label}
                </option>
              ))}
            </select>
          </div>

          <ul className="flex-1 overflow-y-auto ui-scroll p-1.5 space-y-0.5">
            {filteredAnalyses.map(item => {
              const isSelected = activeAnalysis?.id === item.id;
              return (
                <li key={item.id}>
                  <button
                    type="button"
                    onClick={() => setSelectedId(item.id)}
                    className="ui-focusable w-full text-left px-2.5 py-2 rounded-[var(--ui-radius-sm)] transition-colors"
                    style={{
                      background: isSelected ? 'var(--ui-bg-raised)' : 'transparent',
                      boxShadow: isSelected ? 'inset 2px 0 0 var(--ui-accent)' : undefined,
                    }}
                  >
                    <div
                      className="truncate"
                      style={{
                        fontSize: 'var(--ui-fs-sm)',
                        fontWeight: isSelected ? 600 : 500,
                        color: isSelected ? 'var(--ui-text)' : 'var(--ui-text-secondary)',
                      }}
                    >
                      {item.title}
                    </div>
                    <div
                      className="truncate mt-0.5"
                      style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-faint)' }}
                    >
                      {item.categoryLabel}
                    </div>
                  </button>
                </li>
              );
            })}

            {filteredAnalyses.length === 0 && (
              <li className="py-6 px-3 text-center" style={{ fontSize: 'var(--ui-fs-xs)', color: 'var(--ui-text-faint)' }}>
                Aucune fiche trouvée
              </li>
            )}
          </ul>
        </aside>

        <section className="min-w-0">
          {activeAnalysis ? (
            <AnalysisDocDetail analysis={activeAnalysis} />
          ) : (
            <EmptyState
              icon={<HelpCircle />}
              title="Aucune fiche ne correspond à votre recherche"
              description="Essayez un autre terme comme « Student », « régression », « ARIMA » ou « VIF »."
              action={
                <button
                  type="button"
                  onClick={() => { setSearchQuery(''); setSelectedCategory('all'); }}
                  className="ui-btn ui-focusable"
                >
                  Réinitialiser les filtres
                </button>
              }
            />
          )}
        </section>
      </div>
    </ModuleFrame>
  );
}
