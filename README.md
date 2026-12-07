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

## Generate the command and telemetry handbooks

The CDR handbook is reconstructed from the supplied HTML. Its recoverable table
contents, entry descriptions, shared-frame definitions, and original source hash
are stored in `ctl/handbook.json`. Generate a self-contained HTML handbook and
row-oriented CSV with:

```sh
python3 ctl/generate_handbook.py ctl/handbook.json build/handbook
```

Open `build/handbook/index.html`. To import a replacement handbook export, run
`python3 ctl/import_handbook.py /path/to/handbook.html ctl/handbook.json`, then
review the resulting data and regenerate it. The importer validates the section
layout, IDs, and table widths; it does not execute the HTML. The snapshot is a
presentation-oriented reconstruction, **not an F Prime dictionary**: hidden
source types, FPP files, packet definitions, and current flight behavior cannot
be recovered reliably from the HTML. Captured framing, offsets, and descriptions
may be provisional or outdated and need engineering review.

For a separate view of the currently built flight topology, build HS2-FSW's
FlightComputer deployment with `fprime-util generate` and `fprime-util build`:

```sh
python3 ctl/build_ctl.py /path/to/HS2-FSW/build-artifacts/Linux/FlightComputer/dict/FlightComputerTopologyDictionary.json build/ctl-live
```

Open `build/ctl-live/index.html`. This view contains the actual topology dictionary,
a catalog CSV, and entries from the built topology, including framework services.
It does not include interfaces that are only in the CDR snapshot or that have not
been instantiated. The two outputs have different sources and are not automatically
merged; review discrepancies before using either for operations.

## Publish to GitHub Pages

The `Publish reviewed documentation` workflow builds the current SDD and checks
out `UWCubeSat/HS2-FSW` `main` to build its FlightComputer dictionary. It
publishes the PDF, the reconstructed CDR snapshot, and a separate current FlightComputer CTL (including its full source dictionary). Initially
it runs only by manual dispatch on the software-design `main` branch. After the
output has been reviewed for publication, setting the `PUBLISH_DOCUMENTATION`
repository variable to `true` also enables publishing on pushes to `main`. No
Pages site is enabled by this repository change alone.

To configure it:

1. In repository settings, select **Pages → Build and deployment → GitHub Actions**.
2. Add an Actions secret named `FSW_READ_TOKEN` with read-only contents access
   to the private `UWCubeSat/HS2-FSW` and `UWCubeSat/VectorNav-SDK` repositories.
   Other private recursive submodules also need read access. The default
   `GITHUB_TOKEN` cannot read another private repository.
3. Review the full SDD and both CTL outputs, CSVs, and dictionaries, including
   star-tracker and other third-party material, against the relevant NDAs and
   publication policies. Pages for this public repository is public.
4. After the workflow is on `main`, run **Actions → Publish reviewed
   documentation → Run workflow** on `main`. To publish on later `main` pushes,
   add the repository Actions variable `PUBLISH_DOCUMENTATION` with value `true`.

The workflow uses a freshly built dictionary from FSW `main`; rerun the review
when the underlying code changes. It does not automatically publish on an FSW
push. The PDF and CTL will be available at the Pages site under `sdd/` and
`ctl/` for the CDR snapshot and `ctl-live/` for the current topology.

The recovered snapshot itself contains star-tracker entries and lives in this
public repository when committed and pushed, even if Pages is disabled. Review
it under the relevant NDA before publishing the branch or making a public PR.
