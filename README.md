# REagent LABrador platform contracts

Two small JSON Schema contracts shared by the hackathon pipeline:

- `schemas/interpretability.schema.json` is the common decision-trace envelope. Its shape is the observed superset of the five current producers; station-specific data belongs in `extensions`.
- `schemas/indication-thesis.schema.json` is the canonical public snake_case thesis passed between hypothesis, clinical, tractability, and comparison stations.

Both schemas use JSON Schema Draft 2020-12. Consumers vendor these exact files at a commit and record the commit plus SHA-256 locally; they do not download a moving schema at runtime.

## Validate

Install the sole development dependency and validate one or more module outputs:

```bash
python3 -m pip install -r requirements-dev.txt
python3 scripts/validate.py module-output.json another-output.json
python3 -m unittest discover -s tests -v
```

`validate.py` accepts either a full module output containing `.interpretability` or a direct interpretability object. The five committed fixtures are direct objects extracted from current producer examples.
