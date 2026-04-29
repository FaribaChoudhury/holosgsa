import matplotlib.pyplot as plt
from typing import Dict


class GSAPlotter:
    """Minimal plotter used as a fallback when advanced viz is unavailable."""

    def plot_sobol_indices(self, results: Dict) -> plt.Figure:
        params = results.get('parameter_names', [])
        first = [results['first_order'][p]['index'] for p in params]
        total = [results['total_order'][p]['index'] for p in params]

        fig, ax = plt.subplots(figsize=(10, 5))
        x = range(len(params))
        ax.bar([i - 0.2 for i in x], first, width=0.4, label='First-order')
        ax.bar([i + 0.2 for i in x], total, width=0.4, label='Total-order')
        ax.set_xticks(list(x))
        ax.set_xticklabels(params, rotation=45, ha='right')
        ax.set_ylim(0, 1)
        ax.legend()
        ax.set_title('Sobol Sensitivity Indices')
        fig.tight_layout()
        return fig

    def plot_parameter_ranking(self, results: Dict, method: str = 'sobol') -> plt.Figure:
        params = results.get('parameter_names', [])
        if method == 'sobol':
            scores = [results['total_order'][p]['index'] for p in params]
        else:
            return self.plot_sobol_indices(results)

        # Sort by score
        pairs = sorted(zip(params, scores), key=lambda t: t[1], reverse=True)
        labels = [p for p, _ in pairs]
        values = [s for _, s in pairs]

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.barh(labels, values)
        ax.set_xlim(0, 1)
        ax.invert_yaxis()
        ax.set_title('Parameter Ranking (Total-order)')
        fig.tight_layout()
        return fig



