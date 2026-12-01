# Synthetic offline evaluation fixtures

These ten agent-authored invoice PDFs contain synthetic supplier data. They
cover multipage evidence, missing fields, a zero amount, a bare dollar sign,
competing totals, instructions embedded in invoice text, ambiguous supplier
IDs, and a subtotal after the payable total.

Replay from the repository root after installing the project:

```sh
python -m invoice_triage.evaluation replay fixtures/extraction/synthetic_eval_prep/manifest.json
```

The saved deterministic extractor output matches all five field states and
values on 10 of 10 documents. The offline reference stub matches on 9 of 10.
Its saved refusal is for the ambiguous supplier case. Both arms cover the
same ten documents.

The manifest records `scope: development`, `kind: offline-stub`, and
`reserved_status: not-established`, with no independent curator. These counts
describe this fixture and its saved outputs. Live model accuracy and held-out
performance remain unmeasured.

The manifest and hashed artifacts come from fixture revision
`887952bd6099dbc3de666a6cee6e26830a8a5b0b`. The manifest retains the original
source base and scorer digest. The separate [frozen development bundle](../development/)
has thirteen documents and its own replay results.
