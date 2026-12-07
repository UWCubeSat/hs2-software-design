# HS2 software documentation

This repository contains the HuskySat-2 software design. The SDD book uses the
Markdown under `docs/`, with its chapter order in `_quarto.yml`. The source
includes the newer component and science-algorithm documents from `main`.

## Build the SDD

Install Python 3.9+, [Quarto](https://quarto.org/docs/get-started/), a LaTeX
installation and Quarto's Mermaid browser. For a new Quarto installation:

```sh
quarto install tinytex
quarto install chrome-headless-shell
python3 build_sdd.py
```

The result is `build/HS2-Software-Design-Document.pdf`. The helper builds in a
temporary directory, converts the Markdown copies to Quarto sources, and leaves
the original files unchanged. To run the helper tests:

```sh
python3 -m unittest discover -s tests -v
```

GitHub Actions builds and tests the SDD for pushes and pull requests to `main`,
and makes the PDF available as a workflow artifact.

## Generate the command and telemetry handbook

The CTL model is in `ctl/fpp/`. Its component definitions and IDs were
reconstructed from the provided CDR handbook, including the framework entries in
the handbook. The imported table layout, descriptions, shared frame definitions,
and original source hash live in `ctl/handbook.json`. To build the dictionary and
handbook locally:

```sh
python3 -m pip install fprime-fpp==3.3.0
mkdir -p build/ctl-model
fpp-check ctl/fpp/*.fpp
fpp-to-dict -d build/ctl-model ctl/fpp/*.fpp
python3 ctl/generate_handbook.py ctl/handbook.json build/handbook --dictionary build/ctl-model/CTLTopologyDictionary.json
```

Open `build/handbook/index.html`. The output includes HTML, CSV, the presentation
data, and the generated FPP dictionary. The generator takes command, channel and
event IDs from that dictionary and checks that names, argument names and types,
command kinds, and event severities agree with the presentation data. If those
other fields change, update both sources so the documented table fields and FPP
definitions agree; CI fails on a mismatch.
Frame fields, descriptions, displayed offsets, units, and formatting live in the
presentation data because those are not fully described by FPP.

**This is a reconstructed documentation model, not the flight deployment.** The
HTML cannot recover original FPP types, topology wiring, telemetry update rules,
or event format strings. In this model, unknown enum definitions are represented
by integers, unknown composite telemetry by opaque byte arrays of the displayed
size, and event formats and framework ports are placeholders. The placeholder
framework configuration supports a standalone documentation dictionary; it is
not a substitute for the real F Prime framework configuration. Verify the model,
framing and offsets against flight software before using it operationally.

To import another HTML export, `ctl/import_handbook.py` can recover its display
data without executing the HTML. `ctl/reconstruct_fpp.py` can create a fresh model
from that data in an empty directory. Review generated types, IDs and assumptions
before replacing existing sources; these tools do not merge models or establish
flight correctness.

## Publish to GitHub Pages

In repository settings, set **Pages → Build and deployment → Source** to
**GitHub Actions**. After this workflow is merged, a push to `main` builds the SDD
and the CTL model and deploys the generated site automatically. It can also be run
manually from the **Publish documentation** workflow on `main`.

The workflow uses only this repository and the public FPP compiler; it does not
check out HS2-FSW or require a private repository token or custom variable. The
website contains the SDD at `sdd/` and the handbook at `ctl/`. It reflects the
CTL model in this repository and does not automatically track changes to FSW.
