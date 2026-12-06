import json


def load_ride(path):
    """Load a GeoJSON document without changing the source data."""
    with open(path, encoding='utf-8') as file:
        return json.load(file)
