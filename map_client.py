from pathlib import Path

import requests


def save_png(response, output_path):
    """Save a successful PNG response, creating the output directory if needed."""
    response.raise_for_status()
    if response.headers.get('Content-Type', '').split(';')[0] != 'image/png':
        raise ValueError('Expected PNG response')
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(response.content)
    return target


def render_map(base_url, payload, output_path):
    """Send a render request using the documented JSON contract."""
    response = requests.post(base_url.rstrip('/') + '/map.png', json=payload, timeout=5)
    return save_png(response, output_path)
