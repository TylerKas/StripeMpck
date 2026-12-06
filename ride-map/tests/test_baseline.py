import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from ride import load_ride
from map_client import save_png

ROOT = Path(__file__).resolve().parents[1]

class BaselineTests(unittest.TestCase):
    def test_load_ride(self):
        ride = load_ride(ROOT / 'data' / 'ride.json')
        self.assertEqual(ride['type'], 'FeatureCollection')
        self.assertEqual(len(ride['features']), 2)

    def test_save_png(self):
        response = Mock()
        response.headers = {'Content-Type': 'image/png'}
        response.content = b'example bytes'
        with TemporaryDirectory() as folder:
            target = Path(folder) / 'out.png'
            self.assertEqual(save_png(response, target), target)
            self.assertEqual(target.read_bytes(), b'example bytes')
            response.raise_for_status.assert_called_once_with()
