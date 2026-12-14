import os
import sys
import runpy
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from PIL import Image


root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_grid(n_rows: int, n_cols: int):
    opts = SimpleNamespace(n_rows=n_rows, n_cols=n_cols, grid_background='white', font='', font_color='black')
    callbacks = MagicMock()
    callbacks.ImageGridLoopParams = lambda imgs, cols, rows: SimpleNamespace(imgs=imgs, cols=cols, rows=rows)
    stubs = {
        'modules': MagicMock(shared=SimpleNamespace(opts=opts), script_callbacks=callbacks),
        'modules.logger': MagicMock(),
        'modules.paths': SimpleNamespace(script_path=root),
    }
    with patch.dict(sys.modules, stubs):
        return runpy.run_path(os.path.join(root, 'modules', 'image', 'grid.py'))


class TestImageGrid(unittest.TestCase):
    def setUp(self):
        self.cells = [Image.new('RGB', (64, 64)) for _ in range(8)]

    def test_explicit_rows_ignore_the_limits_in_settings(self):
        for n_rows, n_cols in [(-1, -1), (-1, 2), (1, 2), (-1, 0), (0, -1)]:
            with self.subTest(n_rows=n_rows, n_cols=n_cols):
                grid = load_grid(n_rows, n_cols)
                self.assertEqual(grid['get_grid_size'](self.cells, rows=2), (2, 4))
                self.assertEqual(grid['image_grid'](self.cells, rows=2).size, (256, 128))

    def test_explicit_cols_ignore_the_limits_in_settings(self):
        grid = load_grid(1, -1)
        self.assertEqual(grid['get_grid_size'](self.cells, cols=2), (4, 2))

    def test_settings_apply_without_an_explicit_layout(self):
        self.assertEqual(load_grid(-1, 2)['get_grid_size'](self.cells), (4, 2))
        self.assertEqual(load_grid(2, 4)['get_grid_size'](self.cells), (2, 4))
        self.assertEqual(load_grid(2, 2)['get_grid_size'](self.cells), (0, 0))
        self.assertEqual(load_grid(-1, 0)['get_grid_size'](self.cells), (0, 0))

    def test_legend_draws_on_an_explicit_layout(self):
        grid = load_grid(-1, 2)
        label = grid['GridAnnotation']
        image = grid['image_grid'](self.cells, rows=2)
        result = grid['draw_grid_annotations'](image, 64, 64, [[label(i)] for i in range(4)], [[label(i)] for i in range(2)])
        self.assertGreater(result.width, image.width)
        self.assertGreater(result.height, image.height)


if __name__ == '__main__':
    unittest.main()
