# Beacon Unifier & Documentation Tools

These tools convert Beacon's YAML schemas to JSON and generate the model
reference for the Zensical website.

## Convert YAML to JSON

Michael Baudis ([@mbaudis](https://github.com/mbaudis)) created
[`beaconYamler.py`](beaconYamler.py) to convert the model and framework
schemas from YAML to JSON. The converter requires `ruamel.yaml`.

After editing `models/src` or `framework/src`, run [`bin/yamlerRunner.sh`](yamlerRunner.sh)
from the repository root. It runs the converter with the settings in
`config/beaconYamler.yaml` and replaces the generated JSON files.

Local `$ref` values in the YAML sources use `.json` because references
resolve in the generated JSON tree. For documentation-only changes you
can use the JSON already in the checkout.

## Convert JSON to Markdown

Manuel Rueda ([@mrueda](https://github.com/mrueda)) created the Python script
[`beacon_schema_docs.py`](beacon_schema_docs.py) to convert the seven default
Beacon JSON schemas into linked Markdown tables. It resolves `$ref` links,
documents nested types and includes each collection's JSON examples.

The [website build](../.github/workflows/documentation.yaml) regenerates
`docs/schemas-md/` on every push to `website-docs`. For a local preview,
run these commands from the repository root.

```sh
python3 -m pip install zensical mkdocs-macros-plugin pymdown-extensions mdx_gh_links
python3 bin/beacon_schema_docs.py
python3 bin/test_beacon_schema_docs.py
zensical serve
```
