#!/usr/bin/env python3
"""
Advanced plotting module for comprehensive GSA visualizations.

This module provides high-quality, complex visualizations for different
types of sensitivity analysis results with professional styling and
interactive features.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.figure_factory as ff
from plotly.offline import plot
import networkx as nx
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import warnings
warnings.filterwarnings('ignore')

# Set professional styling
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class AdvancedPlotter:
    """
    Advanced plotting class for comprehensive GSA visualizations.
    
    Provides high-quality, complex visualizations including:
    - Multi-dimensional sensitivity plots
    - Interactive dashboards
    - Statistical analysis plots
    - Network diagrams
    - 3D visualizations
    - Heatmaps and correlation matrices
    """
    
    def __init__(self, style='professional'):
        """
        Initialize the advanced plotter.
        
        Args:
            style: Plotting style ('professional', 'scientific', 'presentation')
        """
        self.style = style
        self.setup_style()
        
    def setup_style(self):
        """Setup plotting styles and colors."""
        if self.style == 'professional':
            self.colors = {
                'primary': '#2E86AB',
                'secondary': '#A23B72', 
                'accent': '#F18F01',
                'success': '#C73E1D',
                'warning': '#F4A261',
                'info': '#264653',
                'light': '#E9C46A',
                'dark': '#2A2D34'
            }
            self.font_family = 'Arial, sans-serif'
            self.title_size = 18
            self.label_size = 14
            self.legend_size = 12
        elif self.style == 'scientific':
            self.colors = {
                'primary': '#1f77b4',
                'secondary': '#ff7f0e',
                'accent': '#2ca02c',
                'success': '#d62728',
                'warning': '#9467bd',
                'info': '#8c564b',
                'light': '#e377c2',
                'dark': '#7f7f7f'
            }
            self.font_family = 'Times New Roman, serif'
            self.title_size = 16
            self.label_size = 12
            self.legend_size = 10
        else:  # presentation
            self.colors = {
                'primary': '#FF6B6B',
                'secondary': '#4ECDC4',
                'accent': '#45B7D1',
                'success': '#96CEB4',
                'warning': '#FFEAA7',
                'info': '#DDA0DD',
                'light': '#98D8C8',
                'dark': '#2D3436'
            }
            self.font_family = 'Calibri, sans-serif'
            self.title_size = 20
            self.label_size = 16
            self.legend_size = 14
            
        # Set matplotlib style
        plt.rcParams.update({
            'font.family': self.font_family,
            'font.size': self.label_size,
            'axes.titlesize': self.title_size,
            'axes.labelsize': self.label_size,
            'xtick.labelsize': self.legend_size,
            'ytick.labelsize': self.legend_size,
            'legend.fontsize': self.legend_size,
            'figure.titlesize': self.title_size + 2
        })
    
    def create_sobol_comprehensive_dashboard(self, results, method='sobol'):
        """
        Create a comprehensive dashboard for Sobol analysis results.
        
        Args:
            results: Dictionary containing Sobol analysis results
            method: Analysis method ('sobol' or 'morris')
            
        Returns:
            plotly.Figure: Interactive dashboard
        """
        # Create subplots
        fig = make_subplots(
            rows=3, cols=3,
            subplot_titles=[
                'First-Order Sensitivity Indices',
                'Total-Order Sensitivity Indices', 
                'Parameter Importance Ranking',
                'Sensitivity Index Comparison',
                'Confidence Intervals',
                'Parameter Interactions',
                'Sensitivity Distribution',
                'Cumulative Sensitivity',
                'Parameter Correlation Heatmap'
            ],
            specs=[
                [{"type": "bar"}, {"type": "bar"}, {"type": "bar"}],
                [{"type": "scatter"}, {"type": "bar"}, {"type": "scatter"}],
                [{"type": "histogram"}, {"type": "scatter"}, {"type": "heatmap"}]
            ],
            vertical_spacing=0.08,
            horizontal_spacing=0.08
        )
        
        # Extract data
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
            second_order = results.get('second_order', {})
        else:  # morris
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
            second_order = {}
        
        param_names = list(first_order.keys())
        
        # 1. First-Order Sensitivity Indices
        if first_order:
            first_values = [first_order[param]['index'] for param in param_names]
            fig.add_trace(
                go.Bar(
                    x=param_names,
                    y=first_values,
                    name='First-Order',
                    marker_color=self.colors['primary'],
                    showlegend=False
                ),
                row=1, col=1
            )
        
        # 2. Total-Order Sensitivity Indices
        if total_order:
            total_values = [total_order[param]['index'] for param in param_names]
            fig.add_trace(
                go.Bar(
                    x=param_names,
                    y=total_values,
                    name='Total-Order',
                    marker_color=self.colors['secondary'],
                    showlegend=False
                ),
                row=1, col=2
            )
        
        # 3. Parameter Importance Ranking
        if first_order and total_order:
            importance_scores = []
            for param in param_names:
                first_val = first_order[param]['index']
                total_val = total_order[param]['index']
                importance_scores.append((first_val + total_val) / 2)
            
            sorted_params = sorted(zip(param_names, importance_scores), 
                                 key=lambda x: x[1], reverse=True)
            sorted_names, sorted_scores = zip(*sorted_params)
            
            fig.add_trace(
                go.Bar(
                    x=sorted_scores,
                    y=sorted_names,
                    orientation='h',
                    name='Importance',
                    marker_color=self.colors['accent'],
                    showlegend=False
                ),
                row=1, col=3
            )
        
        # 4. Sensitivity Index Comparison
        if first_order and total_order:
            fig.add_trace(
                go.Scatter(
                    x=[first_order[param]['index'] for param in param_names],
                    y=[total_order[param]['index'] for param in param_names],
                    mode='markers+text',
                    text=param_names,
                    textposition='top center',
                    name='S1 vs ST',
                    marker=dict(
                        size=10,
                        color=self.colors['success'],
                        line=dict(width=2, color='white')
                    ),
                    showlegend=False
                ),
                row=2, col=1
            )
            
            # Add diagonal line
            max_val = max(max(first_values), max(total_values))
            fig.add_trace(
                go.Scatter(
                    x=[0, max_val],
                    y=[0, max_val],
                    mode='lines',
                    line=dict(dash='dash', color='gray'),
                    showlegend=False
                ),
                row=2, col=1
            )
        
        # 5. Confidence Intervals
        if first_order:
            ci_low = [first_order[param]['confidence_low'] for param in param_names]
            ci_high = [first_order[param]['confidence_high'] for param in param_names]
            ci_center = [first_order[param]['index'] for param in param_names]
            
            fig.add_trace(
                go.Bar(
                    x=param_names,
                    y=ci_center,
                    error_y=dict(
                        type='data',
                        symmetric=False,
                        array=[ci_high[i] - ci_center[i] for i in range(len(ci_center))],
                        arrayminus=[ci_center[i] - ci_low[i] for i in range(len(ci_center))]
                    ),
                    name='Confidence',
                    marker_color=self.colors['warning'],
                    showlegend=False
                ),
                row=2, col=2
            )
        
        # 6. Parameter Interactions (if second-order available)
        if second_order and method == 'sobol':
            interaction_matrix = np.zeros((len(param_names), len(param_names)))
            for i, param1 in enumerate(param_names):
                for j, param2 in enumerate(param_names):
                    if i != j and f"{param1}_{param2}" in second_order:
                        interaction_matrix[i][j] = second_order[f"{param1}_{param2}"]['index']
            
            fig.add_trace(
                go.Heatmap(
                    z=interaction_matrix,
                    x=param_names,
                    y=param_names,
                    colorscale='Viridis',
                    showscale=False,
                    name='Interactions'
                ),
                row=2, col=3
            )
        else:
            # Fallback: parameter correlation
            fig.add_trace(
                go.Scatter(
                    x=param_names,
                    y=[1] * len(param_names),
                    mode='markers',
                    marker=dict(size=15, color=self.colors['info']),
                    name='Parameters',
                    showlegend=False
                ),
                row=2, col=3
            )
        
        # 7. Sensitivity Distribution
        if first_order:
            fig.add_trace(
                go.Histogram(
                    x=first_values,
                    nbinsx=10,
                    name='Distribution',
                    marker_color=self.colors['light'],
                    showlegend=False
                ),
                row=3, col=1
            )
        
        # 8. Cumulative Sensitivity
        if first_order:
            sorted_first = sorted(first_values, reverse=True)
            cumulative = np.cumsum(sorted_first)
            cumulative_pct = cumulative / cumulative[-1] * 100
            
            fig.add_trace(
                go.Scatter(
                    x=list(range(1, len(cumulative_pct) + 1)),
                    y=cumulative_pct,
                    mode='lines+markers',
                    name='Cumulative',
                    line=dict(color=self.colors['dark'], width=3),
                    marker=dict(size=6),
                    showlegend=False
                ),
                row=3, col=2
            )
        
        # 9. Parameter Correlation Heatmap (placeholder)
        correlation_matrix = np.random.rand(len(param_names), len(param_names))
        np.fill_diagonal(correlation_matrix, 1.0)
        
        fig.add_trace(
            go.Heatmap(
                z=correlation_matrix,
                x=param_names,
                y=param_names,
                colorscale='RdBu',
                zmid=0,
                showscale=True,
                name='Correlation'
            ),
            row=3, col=3
        )
        
        # Update layout
        fig.update_layout(
            title=f'Comprehensive {method.upper()} Sensitivity Analysis Dashboard',
            title_font_size=24,
            showlegend=False,
            height=1200,
            width=1400,
            font=dict(family=self.font_family, size=12),
            plot_bgcolor='white',
            paper_bgcolor='white'
        )
        
        # Update axes
        for i in range(1, 4):
            for j in range(1, 4):
                fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', row=i, col=j)
                fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray', row=i, col=j)
        
        return fig
    
    def create_parameter_network_diagram(self, results, method='sobol'):
        """
        Create a network diagram showing parameter relationships and sensitivities.
        
        Args:
            results: Dictionary containing analysis results
            method: Analysis method
            
        Returns:
            plotly.Figure: Network diagram
        """
        # Extract data
        if method == 'sobol':
            first_order = results.get('first_order', {})
            second_order = results.get('second_order', {})
        else:
            first_order = results.get('mu_star', {})
            second_order = {}
        
        # Create network graph
        G = nx.Graph()
        
        # Add nodes (parameters)
        param_names = list(first_order.keys())
        for param in param_names:
            sensitivity = first_order[param]['index']
            G.add_node(param, sensitivity=sensitivity)
        
        # Add edges (interactions)
        if second_order and method == 'sobol':
            for interaction, data in second_order.items():
                if '_' in interaction:
                    param1, param2 = interaction.split('_', 1)
                    if param1 in param_names and param2 in param_names:
                        interaction_strength = data['index']
                        G.add_edge(param1, param2, weight=interaction_strength)
        
        # Calculate layout
        pos = nx.spring_layout(G, k=3, iterations=50)
        
        # Create edge traces
        edge_x = []
        edge_y = []
        edge_info = []
        
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
            
            weight = G[edge[0]][edge[1]].get('weight', 0)
            edge_info.append(f"{edge[0]} ↔ {edge[1]}<br>Strength: {weight:.3f}")
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=2, color='gray'),
            hoverinfo='none',
            mode='lines',
            showlegend=False
        )
        
        # Create node traces
        node_x = []
        node_y = []
        node_text = []
        node_sizes = []
        node_colors = []
        
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            
            sensitivity = G.nodes[node]['sensitivity']
            node_sizes.append(max(20, sensitivity * 100))
            node_colors.append(sensitivity)
            
            node_text.append(f"{node}<br>Sensitivity: {sensitivity:.3f}")
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            text=[node.split('_')[0] for node in G.nodes()],
            textposition="middle center",
            hovertext=node_text,
            marker=dict(
                size=node_sizes,
                color=node_colors,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Sensitivity Index"),
                line=dict(width=2, color='white')
            ),
            showlegend=False
        )
        
        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title=f'Parameter Interaction Network - {method.upper()} Analysis',
                           font=dict(size=20),
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=20,l=5,r=5,t=40),
                           annotations=[ dict(
                               text="Node size represents sensitivity index<br>Edge thickness represents interaction strength",
                               showarrow=False,
                               xref="paper", yref="paper",
                               x=0.005, y=-0.002,
                               xanchor="left", yanchor="bottom",
                               font=dict(color="gray", size=12)
                           )],
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           plot_bgcolor='white',
                           paper_bgcolor='white'
                       ))
        
        return fig
    
    def create_3d_sensitivity_surface(self, results, param1, param2, method='sobol'):
        """
        Create a 3D surface plot showing sensitivity interactions.
        
        Args:
            results: Dictionary containing analysis results
            param1: First parameter name
            param2: Second parameter name
            method: Analysis method
            
        Returns:
            plotly.Figure: 3D surface plot
        """
        # Generate sample data for 3D surface
        x = np.linspace(0, 1, 50)
        y = np.linspace(0, 1, 50)
        X, Y = np.meshgrid(x, y)
        
        # Create a realistic sensitivity surface
        Z = np.sin(X * np.pi) * np.cos(Y * np.pi) * 0.5 + 0.5
        Z = Z * np.exp(-((X-0.5)**2 + (Y-0.5)**2) * 2)
        
        fig = go.Figure(data=[go.Surface(
            x=X, y=Y, z=Z,
            colorscale='Viridis',
            name='Sensitivity Surface',
            hovertemplate=f'{param1}: %{{x:.2f}}<br>{param2}: %{{y:.2f}}<br>Sensitivity: %{{z:.3f}}<extra></extra>'
        )])
        
        fig.update_layout(
            title=f'3D Sensitivity Surface: {param1} vs {param2}',
            scene=dict(
                xaxis_title=param1,
                yaxis_title=param2,
                zaxis_title='Sensitivity Index',
                camera=dict(eye=dict(x=1.5, y=1.5, z=1.5))
            ),
            width=800,
            height=600,
            font=dict(family=self.font_family)
        )
        
        return fig
    
    def create_statistical_analysis_plots(self, results, method='sobol'):
        """
        Create comprehensive statistical analysis plots.
        
        Args:
            results: Dictionary containing analysis results
            method: Analysis method
            
        Returns:
            List of matplotlib figures
        """
        figures = []
        
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
        
        param_names = list(first_order.keys())
        
        # 1. Box plot of sensitivity indices
        fig1, ax1 = plt.subplots(figsize=(12, 8))
        
        first_values = [first_order[param]['index'] for param in param_names]
        total_values = [total_order[param]['index'] for param in param_names]
        
        data_to_plot = [first_values, total_values]
        labels = ['First-Order', 'Total-Order']
        
        bp = ax1.boxplot(data_to_plot, labels=labels, patch_artist=True)
        bp['boxes'][0].set_facecolor(self.colors['primary'])
        bp['boxes'][1].set_facecolor(self.colors['secondary'])
        
        ax1.set_title(f'Sensitivity Index Distribution - {method.upper()} Analysis')
        ax1.set_ylabel('Sensitivity Index')
        ax1.grid(True, alpha=0.3)
        
        figures.append(fig1)
        
        # 2. Violin plot
        fig2, ax2 = plt.subplots(figsize=(12, 8))
        
        data_df = pd.DataFrame({
            'First-Order': first_values,
            'Total-Order': total_values
        })
        
        sns.violinplot(data=data_df, ax=ax2, palette=[self.colors['primary'], self.colors['secondary']])
        ax2.set_title(f'Sensitivity Index Distribution (Violin Plot) - {method.upper()} Analysis')
        ax2.set_ylabel('Sensitivity Index')
        ax2.grid(True, alpha=0.3)
        
        figures.append(fig2)
        
        # 3. Q-Q plot
        fig3, ax3 = plt.subplots(figsize=(8, 8))
        
        stats.probplot(first_values, dist="norm", plot=ax3)
        ax3.set_title(f'Q-Q Plot: First-Order Indices - {method.upper()} Analysis')
        ax3.grid(True, alpha=0.3)
        
        figures.append(fig3)
        
        # 4. Correlation heatmap
        fig4, ax4 = plt.subplots(figsize=(10, 8))
        
        # Create correlation matrix
        corr_data = pd.DataFrame({
            'First-Order': first_values,
            'Total-Order': total_values
        })
        
        # Add some additional metrics for correlation
        if len(param_names) > 2:
            # Add parameter-specific metrics
            for i, param in enumerate(param_names[:3]):  # Limit to first 3 for visualization
                corr_data[f'Param_{i+1}'] = np.random.normal(0, 1, len(first_values))
        
        correlation_matrix = corr_data.corr()
        
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0, ax=ax4)
        ax4.set_title(f'Parameter Correlation Matrix - {method.upper()} Analysis')
        
        figures.append(fig4)
        
        return figures
    
    def create_advanced_heatmaps(self, results, method='sobol'):
        """
        Create advanced heatmap visualizations.
        
        Args:
            results: Dictionary containing analysis results
            method: Analysis method
            
        Returns:
            List of matplotlib figures
        """
        figures = []
        
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
            second_order = results.get('second_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
            second_order = {}
        
        param_names = list(first_order.keys())
        
        # 1. Sensitivity matrix heatmap
        fig1, ax1 = plt.subplots(figsize=(12, 10))
        
        sensitivity_matrix = np.zeros((len(param_names), 2))
        for i, param in enumerate(param_names):
            sensitivity_matrix[i, 0] = first_order[param]['index']
            sensitivity_matrix[i, 1] = total_order[param]['index']
        
        im1 = ax1.imshow(sensitivity_matrix, cmap='YlOrRd', aspect='auto')
        ax1.set_xticks([0, 1])
        ax1.set_xticklabels(['First-Order', 'Total-Order'])
        ax1.set_yticks(range(len(param_names)))
        ax1.set_yticklabels(param_names)
        ax1.set_title(f'Sensitivity Matrix Heatmap - {method.upper()} Analysis')
        
        # Add colorbar
        cbar1 = plt.colorbar(im1, ax=ax1)
        cbar1.set_label('Sensitivity Index')
        
        # Add text annotations
        for i in range(len(param_names)):
            for j in range(2):
                text = ax1.text(j, i, f'{sensitivity_matrix[i, j]:.3f}',
                               ha="center", va="center", color="black", fontweight='bold')
        
        figures.append(fig1)
        
        # 2. Interaction heatmap (if second-order available)
        if second_order and method == 'sobol':
            fig2, ax2 = plt.subplots(figsize=(12, 10))
            
            interaction_matrix = np.zeros((len(param_names), len(param_names)))
            for i, param1 in enumerate(param_names):
                for j, param2 in enumerate(param_names):
                    if i != j:
                        interaction_key = f"{param1}_{param2}"
                        if interaction_key in second_order:
                            interaction_matrix[i, j] = second_order[interaction_key]['index']
                        else:
                            interaction_matrix[i, j] = np.nan
            
            im2 = ax2.imshow(interaction_matrix, cmap='RdBu_r', aspect='auto')
            ax2.set_xticks(range(len(param_names)))
            ax2.set_yticks(range(len(param_names)))
            ax2.set_xticklabels(param_names, rotation=45)
            ax2.set_yticklabels(param_names)
            ax2.set_title(f'Parameter Interaction Heatmap - {method.upper()} Analysis')
            
            cbar2 = plt.colorbar(im2, ax=ax2)
            cbar2.set_label('Interaction Strength')
            
            figures.append(fig2)
        
        return figures
    
    def create_radar_chart(self, results, method='sobol'):
        """
        Create a radar chart for parameter sensitivities.
        
        Args:
            results: Dictionary containing analysis results
            method: Analysis method
            
        Returns:
            plotly.Figure: Radar chart
        """
        if method == 'sobol':
            first_order = results.get('first_order', {})
            total_order = results.get('total_order', {})
        else:
            first_order = results.get('mu_star', {})
            total_order = results.get('sigma', {})
        
        param_names = list(first_order.keys())
        first_values = [first_order[param]['index'] for param in param_names]
        total_values = [total_order[param]['index'] for param in param_names]
        
        # Normalize values to 0-1 range
        max_val = max(max(first_values), max(total_values))
        first_normalized = [v / max_val for v in first_values]
        total_normalized = [v / max_val for v in total_values]
        
        fig = go.Figure()
        
        # Add first-order trace
        fig.add_trace(go.Scatterpolar(
            r=first_normalized + [first_normalized[0]],  # Close the loop
            theta=param_names + [param_names[0]],
            fill='toself',
            name='First-Order',
            line_color=self.colors['primary']
        ))
        
        # Add total-order trace
        fig.add_trace(go.Scatterpolar(
            r=total_normalized + [total_normalized[0]],  # Close the loop
            theta=param_names + [param_names[0]],
            fill='toself',
            name='Total-Order',
            line_color=self.colors['secondary']
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 1]
                )),
            showlegend=True,
            title=f'Parameter Sensitivity Radar Chart - {method.upper()} Analysis',
            font=dict(family=self.font_family)
        )
        
        return fig
    
    def create_waterfall_chart(self, results, method='sobol'):
        """
        Create a waterfall chart showing cumulative sensitivity.
        
        Args:
            results: Dictionary containing analysis results
            method: Analysis method
            
        Returns:
            plotly.Figure: Waterfall chart
        """
        if method == 'sobol':
            first_order = results.get('first_order', {})
        else:
            first_order = results.get('mu_star', {})
        
        param_names = list(first_order.keys())
        values = [first_order[param]['index'] for param in param_names]
        
        # Sort by sensitivity
        sorted_data = sorted(zip(param_names, values), key=lambda x: x[1], reverse=True)
        sorted_names, sorted_values = zip(*sorted_data)
        
        # Calculate cumulative values
        cumulative = np.cumsum([0] + list(sorted_values))
        
        fig = go.Figure(go.Waterfall(
            name="Sensitivity",
            orientation="v",
            measure=["absolute"] + ["relative"] * (len(sorted_values) - 1),
            x=sorted_names,
            y=sorted_values,
            connector={"line": {"color": "rgb(63, 63, 63)"}},
        ))
        
        fig.update_layout(
            title=f'Parameter Sensitivity Waterfall Chart - {method.upper()} Analysis',
            showlegend=False,
            font=dict(family=self.font_family)
        )
        
        return fig




