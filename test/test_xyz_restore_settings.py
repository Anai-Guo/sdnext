"""Offline regression for settings the XYZ grid axes change and must put back."""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class Options:
    """The parts of modules.options_handler.Options the grid uses."""
    def __init__(self, **data):
        self.data = data

    def get(self, item):
        return self.data.get(item)

    __getattr__ = get


def load_grid_classes(opts):
    """Import the axis definitions with the application modules stubbed out."""
    modules = MagicMock()
    modules.shared.opts = opts
    stubs = {
        'modules': modules,
        'modules.shared': modules.shared,
        'modules.logger': modules.logger,
        'modules.control': modules.control,
        'modules.control.units': modules.control.units,
    }
    with patch.dict(sys.modules, stubs): # also drops the stubbed grid modules again on exit
        for name in [name for name in sys.modules if name.startswith('scripts.xyz')]:
            del sys.modules[name]
        from scripts.xyz import xyz_grid_classes
    return xyz_grid_classes


class TestXYZRestoreSettings(unittest.TestCase):
    def test_settings_axes_are_restored(self):
        cells = {
            '[Sampler] Sigma method': ('schedulers_sigma', 'default', 'karras'),
            '[Sampler] Timestep spacing': ('schedulers_timestep_spacing', 'default', 'trailing'),
            '[PAG] Applied layers': ('pag_apply_layers', 'm0', 'd1'),
        }
        for label, (setting, original, value) in cells.items():
            with self.subTest(axis=label):
                opts = Options(**{setting: original})
                grid = load_grid_classes(opts)
                axis = next(axis for axis in grid.axis_options if axis.label == label)
                with grid.SharedSettingsStackHelper():
                    axis.apply(None, value, [value])
                    self.assertEqual(opts.data[setting], value)
                self.assertEqual(opts.data[setting], original)


if __name__ == '__main__':
    unittest.main()
