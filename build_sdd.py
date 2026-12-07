#!/usr/bin/env python3
"""Build the SDD PDF from Markdown using an isolated, temporary Quarto project."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
PDF_NAME = "HS2-Software-Design-Document.pdf"
SOURCE_DIRS = ("docs", "latex", "context")
INCLUDE = re.compile(r"(\{\{<\s*include\s+)(\"[^\"]+\"|'[^']+'|[^\s>]+)(\s*>\}\})")
FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})([^\r\n]*)(\r?\n)?$")
IMAGE = re.compile(r'(!\[[^\]]*\]\()([^\s)]+)(\))')


def prepare_markdown(text, source, markdown_files, image_base=None):
    """Enable Mermaid and rewrite local includes only in the generated copy.

    Keep ordinary code blocks verbatim: an include shortcode or a Mermaid
    example inside another fenced block must not become executable markup.
    """
    lines = []
    fence_char = None
    fence_length = 0
    front_matter = False

    def rewrite_include(match):
        raw = match[2]
        quoted = raw.startswith(('"', "'"))
        name = raw[1:-1] if quoted else raw
        target = (source.parent / name).resolve()
        if target.suffix != ".md":
            return match[0]
        if target not in markdown_files:
            raise ValueError(f"Missing Markdown include in {source}: {name}")
        name = name[:-3] + ".qmd"
        if quoted:
            name = raw[0] + name + raw[0]
        return match[1] + name + match[3]

    def rewrite_image(match):
        target = (source.parent / match[2]).resolve()
        if not target.is_file():
            return match[0]
        # Included Markdown is rendered relative to its enclosing chapter.
        return match[1] + Path(os.path.relpath(target, image_base or source.parent)).as_posix() + match[3]

    for index, line in enumerate(text.splitlines(keepends=True)):
        if index == 0 and line.strip() == "---":
            front_matter = True
            lines.append(line)
            continue
        if front_matter:
            lines.append(line)
            if line.strip() in {"---", "..."}:
                front_matter = False
            continue
        match = FENCE.match(line)
        if fence_char is not None:
            lines.append(line)
            if (match and match[2][0] == fence_char
                    and len(match[2]) >= fence_length and not match[3].strip()):
                fence_char = None
            continue
        if match:
            fence_char = match[2][0]
            fence_length = len(match[2])
            if match[3].strip() == "mermaid":
                line = match[1] + match[2] + "{mermaid}" + (match[4] or "")
            lines.append(line)
        else:
            # Quarto can interpret pairs of horizontal rules in included files
            # as YAML metadata. Asterisks render the same rule without ambiguity.
            if line.strip() == "---":
                line = line.replace("---", "***", 1)
            lines.append(IMAGE.sub(rewrite_image, INCLUDE.sub(rewrite_include, line)))
    return "".join(lines)


def prepare_project(root, project):
    """Copy authoring files and assets, then generate QMDs in the temporary tree."""
    config_path = root / "_quarto.yml"
    if not config_path.is_file() or not (root / "index.md").is_file():
        raise ValueError("The repository must contain _quarto.yml and index.md.")

    ignore = shutil.ignore_patterns("*_files", ".quarto", "__pycache__", ".DS_Store")
    for name in SOURCE_DIRS:
        source = root / name
        if source.is_dir():
            shutil.copytree(source, project / name, ignore=ignore)
    for source in root.glob("*.md"):
        shutil.copy2(source, project / source.name)

    sources = sorted(project.rglob("*.md"))
    markdown_files = {source.resolve() for source in sources}
    config = config_path.read_text(encoding="utf-8")
    image_bases = {}

    def register_includes(source, base, seen):
        source = source.resolve()
        if source in seen:
            return
        previous = image_bases.get(source)
        if previous is not None and previous != base:
            raise ValueError(f"Markdown included from multiple chapter directories: {source}")
        image_bases[source] = base
        for match in INCLUDE.finditer(source.read_text(encoding="utf-8")):
            target = (source.parent / match[2].strip("\"'")).resolve()
            if target in markdown_files:
                register_includes(target, base, seen | {source})

    for source in sources:
        relative = source.relative_to(project).as_posix()
        if re.search(r"(?<![\w./-])" + re.escape(relative) + r"(?![\w./-])", config):
            register_includes(source, source.parent.resolve(), set())
    for source in sources:
        generated = source.with_suffix(".qmd")
        if generated.exists():
            raise ValueError(f"Conflicting Markdown and Quarto source: {source}")
        text = prepare_markdown(source.read_text(encoding="utf-8"), source, markdown_files,
                                image_bases.get(source.resolve()))
        generated.write_text(text, encoding="utf-8")
        # Only replace known local source paths. This preserves the YAML settings
        # and comments and avoids requiring a third-party Python YAML package.
        relative = source.relative_to(project).as_posix()
        config = re.sub(
            r"(?<![\w./-])" + re.escape(relative) + r"(?![\w./-])",
            lambda _: generated.relative_to(project).as_posix(),
            config,
        )
        source.unlink()
    (project / "_quarto.yml").write_text(config, encoding="utf-8")
    return len(sources)


def find_quarto(root, requested=None):
    """Accept an explicit executable, a repo-local installation, or PATH."""
    requested = requested or os.environ.get("QUARTO_PATH")
    if requested:
        executable = shutil.which(requested)
        if executable:
            return executable
        raise ValueError(f"Quarto executable not found: {requested}")
    for name in ("quarto", "quarto.cmd", "quarto.exe"):
        local = root / ".tools" / "quarto" / "bin" / name
        if local.is_file() and os.access(local, os.X_OK):
            return str(local)
    executable = shutil.which("quarto")
    if executable:
        return executable
    raise ValueError(
        "Quarto is required to render the PDF. Install it from https://quarto.org/ "
        "or pass --quarto /path/to/quarto. See README.md for setup."
    )


def publish_pdf(source, output):
    """Replace the deliverable only after rendering and copying both succeed."""
    if not source.is_file():
        raise ValueError(f"Quarto did not produce the expected PDF: {source}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        prefix=".sdd-pdf-", suffix=".pdf", dir=output.parent, delete=False
    ) as pending:
        pending_path = Path(pending.name)
    try:
        shutil.copyfile(source, pending_path)
        os.replace(pending_path, output)
    finally:
        pending_path.unlink(missing_ok=True)


def build(root, output, quarto, keep_temp=False):
    build_dir = root / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    project = Path(tempfile.mkdtemp(prefix=".sdd-quarto-", dir=build_dir))
    try:
        count = prepare_project(root, project)
        print(f"Prepared {count} Markdown files in a temporary Quarto project.", flush=True)
        subprocess.run([quarto, "render", "--to", "pdf"], cwd=project, check=True)
        publish_pdf(project / "build" / PDF_NAME, output)
        print(f"Built {output}", flush=True)
    finally:
        if keep_temp:
            print(f"Temporary project retained at {project}", flush=True)
        else:
            shutil.rmtree(project)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quarto", help="Quarto executable (also accepts QUARTO_PATH).")
    parser.add_argument(
        "--output", type=Path, default=ROOT / "build" / PDF_NAME,
        help="Destination PDF (default: build/HS2-Software-Design-Document.pdf).",
    )
    parser.add_argument(
        "--keep-temp", action="store_true",
        help="Retain the generated project under build/ for troubleshooting.",
    )
    args = parser.parse_args(argv)
    if args.output.suffix.lower() != ".pdf":
        parser.error("--output must name a PDF file")
    try:
        quarto = find_quarto(ROOT, args.quarto)
        build(ROOT, args.output.resolve(), quarto, args.keep_temp)
    except subprocess.CalledProcessError as error:
        print(f"PDF build failed (Quarto exit status {error.returncode}).", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"PDF build failed: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("PDF build interrupted.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
