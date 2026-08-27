import json
import sys
from jsonschema import Draft202012Validator

base = "ontology/schemas"
import os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
checks = [
    ("parcours.schema.json", "corpus_pedagogique.json"),
    ("etudiant.schema.json", "profilML.json"),
    ("source.schema.json", "sources.json"),
]

ok = True
for schema_file, data_file in checks:
    with open(f"{base}/{schema_file}") as f:
        schema = json.load(f)
    with open(os.path.join(root, data_file)) as f:
        data = json.load(f)
    v = Draft202012Validator(schema)
    errors = sorted(v.iter_errors(data), key=lambda e: e.path)
    if not errors:
        print(f"OK   {data_file} -> {schema_file}")
    else:
        ok = False
        print(f"FAIL {data_file} -> {schema_file}")
        for e in errors:
            loc = "/".join(map(str, e.path)) or "(root)"
            print(f"     [{loc}] {e.message}")

sys.exit(0 if ok else 1)
