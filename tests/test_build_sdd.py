"""Checks for the temporary build, including failure and source preservation."""

from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import build_sdd


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="hs2-build-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.write("index.md", "# Introduction\n")
        self.write("_quarto.yml", "project:\n  type: book\n  output-dir: build\n"
                   "book:\n  output-file: HS2-Software-Design-Document\n"
                   "  chapters:\n    - index.md\n    - docs/Assembly.md\n")
        self.write("docs/Assembly.md", '{{< include "Component.md" >}}\n')
        self.write("docs/Component.md", "# Component\n\n```mermaid\nflowchart TD\n"
                   "    App --> Driver\n```\n\n![Diagram](images/topology.png)\n")
        self.write("docs/images/topology.png", "unchanged image bytes")
        self.write("latex/preamble.tex", "% settings\n")

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()
                and "build" not in p.relative_to(self.root).parts}

    def test_prepare_converts_includes_mermaid_and_config_without_changing_sources(self):
        self.write("docs/Component_files/stale.png", "old generated image")
        before = self.snapshot()
        project = self.root / "build" / "project with spaces"
        project.mkdir(parents=True)
        self.assertEqual(build_sdd.prepare_project(self.root, project), 3)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(list(project.rglob("*.md")), [])
        self.assertEqual((project / "docs/Assembly.qmd").read_text(),
                         '{{< include "Component.qmd" >}}\n')
        text = (project / "docs/Component.qmd").read_text()
        self.assertIn("```{mermaid}", text)
        self.assertIn("![Diagram](images/topology.png)", text)
        self.assertIn("- docs/Assembly.qmd", (project / "_quarto.yml").read_text())
        self.assertEqual((project / "docs/images/topology.png").read_bytes(),
                         (self.root / "docs/images/topology.png").read_bytes())
        self.assertTrue((project / "latex/preamble.tex").is_file())
        self.assertFalse((project / "docs/Component_files").exists())

    def test_nested_code_examples_are_preserved(self):
        text = ("````markdown\n```mermaid\nflowchart TD\n```\n"
                "{{< include nonexistent.md >}}\n````\n")
        self.assertEqual(build_sdd.prepare_markdown(text, self.root / "index.md", set()),
                         text)

    def test_missing_include_is_reported(self):
        with self.assertRaisesRegex(ValueError, "Missing Markdown include"):
            build_sdd.prepare_markdown("{{< include missing.md >}}\n",
                                       self.root / "index.md", set())

    def test_horizontal_rules_do_not_become_quarto_metadata(self):
        text = '---\ntitle: Example\n---\n# Heading\n---\nText\n---\n```\n---\n```\n'
        result = build_sdd.prepare_markdown(text, self.root / "index.md", set())
        self.assertEqual(result, '---\ntitle: Example\n---\n# Heading\n***\nText\n***\n```\n---\n```\n')

    def test_included_images_resolve_from_chapter_directory(self):
        self.write("docs/Assembly.md", '{{< include nested/Component.md >}}\n')
        self.write("docs/nested/Component.md", '![Diagram](images/topology.png)\n')
        self.write("docs/nested/images/topology.png", "image")
        project = self.root / "build" / "project"
        project.mkdir(parents=True)
        build_sdd.prepare_project(self.root, project)
        self.assertIn('![Diagram](nested/images/topology.png)',
                      (project / "docs/nested/Component.qmd").read_text())

    def test_tilde_fences_crlf_and_existing_quarto_fences(self):
        text = "~~~mermaid\r\nflowchart TD\r\n~~~\r\n```{mermaid}\nflowchart TD\n```\n"
        result = build_sdd.prepare_markdown(text, self.root / "index.md", set())
        self.assertTrue(result.startswith("~~~{mermaid}\r\n"))
        self.assertIn("```{mermaid}\n", result)

    def test_success_publishes_pdf_and_cleans_up(self):
        before = self.snapshot()
        output = self.root / "build" / build_sdd.PDF_NAME

        def render(command, cwd, check):
            self.assertEqual(command, ["quarto", "render", "--to", "pdf"])
            self.assertTrue(check)
            target = cwd / "build" / build_sdd.PDF_NAME
            target.parent.mkdir()
            target.write_bytes(b"%PDF-test")

        with patch("build_sdd.subprocess.run", side_effect=render):
            build_sdd.build(self.root, output, "quarto")
        self.assertEqual(output.read_bytes(), b"%PDF-test")
        self.assertEqual(list((self.root / "build").glob(".sdd-*")), [])
        self.assertEqual(self.snapshot(), before)

    def test_failure_keeps_old_pdf_and_cleans_up(self):
        output = self.write("build/" + build_sdd.PDF_NAME, "previous PDF")
        with patch("build_sdd.subprocess.run",
                   side_effect=subprocess.CalledProcessError(7, "quarto")):
            with self.assertRaises(subprocess.CalledProcessError):
                build_sdd.build(self.root, output, "quarto")
        self.assertEqual(output.read_text(), "previous PDF")
        self.assertEqual(list((self.root / "build").glob(".sdd-*")), [])

    def test_keep_temp_retains_failed_project_for_debugging(self):
        with patch("build_sdd.subprocess.run",
                   side_effect=subprocess.CalledProcessError(7, "quarto")):
            with self.assertRaises(subprocess.CalledProcessError):
                build_sdd.build(self.root, self.root / "build" / build_sdd.PDF_NAME,
                                "quarto", keep_temp=True)
        projects = list((self.root / "build").glob(".sdd-quarto-*"))
        self.assertEqual(len(projects), 1)
        self.assertTrue((projects[0] / "index.qmd").is_file())

    def test_missing_pdf_does_not_replace_existing_deliverable(self):
        output = self.write("build/" + build_sdd.PDF_NAME, "previous PDF")
        with patch("build_sdd.subprocess.run"):
            with self.assertRaisesRegex(ValueError, "did not produce"):
                build_sdd.build(self.root, output, "quarto")
        self.assertEqual(output.read_text(), "previous PDF")
        self.assertEqual(list((self.root / "build").glob(".sdd-*")), [])


if __name__ == "__main__":
    unittest.main()
