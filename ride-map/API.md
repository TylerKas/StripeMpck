# Map service API

Base URL: `http://127.0.0.1:8765` (or the port supplied by your interviewer).
All coordinates use `[longitude, latitude]`. Values must be finite numbers in the usual geographic bounds. No authentication is required for this local service.

## POST /map.png

Renders a schematic PNG. Send `Content-Type: application/json` and a JSON object with these fields:

| Field | Type | Meaning |
| --- | --- | --- |
| `markers` | list (optional, default `[]`) | Points to mark |
| `paths` | list (optional, default `[]`) | Connected polylines |

Each marker is an object with `coordinate` (one coordinate pair), `color` (one of `red`, `blue`, `green`, `white`, `orange`), and `label` (optional string). Each path is an object with `coordinates` (at least two coordinate pairs, in order) and `color` (same palette). At least one marker or path is required. Colors and order are observable in the schematic. Labels are accepted as metadata; the toy renderer does not draw text.

Example:

```json
{"markers":[{"coordinate":[-122.4,37.7],"color":"red","label":"Start"}],"paths":[{"coordinates":[[-122.4,37.7],[-122.41,37.71]],"color":"blue"}]}
```

Success: HTTP 200, `Content-Type: image/png`, binary PNG body. Save bytes unchanged. Invalid input: HTTP 400, JSON `{"error":"..."}`. Do not save an error response as a PNG. No retries are required.

## GET /landmarks

Returns a JSON object with `landmarks` containing records with `id` (string), `name` (string), and `coordinate` (longitude first). The optional query parameter `kind` filters records by `park` or `cafe`. Unknown kind: HTTP 400. Without a filter all landmarks are returned. Empty result is represented by `{"landmarks":[]}`.

Example response shape (illustrative):

```json
{"landmarks":[{"id":"l1","name":"Hill Park","coordinate":[-122.41,37.72],"kind":"park"}]}
```

For HTTP failures, propagate the library exception unless your interviewer specifies a different contract. The service is local and deterministic; use the documentation instead of relying on its implementation.
