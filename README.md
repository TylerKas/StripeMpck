# Ride Map

A small Python application for visualizing bicycle rides using a map rendering service. You will extend the application according to the requirements supplied by your interviewer. Read `API.md` and the existing example before writing code.

## Setup

Python 3.9+ is required. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Start the supplied practice API in a separate terminal from the repository root:

```bash
python3 server.py
```

It listens on `http://127.0.0.1:8765`. Leave it running; stop with Ctrl-C. The service has no external network dependencies and does not require credentials. If the port is occupied, `python3 server.py --port 8766` works; use the matching base URL.

In your original terminal, try the existing example:

```bash
python example.py
```

This writes `output/example.png`. Open it on macOS with `open output/example.png`. The map is a schematic, not real geographic tiles.

## Project files

- `ride.py`: existing JSON loader, space for new functionality.
- `map_client.py`: provided HTTP transport helpers. You may reuse or extend these.
- `example.py`: working example of the map API.
- `API.md`: endpoint and payload reference.
- `data/ride.json`: sample GeoJSON ride, including an unrelated point feature.
- `server.py`: supplied practice service. No changes needed.
- `tests/test_baseline.py`: existing regression tests.

Keep existing behavior intact. Use the provided API and sample files; the interviewer will supply the feature requirements.
