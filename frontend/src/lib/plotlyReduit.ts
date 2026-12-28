/**
 * Plotly réduit aux graphiques d'OpenStats.
 *
 * Le paquet complet pèse près de 5 Mo : il embarque les cartes, la 3D et la
 * finance, que l'application n'affiche jamais. `vite.config.ts` redirige
 * `plotly.js/dist/plotly` vers ce fichier. Pour un nouveau type de graphique,
 * l'ajouter ici (`scatter` fait partie du noyau).
 */
import Plotly from 'plotly.js/lib/core';
import bar from 'plotly.js/lib/bar';
import box from 'plotly.js/lib/box';
import heatmap from 'plotly.js/lib/heatmap';
import histogram from 'plotly.js/lib/histogram';
import pie from 'plotly.js/lib/pie';
import scatterpolar from 'plotly.js/lib/scatterpolar';
import violin from 'plotly.js/lib/violin';

Plotly.register([bar, box, heatmap, histogram, pie, scatterpolar, violin]);

export default Plotly;
