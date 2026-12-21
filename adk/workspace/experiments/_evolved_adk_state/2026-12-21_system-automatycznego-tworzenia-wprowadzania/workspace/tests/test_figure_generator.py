import pytest
import os
import tempfile
import numpy as np
import parameters
from figure_generator import (
    SUPPORTED_FIGURE_TYPES,
    DEFAULT_FIGURE_WIDTH,
    DEFAULT_FIGURE_HEIGHT,
    PALETTE_NAME,
    CAPTION_SEPARATOR,
    create_figure,
    add_caption,
)


class TestConstants:
    def test_supported_figure_types_is_list_of_strings(self):
        assert isinstance(SUPPORTED_FIGURE_TYPES, list)
        assert all(isinstance(t, str) for t in SUPPORTED_FIGURE_TYPES)

    def test_supported_figure_types_contains_chart_and_diagram_types(self):
        for ft in ['bar', 'line', 'scatter', 'heatmap', 'pie', 'box', 'flowchart', 'architecture']:
            assert ft in SUPPORTED_FIGURE_TYPES

    def test_default_figure_dimensions_are_positive_floats(self):
        assert isinstance(DEFAULT_FIGURE_WIDTH, float)
        assert DEFAULT_FIGURE_WIDTH > 0
        assert isinstance(DEFAULT_FIGURE_HEIGHT, float)
        assert DEFAULT_FIGURE_HEIGHT > 0

    def test_palette_name_is_string(self):
        assert isinstance(PALETTE_NAME, str)
        assert len(PALETTE_NAME) > 0

    def test_caption_separator_is_non_empty_string(self):
        assert isinstance(CAPTION_SEPARATOR, str)
        assert len(CAPTION_SEPARATOR) > 0


class TestCreateFigure:
    def test_returns_dict_with_required_keys_for_bar(self):
        data = {'x': ['a', 'b', 'c'], 'y': [1.0, 2.0, 3.0]}
        config = {'title': 'Test Bar', 'filename': 'test_bar_chart'}
        result = create_figure('bar', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_returns_dict_with_required_keys_for_line(self):
        data = {'x': [1, 2, 3, 4, 5], 'y': [2.1, 3.5, 4.2, 5.0, 6.3]}
        config = {'title': 'Test Line', 'filename': 'test_line_chart'}
        result = create_figure('line', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_returns_dict_with_required_keys_for_scatter(self):
        data = {'x': [1.0, 2.0, 3.0, 4.0], 'y': [1.1, 1.9, 3.1, 3.8]}
        config = {'title': 'Test Scatter', 'filename': 'test_scatter_chart'}
        result = create_figure('scatter', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_returns_dict_with_required_keys_for_heatmap(self):
        np.random.seed(parameters.RANDOM_SEED)
        matrix = np.random.rand(4, 5)
        data = {'x': list(range(5)), 'z': matrix.tolist()}
        config = {'title': 'Test Heatmap', 'filename': 'test_heatmap_chart'}
        result = create_figure('heatmap', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_returns_dict_with_required_keys_for_pie(self):
        data = {'x': ['A', 'B', 'C', 'D'], 'y': [30, 25, 20, 25]}
        config = {'title': 'Test Pie', 'filename': 'test_pie_chart'}
        result = create_figure('pie', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_returns_dict_with_required_keys_for_box(self):
        data = {'x': ['g1', 'g1', 'g1', 'g2', 'g2', 'g2'], 'y': [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]}
        config = {'title': 'Test Box', 'filename': 'test_box_chart'}
        result = create_figure('box', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_returns_dict_with_required_keys_for_flowchart(self):
        data = {
            'nodes': [
                {'id': 'n1', 'label': 'Start'},
                {'id': 'n2', 'label': 'Process'},
                {'id': 'n3', 'label': 'End'},
            ],
            'edges': [
                {'from': 'n1', 'to': 'n2'},
                {'from': 'n2', 'to': 'n3'},
            ],
        }
        config = {'title': 'Test Flowchart', 'filename': 'test_flowchart'}
        result = create_figure('flowchart', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_returns_dict_with_required_keys_for_architecture(self):
        data = {
            'nodes': [
                {'id': 'f1', 'label': 'Frontend'},
                {'id': 'b1', 'label': 'Backend'},
                {'id': 'd1', 'label': 'Database'},
            ],
            'edges': [
                {'from': 'f1', 'to': 'b1'},
                {'from': 'b1', 'to': 'd1'},
            ],
        }
        config = {'title': 'Test Architecture', 'filename': 'test_architecture'}
        result = create_figure('architecture', data, config)
        assert isinstance(result, dict)
        for key in ['figure_path', 'figure_type', 'caption', 'source', 'metadata']:
            assert key in result

    def test_figure_type_echoes_input(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_echo_type'}
        result = create_figure('line', data, config)
        assert result['figure_type'] == 'line'

    def test_figure_path_points_to_existing_file(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_existing_path'}
        result = create_figure('line', data, config)
        assert os.path.isabs(result['figure_path'])
        assert os.path.isfile(result['figure_path'])

    def test_figure_path_has_correct_extension(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_extension'}
        result = create_figure('line', data, config)
        ext = os.path.splitext(result['figure_path'])[1]
        expected_ext = '.' + parameters.FIGURE_FORMAT if not parameters.FIGURE_FORMAT.startswith('.') else parameters.FIGURE_FORMAT
        assert ext == expected_ext

    def test_figure_saved_under_figures_dir(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_figures_dir'}
        result = create_figure('line', data, config)
        fig_dir = os.path.abspath(parameters.FIGURES_DIR)
        fig_path_dir = os.path.dirname(os.path.abspath(result['figure_path']))
        assert fig_path_dir == fig_dir

    def test_caption_is_non_empty_string(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'title': 'My Title', 'filename': 'test_caption_check'}
        result = create_figure('line', data, config)
        assert isinstance(result['caption'], str)
        assert len(result['caption']) > 0

    def test_caption_includes_title_when_provided(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'title': 'UniqueTitleXYZ', 'filename': 'test_caption_title'}
        result = create_figure('line', data, config)
        assert 'UniqueTitleXYZ' in result['caption']

    def test_source_is_non_empty_string(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_source_check'}
        result = create_figure('line', data, config)
        assert isinstance(result['source'], str)
        assert len(result['source']) > 0

    def test_metadata_has_required_keys(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_meta_keys'}
        result = create_figure('line', data, config)
        meta = result['metadata']
        assert isinstance(meta, dict)
        for key in ['width', 'height', 'dpi', 'palette', 'n_data_points', 'creation_timestamp']:
            assert key in meta

    def test_metadata_width_and_height_are_numeric(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_meta_dims'}
        result = create_figure('line', data, config)
        meta = result['metadata']
        assert isinstance(meta['width'], (int, float))
        assert isinstance(meta['height'], (int, float))
        assert meta['width'] > 0
        assert meta['height'] > 0

    def test_metadata_dpi_matches_config_or_default(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        custom_dpi = 150
        config = {'filename': 'test_meta_dpi', 'dpi': custom_dpi}
        result = create_figure('line', data, config)
        assert result['metadata']['dpi'] == custom_dpi

    def test_metadata_dpi_defaults_to_figures_dpi(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_meta_dpi_default'}
        result = create_figure('line', data, config)
        assert result['metadata']['dpi'] == parameters.FIGURE_DPI

    def test_metadata_palette_defaults_to_palette_name(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_meta_palette_default'}
        result = create_figure('line', data, config)
        assert result['metadata']['palette'] == PALETTE_NAME

    def test_metadata_n_data_points_counts_correctly(self):
        data = {'x': [1.0, 2.0, 3.0, 4.0, 5.0], 'y': [10, 20, 30, 40, 50]}
        config = {'filename': 'test_meta_n_data'}
        result = create_figure('scatter', data, config)
        assert result['metadata']['n_data_points'] == 5

    def test_metadata_creation_timestamp_is_iso_string(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_meta_ts'}
        result = create_figure('line', data, config)
        ts = result['metadata']['creation_timestamp']
        assert isinstance(ts, str)
        assert 'T' in ts or '-' in ts

    def test_raises_value_error_for_unsupported_type(self):
        data = {'x': [1, 2, 3]}
        config = {'filename': 'test_unsupported'}
        with pytest.raises(ValueError):
            create_figure('unsupported_type_xyz', data, config)

    def test_custom_width_height_reflected_in_metadata(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_custom_dims', 'width': 12.0, 'height': 9.0}
        result = create_figure('line', data, config)
        assert result['metadata']['width'] == 12.0
        assert result['metadata']['height'] == 9.0

    def test_default_width_height_used_when_not_in_config(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_default_dims'}
        result = create_figure('line', data, config)
        assert result['metadata']['width'] == DEFAULT_FIGURE_WIDTH
        assert result['metadata']['height'] == DEFAULT_FIGURE_HEIGHT

    def test_flowchart_metadata_node_count(self):
        data = {
            'nodes': [
                {'id': 'a', 'label': 'A'},
                {'id': 'b', 'label': 'B'},
            ],
            'edges': [{'from': 'a', 'to': 'b'}],
        }
        config = {'filename': 'test_flow_meta'}
        result = create_figure('flowchart', data, config)
        assert result['metadata']['n_data_points'] >= 1

    def test_automatic_filename_when_absent(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {}
        result = create_figure('line', data, config)
        assert isinstance(result['figure_path'], str)
        assert os.path.isfile(result['figure_path'])

    def test_different_figures_get_different_paths(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        r1 = create_figure('line', data, {'filename': 'diff_a'})
        r2 = create_figure('bar', data, {'filename': 'diff_b'})
        assert r1['figure_path'] != r2['figure_path']

    def test_each_supported_chart_type_produces_valid_output(self):
        np.random.seed(parameters.RANDOM_SEED)
        chart_data_map = {
            'bar': {'x': ['a', 'b', 'c'], 'y': [1.0, 2.0, 3.0]},
            'line': {'x': [1, 2, 3, 4], 'y': [1.0, 4.0, 2.0, 5.0]},
            'scatter': {'x': list(np.random.rand(10)), 'y': list(np.random.rand(10))},
            'heatmap': {'x': ['c1', 'c2'], 'z': [[1.0, 2.0], [3.0, 4.0]]},
            'pie': {'x': ['A', 'B', 'C'], 'y': [40, 35, 25]},
            'box': {'x': ['g1', 'g1', 'g1', 'g2', 'g2', 'g2'], 'y': [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]},
        }
        for ftype, data in chart_data_map.items():
            config = {'filename': f'test_all_{ftype}'}
            result = create_figure(ftype, data, config)
            assert result['figure_type'] == ftype
            assert os.path.isfile(result['figure_path'])
            assert len(result['caption']) > 0
            assert len(result['source']) > 0

    def test_each_supported_diagram_type_produces_valid_output(self):
        diagram_data = {
            'nodes': [
                {'id': 'n1', 'label': 'Start'},
                {'id': 'n2', 'label': 'Middle'},
                {'id': 'n3', 'label': 'End'},
            ],
            'edges': [
                {'from': 'n1', 'to': 'n2'},
                {'from': 'n2', 'to': 'n3'},
            ],
        }
        for dtype in ['flowchart', 'architecture']:
            config = {'filename': f'test_diag_{dtype}'}
            result = create_figure(dtype, diagram_data, config)
            assert result['figure_type'] == dtype
            assert os.path.isfile(result['figure_path'])
            assert len(result['caption']) > 0
            assert len(result['source']) > 0

    def test_custom_palette_reflected_in_metadata(self):
        data = {'x': [1, 2, 3], 'y': [4, 5, 6]}
        config = {'filename': 'test_custom_palette', 'palette': 'coolwarm'}
        result = create_figure('line', data, config)
        assert result['metadata']['palette'] == 'coolwarm'


class TestAddCaption:
    def test_returns_formatted_caption_string(self):
        expected = 'My description' + CAPTION_SEPARATOR + 'My source'
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        try:
            result = add_caption(path, 'My description', 'My source')
            assert result == expected
        finally:
            os.unlink(path)
            sidecar = os.path.splitext(path)[0] + '.txt'
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_caption_is_single_line(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        try:
            result = add_caption(path, 'Desc line', 'Src line')
            assert '\n' not in result
        finally:
            os.unlink(path)
            sidecar = os.path.splitext(path)[0] + '.txt'
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_sidecar_file_created_with_correct_content(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        sidecar = os.path.splitext(path)[0] + '.txt'
        try:
            add_caption(path, 'Sidecar test', 'Provenance info')
            assert os.path.isfile(sidecar)
            with open(sidecar, 'r') as fh:
                content = fh.read()
            assert 'Sidecar test' in content
            assert 'Provenance info' in content
        finally:
            os.unlink(path)
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_sidecar_replaces_image_extension_with_txt(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        sidecar = os.path.splitext(path)[0] + '.txt'
        try:
            add_caption(path, 'Extension test', 'Source test')
            assert sidecar.endswith('.txt')
            assert not sidecar.endswith('.png')
        finally:
            os.unlink(path)
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_caption_contains_description_and_source(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        try:
            result = add_caption(path, 'The description text', 'The source text')
            assert 'The description text' in result
            assert 'The source text' in result
        finally:
            os.unlink(path)
            sidecar = os.path.splitext(path)[0] + '.txt'
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_caption_uses_separator_between_parts(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        try:
            result = add_caption(path, 'PartA', 'PartB')
            assert CAPTION_SEPARATOR in result
        finally:
            os.unlink(path)
            sidecar = os.path.splitext(path)[0] + '.txt'
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_nonexistent_file_raises_file_not_found_error(self):
        with pytest.raises(FileNotFoundError):
            add_caption('/nonexistent/path/to/figure_xyz.png', 'Desc', 'Src')

    def test_caption_with_special_characters(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        try:
            result = add_caption(path, 'Cap with polski: ą ć ę ł ń ó ś ź ż', 'Source v1.0 (2024)')
            assert 'polski' in result
            assert '2024' in result
        finally:
            os.unlink(path)
            sidecar = os.path.splitext(path)[0] + '.txt'
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_caption_with_empty_description(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        try:
            result = add_caption(path, '', 'MySource')
            assert isinstance(result, str)
            assert 'MySource' in result
        finally:
            os.unlink(path)
            sidecar = os.path.splitext(path)[0] + '.txt'
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_caption_with_empty_source(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        try:
            result = add_caption(path, 'MyDescription', '')
            assert isinstance(result, str)
            assert 'MyDescription' in result
        finally:
            os.unlink(path)
            sidecar = os.path.splitext(path)[0] + '.txt'
            if os.path.exists(sidecar):
                os.unlink(sidecar)

    def test_sidecar_and_return_value_are_consistent(self):
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
            f.write(b'\x89PNG\r\n\x1a\n')
            path = f.name
        sidecar = os.path.splitext(path)[0] + '.txt'
        try:
            returned = add_caption(path, 'Consistency desc', 'Consistency src')
            with open(sidecar, 'r') as fh:
                file_content = fh.read().strip()
            assert file_content == returned
        finally:
            os.unlink(path)
            if os.path.exists(sidecar):
                os.unlink(sidecar)
