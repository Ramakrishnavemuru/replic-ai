"""Run native PDF libraries outside API threads with bounded time and output."""

import base64
import csv
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HEADINGS = {
    "Abstract": "abstract|summary",
    "Introduction": "introduction|background|research question",
    "Related Work": "related works?|prior work",
    "Literature Review": "literature (?:review|survey)",
    "Methodology": "methodology|(?:proposed )?(?:methods?|approach|framework)|materials and methods",
    "Dataset Description": "data ?sets?(?: description)?|data description|data collection|data and preparation",
    "Experimental Setup": "experimental (?:setup|design|settings|configuration)|experiments?",
    "Implementation Details": "implementation(?: details)?|reproduction code",
    "Results": "testable claims|(?:measured )?(?:experimental )?results(?: and discussion)?|evaluation(?: results)?|findings",
    "Discussion": "discussion",
    "Limitations": "limitations?(?: and research gaps?)?|threats to validity",
    "Conclusion": "conclusions?(?: and future work)?",
    "Future Work": "future (?:work|directions)",
    "References": "references|bibliography",
}


def heading(line):
    value = re.sub(
        r"^\s*(?:(?:[0-9]+(?:\.[0-9]+)*|[ivxlcdm]+|[a-z])[.)]?\s+)",
        "",
        line.strip(),
        flags=re.IGNORECASE,
    ).rstrip(".: ")
    for name, pattern in HEADINGS.items():
        if re.fullmatch(pattern, value, re.IGNORECASE) or (
            name == "Abstract" and re.match("abstract[—:–-]", value, re.IGNORECASE)
        ):
            return name
    return None


def run(path, mode, cfg, number=0, timeout=None):
    from fastapi import HTTPException

    try:
        out = subprocess.run(
            [
                sys.executable,
                "-I",
                str(Path(__file__).resolve()),
                str(path),
                mode,
                str(cfg.max_pdf_pages),
                str(number),
            ],
            env={
                k: v
                for k, v in os.environ.items()
                if k in ("PATH", "TMPDIR", "SYSTEMROOT", "TESSDATA_PREFIX")
            }
            | {"OMP_THREAD_LIMIT": "1"},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=timeout or min(cfg.process_timeout, 20),
        )
        if out.returncode:
            raise HTTPException(
                422, "PDF processing exceeded resource limits or the file is corrupt"
            )
        if mode == "preview" and out.stdout.startswith(b"\x89PNG"):
            return out.stdout
        result = json.loads(out.stdout)
        if "error" in result:
            raise HTTPException(422, result["error"])
        return result
    except subprocess.TimeoutExpired:
        raise HTTPException(408, "PDF processing timed out")
    except (ValueError, OSError):
        raise HTTPException(422, "Cannot read PDF. Check the file and parser installation.")


def clean(text):
    return re.sub(r"[^\S\n]+", " ", text.replace("\x00", "")).strip()


def layout(page):
    blocks = page.get_text("blocks", sort=True)
    mid = page.rect.width / 2
    left = [b for b in blocks if b[2] < mid + 5]
    right = [b for b in blocks if b[0] > mid - 5]
    if len(left) >= 2 and len(right) >= 2:
        # Keep full-width titles above and footnotes below a two-column body.
        top = min(b[1] for b in left + right)

        def order(b):
            return (
                0 if b[3] <= top else 1 if b[2] < mid + 5 else 2 if b[0] > mid - 5 else 3,
                b[1],
                b[0],
            )

        blocks.sort(key=order)
    return [(list(b[:4]), clean(b[4])) for b in blocks if b[6] == 0 and clean(b[4])]


def caption(blocks, bbox, kind):
    matches = []
    for rect, text in blocks:
        if re.match(kind + r"\s*[\dIVX]+", text, re.IGNORECASE):
            d = min(abs(bbox[1] - rect[3]), abs(bbox[3] - rect[1]))
            if d < 75 and min(rect[2], bbox[2]) > max(rect[0], bbox[0]):
                matches.append((d, text))
    return min(matches)[1][:1500] if matches else None


def render(page, max_side):
    import pymupdf as fitz

    scale = min(3.2, max_side / max(page.rect.width, page.rect.height))
    return page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)


def ocr(page):
    from PIL import Image, ImageOps

    pix = render(page, 2400)
    image = ImageOps.autocontrast(
        Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
    )
    buf = io.BytesIO()
    image.save(buf, "PNG")
    proc = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", "eng", "tsv"],
        input=buf.getvalue(),
        capture_output=True,
        check=True,
        timeout=40,
    )
    lines = {}
    confidence = []
    for row in csv.DictReader(
        io.StringIO(proc.stdout.decode()), delimiter="\t", quoting=csv.QUOTE_NONE
    ):
        if row.get("text", "").strip() and float(row["conf"]) >= 0:
            key = tuple(row[x] for x in ("block_num", "par_num", "line_num"))
            lines.setdefault(key, []).append(row["text"])
            confidence.append(float(row["conf"]))
    return dict(
        text="\n".join(" ".join(words) for words in lines.values()),
        confidence=round(sum(confidence) / len(confidence), 2) if confidence else None,
    )


def inspect_pdf(doc):
    meta = doc.metadata or {}
    first = doc[0].get_text("text")[:12000]
    doi = re.search(r"(?:doi\s*:\s*|doi.org/)(10\.\d{4,9}/[-._;()/:a-z0-9]+)", first, re.IGNORECASE)
    name = clean(meta.get("title") or "")
    author = clean(meta.get("author") or "")
    if name.lower() in ("untitled", "anonymous", "(anonymous)"):
        name = ""
    if author.lower() in ("anonymous", "(anonymous)", "unknown"):
        author = ""
    # Ignore running headers when the metadata has no title. Join wrapped display lines.
    if not name:
        lines = []
        for block in doc[0].get_text("dict", flags=0)["blocks"]:
            for line in block.get("lines", []):
                spans = line["spans"]
                if not spans or line["bbox"][1] > doc[0].rect.height * 0.4:
                    continue
                text = "".join(s["text"] for s in spans).strip()
                if text:
                    lines.append((max(s["size"] for s in spans), text))
        size = max((x[0] for x in lines), default=0)
        if size >= 14:
            start = next(j for j, x in enumerate(lines) if x[0] == size)
            parts = []
            for height, text in lines[start : start + 4]:
                if abs(height - size) > 0.5:
                    break
                parts.append(text)
            candidate = " ".join(parts)
            if len(candidate) > 6 and not heading(candidate):
                name = candidate
    language = doc.xref_get_key(doc.pdf_catalog(), "Lang")
    return dict(
        pages=len(doc),
        title=name[:300],
        authors=[v.strip()[:300] for v in re.split(r";|\s+and\s+", author) if v.strip()][:100],
        doi=doi.group(1).rstrip(".,").lower()[:256] if doi else None,
        language=language[1][:50] if language[0] == "string" else "",
    )


def aligned_tables(page, number, blocks):
    """Recover borderless numeric tables with aligned cells and a distinct header."""
    rows = []

    def emit():
        if len(rows) < 3 or not any(re.search(r"\d", cell) for _, v, _ in rows[1:] for cell in v):
            return
        box = [
            min(r[2][0] for r in rows),
            rows[0][2][1],
            max(r[2][2] for r in rows),
            rows[-1][2][3],
        ]
        yield dict(
            page_number=number,
            columns=rows[0][1],
            rows=[r[1] for r in rows[1:]],
            bbox=box,
            caption=caption(blocks, box, "Table"),
            warnings=["Inferred from aligned text. Check against page."],
        )

    for block in page.get_text("dict", flags=0, sort=True)["blocks"]:
        lines = block.get("lines", [])
        if (
            not 3 <= len(lines) <= 50
            or max(l["bbox"][1] for l in lines) - min(l["bbox"][1] for l in lines) > 3
        ):
            yield from emit()
            rows = []
            continue
        x = [l["bbox"][0] for l in lines]
        v = [clean("".join(s["text"] for s in l["spans"])) for l in lines]
        if rows and (
            len(x) != len(rows[0][0])
            or any(abs(a - b) > 4 for a, b in zip(x, rows[0][0]))
            or block["bbox"][1] - rows[-1][2][3] > 40
        ):
            yield from emit()
            rows = []
        if len(rows) < 10000 // len(x) and (
            rows or all(re.search(r"[A-Za-z]", cell) for cell in v)
        ):
            rows.append((x, v, block["bbox"]))
    yield from emit()


def parse(doc, path):
    import pdfplumber
    import pymupdf as fitz

    elements, tables, figures, warnings, scans = [], [], [], [], []
    current = None
    size = 0
    figure_bytes = 0
    try:
        plumber = pdfplumber.open(path)
    except Exception:
        plumber = None
        warnings.append("Table reader could not open this document.")
    for number, page in enumerate(doc, 1):
        try:
            blocks = layout(page)
        except Exception:
            blocks = []
            warnings.append(f"Page {number} text extraction failed.")
        count = sum(len(text) for _, text in blocks)
        images = page.get_image_info()
        if count < 10 or (count < 80 and images):
            scans.append(number)
        if not blocks:
            blocks = [(None, "")]
        for bbox, text in blocks:
            size += len(text)
            if size > 4_000_000 or len(elements) > 40000:
                raise ValueError
            group = []

            def append():
                elements.append(
                    dict(
                        page_number=number,
                        section=current,
                        text="\n".join(group),
                        bbox=bbox,
                        method="native",
                        warnings=[] if current else ["Section uncertain"],
                    )
                )

            for line in text.splitlines():
                title = (
                    None if line.strip().lower() == "dataset" and "\n" in text else heading(line)
                )
                if title:
                    if group:
                        append()
                        group = []
                    current = title
                group.append(line)
            append()
        if plumber:
            try:
                source = plumber.pages[number - 1]
                for table in source.find_tables()[:20]:
                    cells = table.extract()
                    if len(cells) < 2 or len(cells[0]) < 2:
                        continue
                    if len(cells) * len(cells[0]) > 10000 or len(tables) >= 250:
                        warnings.append(f"Page {number} table limit reached.")
                        break
                    ambiguous = any(v is None or v == "" for row in cells for v in row)
                    tables.append(
                        dict(
                            page_number=number,
                            columns=cells[0],
                            rows=cells[1:],
                            bbox=list(table.bbox),
                            caption=caption(blocks, table.bbox, "Table"),
                            warnings=["Empty or merged cells retained"] if ambiguous else [],
                        )
                    )
                source.close()
            except Exception:
                warnings.append(f"Page {number} table extraction failed.")
        if len(tables) < 250 and not any(t["page_number"] == number for t in tables):
            for table in aligned_tables(page, number, blocks):
                tables.append(table)
                if len(tables) >= 250:
                    break
        for image in images[:30]:
            rect = fitz.Rect(image["bbox"]) & page.rect
            if (
                rect.is_empty
                or min(rect.width, rect.height) < 30
                or rect.get_area() > page.rect.get_area() * 0.85
            ):
                continue
            try:
                scale = min(2, 1400 / max(rect.width, rect.height))
                png = page.get_pixmap(
                    matrix=fitz.Matrix(scale, scale), clip=rect, alpha=False
                ).tobytes("png")
                figure_bytes += len(png)
                if figure_bytes > 20_000_000 or len(figures) >= 100:
                    warnings.append(f"Page {number} figure limit reached.")
                    break
                figures.append(
                    dict(
                        page_number=number,
                        caption=caption(blocks, rect, r"Fig(?:ure)?\.?"),
                        bbox=list(rect),
                        png=base64.b64encode(png).decode(),
                    )
                )
            except Exception:
                warnings.append(f"Page {number} figure extraction failed.")
    if plumber:
        plumber.close()
    return dict(
        elements=elements,
        tables=tables,
        figures=figures,
        warnings=warnings,
        scans=scans,
        meta=inspect_pdf(doc),
    )


def main():
    if sys.platform != "win32":
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
        if sys.platform == "linux":
            resource.setrlimit(resource.RLIMIT_AS, (1_500_000_000, 1_500_000_000))
    import pymupdf as fitz

    fitz.TOOLS.mupdf_display_errors(False)
    fitz.TOOLS.mupdf_display_warnings(False)
    path, mode, max_pages, number = sys.argv[1:]
    with fitz.open(path) as doc:
        if not doc.is_pdf or doc.is_repaired:
            return {"error": "Invalid or corrupted PDF. Export a clean copy."}
        if doc.needs_pass or doc.is_encrypted:
            return {"error": "Password-protected PDF. Upload an authorized unlocked copy."}
        if not 1 <= len(doc) <= int(max_pages):
            return {"error": f"PDF must contain 1 to {max_pages} pages"}
        if mode == "legacy":
            from pypdf import PdfReader

            reader = PdfReader(path, strict=False)
            if reader.is_encrypted or not 1 <= len(reader.pages) <= min(100, int(max_pages)):
                return {"error": "Legacy upload requires an unlocked PDF of up to 100 pages."}
            pages = [(page.extract_text() or "").strip() for page in reader.pages]
            if not any(pages):
                return {"error": "No extractable text. Use Paper Library for OCR."}
            if sum(map(len, pages)) > 4_000_000:
                return {"error": "Document text exceeds the extraction limit."}
            return {"pages": pages}
        if mode == "preview":
            sys.stdout.buffer.write(render(doc[int(number) - 1], 1800).tobytes("png"))
            return
        if mode == "ocr":
            return ocr(doc[int(number) - 1])
        return inspect_pdf(doc) if mode == "inspect" else parse(doc, path)


if __name__ == "__main__":
    try:
        result = main()
        if result is not None:
            payload = json.dumps(result, allow_nan=False)
            if len(payload) > 60_000_000:
                raise ValueError
            print(payload)
    except Exception:
        print(
            json.dumps(
                {"error": "Unreadable or corrupt PDF, OCR failure or extraction limit exceeded."}
            )
        )
