# LedgerLens · Invoice exception workbench

Can a passing check on an old invoice close a case after the file changes? LedgerLens binds each verdict to a submission version and a hash of the staged row. Only a fresh pass for the current version lets an operator resolve the case. Payment authorization stays outside this workflow.

[See the two versions](https://youzaina.fr/#run-ledgerlens) · [Inspect the resolution tests](tests/test_case_lifecycle.py) · [Read the architecture](docs/architecture.md)

## Follow one synthetic invoice

| Step | Evidence for INV-001 | Case |
| --- | --- | --- |
| 1. Submit [version 1](fixtures/missing_amount.csv) | The EUR amount is empty. The completeness check fails. | Open |
| 2. Submit [version 2](fixtures/corrected_amount.csv) | The amount is now 123.45 EUR. The previous verdict belongs to version 1. | Open |
| 3. Check version 2 and select **Resolve** | The passing verdict matches both the current version and the staged row. | Resolved |

**What if the invoice changes after it passes?** Pause before selecting **Resolve**. In a copy of the corrected CSV, change 123.45 to 123.46 and upload it as version 3. The case now shows the previous check on version 2. A direct attempt to resolve returns `stale-version`. Check version 3 and the case stays open until you explicitly resolve it. The [three submission test](tests/test_resolve_journey.py) verifies the refusal and the final run ID.

Three runtime logins separate intake, checks and audit writes. A fourth login belongs to the database owner for setup and maintenance. [PostgreSQL permissions and isolation](docs/architecture.md#database-permissions) cover both local and invitation only use.

For the PDF example, start with the [correction workflow](docs/pdf-review.md) or [saved comparison](docs/COMPARISON.md). The scores describe authored examples. They do not measure accuracy on unseen invoices. To view the static HTML after cloning, open `site/index.html` and `site/report.html` in a browser. Neither page needs an account or a backend.

## Quick start

Use Python 3.12+, `uv`, Make, and a checkout of the
[Airflow governance core at its supported revision](docs/local-development.md#tested-core-revision).
Run these commands from the repository root:

```bash
make setup CORE=/path/to/airflow-dq-agent
make db                                 # terminal 1: local PostgreSQL
```

In a second terminal, from the same directory:

```bash
make run                                # http://127.0.0.1:8101
```

Open the application and follow the
[PDF correction journey](docs/pdf-review.md#pdf-correction-and-resolution), or
upload `fixtures/missing_amount.csv`, run checks, upload
`fixtures/corrected_amount.csv`, run fresh checks, and select **Resolve**.

For upgrades, role settings and troubleshooting, see [local development](docs/local-development.md).

## Development checks

```bash
make browser-install
make check CORE=/path/to/airflow-dq-agent
```

The suite uses real PostgreSQL, Chromium and the installed core. Setup and checks
must select the same core checkout. See [verification](docs/local-development.md#verification).

## Boundaries

- The default application is a localhost synthetic demo without sign-in.
- PDF review retains original files and extraction history in the local database;
  hosted PDF intake is disabled. CSV uploads retain normalized fields.
- Resolution records a successful check of the current submission.
- The ordinary application and offline replay make no live extraction-model calls.
- Scanned PDFs are refused; OCR is unsupported. Held-out model accuracy and
  hosted application acceptance remain unverified.

LedgerLens ships as `invoice-triage` and imports as `invoice_triage`.
The repository name remains `invoice-exception-workbench`.

## Guides

| Guide | Details |
| --- | --- |
| [Documentation index](docs/README.md) | Navigation and domain terms |
| [Local development](docs/local-development.md) | Setup, upgrades, supported core and environment settings |
| [PDF review](docs/pdf-review.md) | Confirmation, correction, resolution and extraction limits |
| [Architecture](docs/architecture.md) | Data flow, restricted roles and evidence binding |
| [Experiments](docs/experiments.md) | Offline commands and finite model experiments |
| [Comparison](docs/COMPARISON.md) | Saved outputs, report meaning and provenance |
| [Hosted demo](docs/hosted-demo.md) | Invitation-only deployment preparation |
