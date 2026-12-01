"""Unit tests for District Court DOCX rendering and table-fixing scripts."""
import ast
import importlib.util
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = REPO_ROOT / "skills" / "_district_pleading_base"
BUILD_SCRIPT = BASE_DIR / "build_reference_docx.py"
FIX_SCRIPT = BASE_DIR / "fix_docx_tables.py"
PAIR_SCRIPT = BASE_DIR / "pair_md_to_docx.sh"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_build_reference_docx_has_no_unused_import_or_var():
    source = BUILD_SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported_names = set()
    used_names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                imported_names.add(alias.asname or alias.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            used_names.add(node.id)

    assert "WD_ALIGN_VERTICAL" not in imported_names
    unused_imports = imported_names - used_names
    assert not unused_imports, f"Unused imports: {unused_imports}"

    # Verify unused demo paragraph variable 'p =' was removed
    assigned_targets = [
        target.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        for target in node.targets
        if isinstance(target, ast.Name)
    ]
    assert "p" not in assigned_targets


def test_build_reference_docx_district_conventions(tmp_path):
    out_docx = tmp_path / "reference.docx"
    subprocess.run([sys.executable, str(BUILD_SCRIPT), str(out_docx)], check=True)
    assert out_docx.exists()

    doc = Document(str(out_docx))
    section = doc.sections[0]

    # Page numbers must be in footer (bottom center), not header
    assert section.footer._element is not None
    footer_xml = section.footer._element.xml
    header_xml = section.header._element.xml if section.header._element is not None else ""
    assert "PAGE" in footer_xml
    assert "PAGE" not in header_xml
    assert section.footer.paragraphs[0].alignment == WD_ALIGN_PARAGRAPH.CENTER

    # Heading 2 must not force 4pt letter-spacing on District Court baseline
    h2_rpr = doc.styles["Heading 2"].element.find(qn("w:rPr"))
    if h2_rpr is not None:
        assert h2_rpr.find(qn("w:spacing")) is None

    # Demo paragraphs must reflect District Court, not Bombay High Court
    all_text = "\n".join(para.text for para in doc.paragraphs)
    assert "HIGH COURT" not in all_text
    assert "WRIT PETITION" not in all_text
    assert "CIVIL JUDGE" in all_text
    assert "Statement of Facts" in all_text


def test_fix_docx_tables_applies_profiles_and_header_formatting(tmp_path):
    fix_mod = _load_module("fix_docx_tables", FIX_SCRIPT)

    sample_docx = tmp_path / "tables.docx"
    doc = Document()
    for cols in (5, 4, 3, 2):
        tbl = doc.add_table(rows=2, cols=cols)
        for idx, cell in enumerate(tbl.rows[0].cells):
            cell.text = f"H{idx + 1}"
        for idx, cell in enumerate(tbl.rows[1].cells):
            cell.text = f"V{idx + 1}"
    doc.save(str(sample_docx))

    subprocess.run([sys.executable, str(FIX_SCRIPT), str(sample_docx)], check=True)

    fixed = Document(str(sample_docx))
    assert len(fixed.tables) == 4

    for tbl in fixed.tables:
        n_cols = len(tbl.columns)
        tbl_pr = tbl._tbl.tblPr
        layouts = tbl_pr.findall(qn("w:tblLayout"))
        assert len(layouts) == 1
        assert layouts[0].get(qn("w:type")) == "fixed"

        expected_pct = fix_mod.PROFILES[n_cols]
        grid_cols = tbl._tbl.find(qn("w:tblGrid")).findall(qn("w:gridCol"))
        assert len(grid_cols) == n_cols
        for idx, gcol in enumerate(grid_cols):
            expected_twips = int((fix_mod.USABLE_WIDTH_CM * expected_pct[idx] / 100) * 567)
            assert int(gcol.get(qn("w:w"))) == expected_twips

        for cell in tbl.rows[0].cells:
            assert cell.vertical_alignment == WD_ALIGN_VERTICAL.CENTER
            for para in cell.paragraphs:
                assert para.alignment == WD_ALIGN_PARAGRAPH.CENTER
                for run in para.runs:
                    assert run.bold is True


def test_pair_md_to_docx_has_dependency_checks():
    content = PAIR_SCRIPT.read_text(encoding="utf-8")
    assert "command -v pandoc" in content
    assert "command -v python3" in content
    assert "import docx" in content
