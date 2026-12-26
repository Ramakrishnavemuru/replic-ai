"""Synthetic evidence for API and browser tests only."""

import io
import json
import httpx
import pymupdf
from PIL import Image, ImageDraw

QUOTE = "The synthetic classifier achieved 94% accuracy on Example Set."
ABSTRACT = "This synthetic document tests paper extraction with controlled evidence."


def pdf(title="Synthetic Research Study", scan=False, locked=False, score=94, extra=""):
    with pymupdf.open() as doc:
        page = doc.new_page()
        if scan:
            src = pymupdf.open()
            native = src.new_page()
            native.insert_text((50, 130), "Synthetic scanned research evidence", fontsize=25)
            page.insert_image(
                page.rect, stream=native.get_pixmap(matrix=pymupdf.Matrix(2, 2)).tobytes("png")
            )
            src.close()
        else:
            page.insert_text((40, 50), title, fontsize=18)
            page.insert_text(
                (40, 95), "Abstract\n" + ABSTRACT + "\n1. Introduction\nThis study is synthetic."
            )
            page.insert_text(
                (40, 210),
                "2. Experimental Setup\nDataset name: Example Set\nRandom seed: 27\nBatch size: 8",
            )
            if extra:
                page.insert_text((40, 320), extra)
            page = doc.new_page()
            page.insert_text((40, 55), "III. Results\n" + QUOTE.replace("94", str(score)))
            page.insert_text((40, 135), "Table 1. Results")
            for x in (40, 150, 260):
                page.draw_line((x, 150), (x, 210))
            for y in (150, 180, 210):
                page.draw_line((40, y), (260, y))
            for x, y, t in [
                (48, 170, "Method"),
                (160, 170, "Accuracy"),
                (48, 200, "=Example"),
                (160, 200, f"{score}%"),
            ]:
                page.insert_text((x, y), t)
            image = Image.new("RGB", (200, 140), "white")
            ImageDraw.Draw(image).rectangle((20, 30, 110, 130), fill="blue")
            stream = io.BytesIO()
            image.save(stream, "PNG")
            page.insert_image(pymupdf.Rect(40, 260, 240, 400), stream=stream.getvalue())
            page.insert_text((40, 425), "Figure 1. Synthetic diagram")
        doc.set_metadata({"title": title, "author": "Test Author"})
        return (
            doc.tobytes(
                encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="test-only", owner_pw="fixture"
            )
            if locked
            else doc.tobytes(no_new_id=True)
        )


def payload():
    ref = {"page_number": 2, "evidence_text": QUOTE}
    return {
        "facts": [
            {
                "field": "summary",
                "value": "The fixture compares a synthetic classifier.",
                "basis": "inferred",
                "reference": ref,
            }
        ],
        "claims": [
            dict(
                claim_text=QUOTE,
                claim_type="performance",
                algorithm="Synthetic classifier",
                dataset="Example Set",
                metric="accuracy",
                reported_value=94,
                unit="percent",
                source_references=[ref],
                testable=True,
                missing_information=["Dataset version"],
            )
        ],
    }


def provider(request):
    if request.method == "GET":
        return httpx.Response(200, json={"data": []})
    body = json.loads(request.content)
    assert "tools" not in body and "untrusted" in body["messages"][0]["content"]
    content = body["messages"][1]["content"]
    if "sources" in json.loads(content):
        data = {
            "passages": [
                {"chunk_id": k, "quote": v} for k, v in json.loads(content)["sources"].items()
            ]
        }
    elif QUOTE.replace("94", "89") in content:
        data = json.loads(json.dumps(payload()).replace("94", "89"))
    else:
        data = payload() if QUOTE in content else {"facts": [], "claims": []}
    return httpx.Response(
        200,
        json={
            "choices": [{"message": {"content": json.dumps(data)}}],
            "usage": {"total_tokens": 90},
        },
    )


def configure(app):
    llm = app.state.rag["llm"]
    llm.settings.llm_provider = "openai-compatible"
    llm.settings.llm_model = "controlled-test"
    llm.settings.llm_retries = 0
    llm.transport = httpx.MockTransport(provider)
    return llm
