"""Render a private copy of a PPTX for review. Needs Poppler and Keynote or LibreOffice."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from unicodedata import normalize
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER

KEYNOTE = '''
on run args
    set src to POSIX file (item 1 of args)
    set dest to POSIX file (item 2 of args)
    tell application "Keynote"
        with timeout of 150 seconds
            set d to open src
            if d is missing value then error "Keynote could not import the input PPTX"
            try
                export d to dest as PDF
            on error msg number n
                close d saving no
                error msg number n
            end try
            close d saving no
        end timeout
    end tell
end run
'''


def run(*args):
    return subprocess.run(list(map(str, args)), check=True, capture_output=True,
                          text=True, timeout=200).stdout


def compact(text):
    return "".join(normalize("NFKC", text).split()).casefold()


def audit_slide(slide, width, height, visible_text, nr):
    flags = []
    visible = compact(visible_text)
    notes = ""
    if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
        notes = slide.notes_slide.notes_text_frame.text
    if not re.search(r"[\u3400-\u9fff]", notes):
        flags.append("Chinese notes missing or require manual verification")
    editable_text = 0
    def inspect(shapes, top_level=True):
        nonlocal editable_text
        for s in shapes:
            if s.is_placeholder and s.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER:
                continue
            if top_level and None not in (s.left, s.top, s.width, s.height):
                # Ignore subpixel rounding; grouped child coordinates use another frame.
                if min(s.left, s.top, width-s.left-s.width, height-s.top-s.height) < -9525:
                    flags.append(f"Check object extending beyond canvas: {s.name}")
            if s.shape_type == MSO_SHAPE_TYPE.GROUP:
                inspect(s.shapes, False)
            elif s.has_text_frame:
                for p in s.text_frame.paragraphs:
                    phrase = compact(p.text)
                    if phrase:
                        editable_text += 1
                    if len(phrase) > 3 and phrase not in visible:
                        flags.append(f"Compare source text with rendered page: {p.text[:90]}")
    inspect(slide.shapes)
    if not editable_text:
        flags.append("No editable text detected; verify slide composition")
    return {"slide": nr, "editable_paragraphs": editable_text, "review": flags}


def render(deck_path, out, engine):
    deck = Presentation(deck_path)
    declares_notes = deck.part._element.find(qn("p:notesMasterIdLst")) is not None
    has_notes_master = any(r.reltype == RT.NOTES_MASTER for r in deck.part.rels.values())
    if engine == "keynote" and has_notes_master and not declares_notes:
        raise ValueError("Missing p:notesMasterIdLst: rebuild with figures.new_deck() "
                         "or declare the existing notes-master relationship in the generating source")
    if out.exists() and any(out.iterdir()):
        raise ValueError("Use a new or empty review directory to avoid mixing render runs")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out, prefix="render-") as temp:
        tmp = Path(temp)
        src = tmp / "review.pptx"
        shutil.copyfile(deck_path, src)
        pdf = tmp / "review.pdf"
        if engine == "keynote":
            # On a developer Mac, isolate Keynote from any open research deck or modal.
            has_compiler = shutil.which("xcode-select") and subprocess.run(
                ["xcode-select", "-p"], capture_output=True).returncode == 0
            if has_compiler and shutil.which("clang"):
                helper = tmp / "keynote-export"
                run("clang", "-fobjc-arc", "-fblocks", "-framework", "Cocoa",
                    "-framework", "ScriptingBridge", Path(__file__).with_name("keynote_export.m"),
                    "-o", helper)
                run(helper, src, pdf)
            else:
                script = tmp / "export.applescript"
                script.write_text(KEYNOTE)
                run("osascript", script, src, pdf)
        else:
            run("soffice", "-env:UserInstallation=" + (tmp/"profile").as_uri(),
                "--headless", "--convert-to", "pdf", "--outdir", tmp, src)
        count = re.search(r"^Pages:\s+(\d+)", run("pdfinfo", pdf), re.M)
        if not count or int(count[1]) != len(deck.slides):
            raise ValueError("PDF page count differs from the PPTX; inspect hidden slides or export options")
        run("pdftoppm", "-r", "120", "-png", pdf, tmp / "slide")
        pages = sorted(tmp.glob("slide-*.png"), key=lambda p: int(p.stem.split("-")[-1]))
        if len(pages) != len(deck.slides):
            raise ValueError("Missing rasterized pages")
        results = []
        for i, (slide, png) in enumerate(zip(deck.slides, pages), 1):
            visible = run("pdftotext", "-layout", "-f", i, "-l", i, pdf, "-")
            results.append(audit_slide(slide, deck.slide_width, deck.slide_height, visible, i))
            shutil.copyfile(png, out / f"slide-{i:03}.png")
        shutil.copyfile(pdf, out / "preview.pdf")
        report = {"engine": engine, "slide_count": len(results), "slides": results}
        (out/"review.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
        return sum(len(s["review"]) for s in results)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pptx", type=Path)
    p.add_argument("review_dir", type=Path)
    p.add_argument("--engine", choices=["keynote", "libreoffice"], required=True)
    args = p.parse_args()
    try:
        n = render(args.pptx.resolve(), args.review_dir.resolve(), args.engine)
    except subprocess.CalledProcessError as exc:
        p.exit(1, f"{exc.cmd[0]} failed: {exc.stderr or exc.stdout}\n")
    print(f"{n} review flags. Inspect every rendered page.")
    raise SystemExit(2 if n else 0)
