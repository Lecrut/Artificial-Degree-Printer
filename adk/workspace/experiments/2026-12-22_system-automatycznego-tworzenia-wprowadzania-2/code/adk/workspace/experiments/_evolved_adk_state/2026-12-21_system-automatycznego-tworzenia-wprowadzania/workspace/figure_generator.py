"""Creates illustrations, diagrams, and data-driven charts using matplotlib and seaborn with automatic captions and source provenance metadata, supporting figure generation as a pipeline stage."""
from typing import Any
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
from parameters import CONTEXT_WINDOW

SUPPORTED_FIGURE_TYPES: list[str] = ['bar', 'line', 'scatter', 'heatmap', 'pie', 'box', 'flowchart', 'architecture']

# Read defaults from parameters module if available, otherwise use sensible fallbacks.
try:
    from parameters import FIGURE_WIDTH as _PW
    from parameters import FIGURE_HEIGHT as _PH
    from parameters import FIGURE_DPI as _PD
    from parameters import FIGURE_FORMAT as _PF
    from parameters import FIGURES_DIR as _PFD
except ImportError:
    _PW = 8.0
    _PH = 6.0
    _PD = 150
    _PF = 'png'
    _PFD = 'figures'

DEFAULT_FIGURE_WIDTH: float = _PW
DEFAULT_FIGURE_HEIGHT: float = _PH
DEFAULT_FIGURE_DPI: int = _PD
DEFAULT_FIGURE_FORMAT: str = _PF
FIGURES_DIR: str = _PFD
PALETTE_NAME: str = 'viridis'
CAPTION_SEPARATOR: str = ' | Source: '

def create_figure(figure_type: str, data: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    """Creates a visualisation of the requested type and saves it to disk.

    figure_type must be one of SUPPORTED_FIGURE_TYPES; raises ValueError for unsupported types.
    data contains plot data whose structure depends on figure_type: for chart types ('bar', 'line',
    'scatter', 'heatmap', 'pie', 'box') it must include key 'x' (list[float] or list[str]), and
    optionally 'y' (list[float]), 'z' (list[float] for 2-D aggregations such as heatmaps), 'labels'
    (list[str]) and 'groups' (list[str] for grouped/seaborn-hue plots). For diagram types ('flowchart',
    'architecture') data must include 'nodes' (list[dict] with at minimum 'id': str and 'label': str
    keys) and 'edges' (list[dict] with 'from': str, 'to': str keys). config controls rendering;
    recognised keys are 'title' (str), 'xlabel' (str), 'ylabel' (str), 'width' (float, defaults to
    DEFAULT_FIGURE_WIDTH), 'height' (float, defaults to DEFAULT_FIGURE_HEIGHT), 'dpi' (int, defaults
    to DEFAULT_FIGURE_DPI), 'palette' (str, defaults to PALETTE_NAME), 'filename' (str without extension;
    auto-generated from a timestamp if absent), 'style' (str -- seaborn style name), 'sort' (bool --
    sort categorical axes), and 'annotate' (bool -- add value annotations on data points). The figure
    is saved under the FIGURES_DIR directory using DEFAULT_FIGURE_FORMAT as the file extension.

    Returns:
        dict with keys 'figure_path', 'figure_type', 'caption', 'source', 'metadata'.
    """
    from datetime import datetime, timezone
    if figure_type not in SUPPORTED_FIGURE_TYPES:
        raise ValueError(f"Unsupported figure type '{figure_type}'. Supported types: {SUPPORTED_FIGURE_TYPES}")
    width: float = config.get('width', DEFAULT_FIGURE_WIDTH)
    height: float = config.get('height', DEFAULT_FIGURE_HEIGHT)
    dpi: int = config.get('dpi', DEFAULT_FIGURE_DPI)
    palette: str = config.get('palette', PALETTE_NAME)
    title: str = config.get('title', '')
    xlabel: str = config.get('xlabel', '')
    ylabel: str = config.get('ylabel', '')
    style: str = config.get('style', '')
    do_sort: bool = config.get('sort', False)
    do_annotate: bool = config.get('annotate', False)
    filename: str | None = config.get('filename', None)
    now = datetime.now(timezone.utc)
    creation_timestamp: str = now.isoformat()
    if filename is None:
        filename = f"figure_{now.strftime('%Y%m%d_%H%M%S_%f')}"
    os.makedirs(FIGURES_DIR, exist_ok=True)
    figure_path: str = os.path.abspath(os.path.join(FIGURES_DIR, f'{filename}.{DEFAULT_FIGURE_FORMAT}'))
    if style:
        sns.set_style(style)
    fig, _ax = plt.subplots(figsize=(width, height))
    try:
        chart_types = {'bar', 'line', 'scatter', 'heatmap', 'pie', 'box'}
        if figure_type in chart_types:
            _create_chart_figure(fig, figure_type, data, config, palette, do_sort, do_annotate)
        else:
            _create_diagram_figure(fig, figure_type, data, palette)
        if title:
            fig.axes[0].set_title(title)
        if xlabel:
            fig.axes[0].set_xlabel(xlabel)
        if ylabel:
            fig.axes[0].set_ylabel(ylabel)
        fig.tight_layout()
        fig.savefig(figure_path, dpi=dpi, format=DEFAULT_FIGURE_FORMAT)
    finally:
        plt.close(fig)
    n_data_points: int = len(data.get('x', data.get('nodes', data.get('y', []))))
    caption: str = _generate_caption(figure_type, data, title, n_data_points)
    source: str = _generate_source(creation_timestamp)
    metadata: dict[str, Any] = {'width': width, 'height': height, 'dpi': dpi, 'palette': palette, 'n_data_points': n_data_points, 'creation_timestamp': creation_timestamp}
    return {'figure_path': figure_path, 'figure_type': figure_type, 'caption': caption, 'source': source, 'metadata': metadata}

def add_caption(figure_path: str, description: str, source: str) -> str:
    """Formats a caption string from the given components and writes a companion text file alongside the figure.

    The caption is constructed as description followed by CAPTION_SEPARATOR then source, producing
    a single-line string. If figure_path points to an existing file, a sidecar file is created with
    the same path but a '.txt' extension replacing the image extension, containing the formatted caption.
    Returns the formatted caption string. Raises ValueError if figure_path is an empty string.
    """
    if not figure_path:
        raise ValueError("figure_path must be a non-empty string")
    caption: str = description + CAPTION_SEPARATOR + source
    if os.path.exists(figure_path):
        base, _ = os.path.splitext(figure_path)
        sidecar_path: str = base + '.txt'
        with open(sidecar_path, 'w', encoding='utf-8') as f:
            f.write(caption)
    return caption

def _create_chart_figure(fig: matplotlib.figure.Figure, figure_type: str, data: dict[str, Any], config: dict[str, Any], palette: str, do_sort: bool, do_annotate: bool) -> None:
    """Renders a chart-type visualisation (bar, line, scatter, heatmap, pie, box) onto the given figure."""
    x_data = data['x']
    y_data = data.get('y', [])
    z_data = data.get('z', None)
    groups = data.get('groups', None)
    labels = data.get('labels', None)
    if figure_type == 'bar':
        _plot_bar(fig, x_data, y_data, labels, groups, palette, do_sort, do_annotate)
    elif figure_type == 'line':
        _plot_line(fig, x_data, y_data, palette, do_annotate)
    elif figure_type == 'scatter':
        _plot_scatter(fig, x_data, y_data, labels, groups, palette, do_annotate)
    elif figure_type == 'heatmap':
        _plot_heatmap(fig, x_data, z_data, labels, palette, do_annotate)
    elif figure_type == 'pie':
        _plot_pie(fig, x_data, y_data, labels, palette)
    elif figure_type == 'box':
        _plot_box(fig, x_data, y_data, palette, do_annotate)

def _plot_bar(fig: matplotlib.figure.Figure, x_data: list[Any], y_data: list[float], labels: list[str] | None, groups: list[str] | None, palette: str, do_sort: bool, do_annotate: bool) -> None:
    """Renders a bar chart onto the given figure using matplotlib or seaborn."""
    import matplotlib.patches as mpatches
    if groups is not None:
        plot_data = pd.DataFrame({'x': x_data, 'value': y_data, 'group': groups})
        if do_sort:
            plot_data['x'] = pd.Categorical(plot_data['x'], ordered=True)
            plot_data = plot_data.sort_values('x')
        sns.barplot(data=plot_data, x='x', y='value', hue='group', palette=palette, ax=fig.axes[0])
    elif labels is not None:
        plot_data = pd.DataFrame({'x': x_data, 'value': y_data, 'label': labels})
        if do_sort:
            plot_data['x'] = pd.Categorical(plot_data['x'], ordered=True)
            plot_data = plot_data.sort_values('x')
        fig.axes[0].bar([str(v) for v in plot_data['x']], plot_data['value'], color=sns.color_palette(palette, len(y_data)))
    else:
        if do_sort:
            sorted_pairs = sorted(zip(x_data, y_data), key=lambda t: str(t[0]))
            x_data = [p[0] for p in sorted_pairs]
            y_data = [p[1] for p in sorted_pairs]
        fig.axes[0].bar([str(v) for v in x_data], y_data, color=sns.color_palette(palette, len(y_data)))
    if do_annotate:
        for ax in fig.axes:
            for patch in ax.patches:
                if isinstance(patch, mpatches.Rectangle):
                    height = patch.get_height()
                    if height > 0 and (not np.isnan(height)):
                        ax.annotate(f'{height:.2f}', (patch.get_x() + patch.get_width() / 2.0, height), ha='center', va='bottom', fontsize=8)

def _plot_line(fig: matplotlib.figure.Figure, x_data: list[float], y_data: list[float], palette: str, do_annotate: bool) -> None:
    """Renders a line plot onto the given figure."""
    colors = sns.color_palette(palette, max(1, len(x_data)))
    fig.axes[0].plot(x_data, y_data, color=colors[0], marker='o', markersize=4)
    if do_annotate:
        for xi, yi in zip(x_data, y_data):
            fig.axes[0].annotate(f'{yi:.2f}', (xi, yi), textcoords='offset points', xytext=(0, 8), ha='center', fontsize=8)

def _plot_scatter(fig: matplotlib.figure.Figure, x_data: list[float], y_data: list[float], labels: list[str] | None, groups: list[str] | None, palette: str, do_annotate: bool) -> None:
    """Renders a scatter plot onto the given figure, optionally coloured by group labels or seaborn-hue groups."""
    if groups is not None:
        sns.scatterplot(x=x_data, y=y_data, hue=groups, palette=palette, ax=fig.axes[0])
    elif labels is not None:
        sns.scatterplot(x=x_data, y=y_data, hue=labels, palette=palette, ax=fig.axes[0])
    else:
        fig.axes[0].scatter(x_data, y_data, color=sns.color_palette(palette, 3)[0])
    if do_annotate:
        for xi, yi in zip(x_data, y_data):
            fig.axes[0].annotate(f'({xi:.1f}, {yi:.1f})', (xi, yi), textcoords='offset points', xytext=(5, 5), fontsize=7)

def _plot_heatmap(fig: matplotlib.figure.Figure, x_data: list[Any], z_data: list[float] | None, labels: list[str] | None, palette: str, do_annotate: bool) -> None:
    """Renders a heatmap onto the given figure from a 2-D z-data matrix; raises ValueError if z_data is missing."""
    if z_data is None:
        raise ValueError("Heatmap requires 'z' data (list[float] for 2-D aggregation). Providing only 'x' is not supported.")
    matrix = np.array(z_data, dtype=float)
    if labels is not None:
        n_rows = len(labels)
        n_cols = matrix.shape[1] if matrix.ndim == 2 else 1
        if n_rows * n_cols == matrix.size:
            matrix = matrix.reshape(n_rows, n_cols)
    sns.heatmap(matrix, annot=do_annotate, fmt='.2g', cmap=palette, ax=fig.axes[0])

def _plot_pie(fig: matplotlib.figure.Figure, x_data: list[Any], y_data: list[float], labels: list[str] | None, palette: str) -> None:
    """Renders a pie chart onto the given figure."""
    values = y_data if y_data else [1.0] * len(x_data)
    pie_labels = [str(lb) for lb in labels] if labels is not None else [str(v) for v in x_data]
    colors = sns.color_palette(palette, max(len(values), 1))
    fig.axes[0].pie(values, labels=pie_labels, autopct='%1.1f%%', colors=colors)

def _plot_box(fig: matplotlib.figure.Figure, x_data: list[Any], y_data: list[float], palette: str, do_annotate: bool) -> None:
    """Renders a box plot onto the given figure using seaborn."""
    if y_data:
        plot_data = pd.DataFrame({'x': [str(v) for v in x_data], 'value': y_data})
    else:
        plot_data = pd.DataFrame({'x': [str(v) for v in x_data], 'value': 0.0})
    sns.boxplot(data=plot_data, x='x', y='value', palette=palette, ax=fig.axes[0])
    if do_annotate:
        for i, val in enumerate(plot_data['value']):
            fig.axes[0].annotate(f'{val:.2f}', (i, val), textcoords='offset points', xytext=(0, 5), ha='center', fontsize=8)

def _create_diagram_figure(fig: matplotlib.figure.Figure, figure_type: str, data: dict[str, Any], palette: str) -> None:
    """Renders a diagram-type visualisation (flowchart or architecture) onto the given figure."""
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    node_positions: dict[str, tuple[float, float]] = {}
    n_nodes = len(nodes)
    if n_nodes == 0:
        return
    if figure_type == 'flowchart':
        for i in range(n_nodes):
            node_positions[nodes[i]['id']] = (0.5, 1.0 - (i + 0.5) / n_nodes)
    else:
        cols = max(1, int(np.ceil(np.sqrt(n_nodes))))
        for i in range(n_nodes):
            row = i // cols
            col = i % cols
            node_positions[nodes[i]['id']] = ((col + 0.5) / cols, 1.0 - (row + 0.5) / max(1, int(np.ceil(n_nodes / cols))))
    colors = sns.color_palette(palette, max(n_nodes, 1))
    for edge in edges:
        src, dst = (edge.get('from', ''), edge.get('to', ''))
        if src in node_positions and dst in node_positions:
            x0, y0 = node_positions[src]
            x1, y1 = node_positions[dst]
            fig.axes[0].annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='->', color='gray', lw=1.5))
    for i, node in enumerate(nodes):
        x, y = node_positions[node['id']]
        fig.axes[0].scatter([x], [y], s=800, c=[colors[i % len(colors)]], marker='s', edgecolors='black', linewidths=1.0, zorder=5)
        fig.axes[0].text(x, y, str(node.get('label', node['id'])), ha='center', va='center', fontsize=9, fontweight='bold', zorder=6)
    fig.axes[0].set_xlim(-0.05, 1.05)
    fig.axes[0].set_ylim(-0.05, 1.05)
    fig.axes[0].set_xticks([])
    fig.axes[0].set_yticks([])

def _generate_caption(figure_type: str, data: dict[str, Any], title: str, n_data_points: int) -> str:
    """Generates an auto-generated descriptive caption based on figure type, data dimensions, and title."""
    base = f'{figure_type.capitalize()} chart'
    if title:
        base += f': {title}'
    base += f' ({n_data_points} data points)'
    return base

def _generate_source(timestamp: str) -> str:
    """Returns a provenance string identifying the generating function and creation timestamp."""
    return f'create_figure() at {timestamp}'
