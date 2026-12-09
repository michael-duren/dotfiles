# Flow JSON schema / authoring notes

This intermediate file represents an **illustration of the changed behavior**, not automatic trace data. Build it from the provided diff; the bundled Python only renders it.

```json
{
  "title": "Update item invalidates its cache entry",
  "subtitle": "Illustrative flow based on changed code",
  "nodes": [
    {"id":"route","label":"Update endpoint","detail":"PATCH /items/:id","kind":"input","source":"api/items.py:20-31","certainty":"observed"},
    {"id":"db","label":"Database","detail":"save updated item","kind":"store","source":"service/items.py:44-51","certainty":"observed"},
    {"id":"cache","label":"Cache","detail":"remove key","kind":"effect","source":"service/items.py:52-54","certainty":"observed"},
    {"id":"reply","label":"Response","detail":"return updated item","kind":"output","source":"api/items.py:29-31","certainty":"inferred"}
  ],
  "edges": [
    {"from":"route","to":"db","label":"save","source":"service/items.py:44-51","certainty":"observed"},
    {"from":"db","to":"cache","label":"on success","source":"service/items.py:52-54","certainty":"observed"},
    {"from":"cache","to":"reply","label":"return","source":"api/items.py:29-31","certainty":"inferred"}
  ],
  "steps": [
    {"node":"route","caption":"Request enters the update handler"},
    {"node":"db","edge":0,"caption":"Service persists the updated record"},
    {"node":"cache","edge":1,"caption":"On success, the cache key is removed"},
    {"node":"reply","edge":2,"caption":"The caller receives the updated record"}
  ],
  "limitations": ["The diff does not show request authentication; omitted from the diagram."]
}
```

## Constraints

- `title` 1–80 chars; `subtitle` 0–100 chars.
- `nodes`: ordered list, 2–7 elements, each with unique `id` (`[a-zA-Z0-9_-]+`), `label` (max 28 chars), optional `detail` (max 34), `kind` (`input`, `process`, `decision`, `store`, `effect`, `output`, `external`), optional `source` (file with changed-line range), `certainty` (`observed`, `inferred`, `unknown`).
- `edges`: 1–12 directed edges, each `from`/`to` a valid node ID, optional `label` (max 24), `source`, `certainty`. Branch labels should be meaningful (`success`, `failure`); do not add impossible/unverified paths.
- `steps`: 2–9 elements with `node` ID, optional `edge` as a 0-based index in edges, and `caption` (max 110). Each beat highlights a node and optionally one of its incoming edges. You can use a node more than once.
- `limitations`: optional list of short strings indicating missing context/inference.
- Do **not** include secrets, raw request payloads, customer identifiers, tokens, or sensitive values in labels.
- Preserve provenance; if a source is unknown, omit it and acknowledge uncertainty in the PR description. File paths are hints for reviewers, not proof if they were not present in the diff.
- Rendered layouts place nodes in `nodes` order on a single left-to-right track. Order nodes to minimize crossing. For complicated branches split into separate flows rather than squeezing a whole architecture into one GIF.
