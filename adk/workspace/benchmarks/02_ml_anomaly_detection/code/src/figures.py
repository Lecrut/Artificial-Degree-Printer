"""Generates thesis figures from experimental results stored in results.csv."""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
RESULTS_FILENAME: str = 'results.csv'
FIGURES_DIR: str = 'figures'

def generate_figures() -> None:
    """Reads results.csv, aggregates results by method and metric, and generates comparison plots (bar chart and distribution plots) saved in the figures directory."""
    import os
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import seaborn as sns
    import pandas as pd
    df = pd.read_csv(RESULTS_FILENAME)
    os.makedirs(FIGURES_DIR, exist_ok=True)
    if 'setting' not in df.columns:
        df['setting'] = ''
    metrics = df['metric'].unique().tolist()
    for metric in metrics:
        metric_df = df[df['metric'] == metric]
        fig, ax = plt.subplots(figsize=(10, 6))
        agg_rows = metric_df[metric_df['setting'].isna() | (metric_df['setting'] == '')]
        if not agg_rows.empty:
            plot_df = agg_rows[['method', 'value']].drop_duplicates().set_index('method').reset_index()
        else:
            plot_df = metric_df.groupby('method')['value'].mean().reset_index()
            plot_df.columns = ['method', 'value']
        plot_df = plot_df.sort_values('method')
        plot_df.plot(kind='bar', y='value', ax=ax, legend=False, color=sns.color_palette('viridis', len(plot_df)))
        ax.set_title(f'Mean {metric} by Method')
        ax.set_ylabel(metric)
        ax.set_xlabel('Method')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(os.path.join(FIGURES_DIR, f'mean_{metric}.png'))
        plt.close(fig)
        fig, ax = plt.subplots(figsize=(10, 6))
        sns.boxplot(data=metric_df, x='method', y='value', ax=ax, palette='viridis')
        ax.set_title(f'Distribution of {metric} by Method')
        ax.set_ylabel(metric)
        ax.set_xlabel('Method')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(os.path.join(FIGURES_DIR, f'dist_{metric}.png'))
        plt.close(fig)
