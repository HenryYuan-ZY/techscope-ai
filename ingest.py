"""Extract bounded narrative evidence from three registered official FY2026 disclosures."""

import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "data" / "disclosure_evidence.json"
PUBLICATION_DATES = {"L26": "2026-05-22", "D26": "2026-03-16", "H26": "2026-12-04"}


@dataclass(frozen=True)
class Recipe:
    key: str
    company: str
    source: str
    topic: str
    locator: str
    fragment: str
    opening: str
    sentences: int = 1
    claim_type: str = "issuer commentary"


RECIPES = (
    Recipe("L26-GROUP", "Lenovo", "L26", "driver", "Business Review, PDF page 3", "page=3",
           "The Group achieved strong double-digit year-on-year revenue growth across all three Business Groups"),
    Recipe("L26-IDG", "Lenovo", "L26", "driver", "Intelligent Devices Group, PDF page 3", "page=3",
           "IDG revenue increased to US$58.9 billion", 2),
    Recipe("L26-ISG", "Lenovo", "L26", "driver", "Infrastructure Solutions Group, PDF page 4", "page=4",
           "ISG delivered a record full-year revenue of US$19.2 billion"),
    Recipe("L26-AI", "Lenovo", "L26", "strategy", "Outlook and Strategic Highlights, PDF page 6", "page=6",
           "Looking ahead, the Group will continue to leverage its global scale", 2),
    Recipe("D26-ISG", "Dell", "D26", "driver", "Item 7, Results of Operations",
           "ieecfa9cdffdd430cb1da4c02ab2461d3_139", "The increase in ISG net revenue was primarily driven"),
    Recipe("D26-CSG", "Dell", "D26", "driver", "Item 7, Results of Operations",
           "ieecfa9cdffdd430cb1da4c02ab2461d3_139",
           "The increase in CSG net revenue was attributable to an increase in sales"),
    Recipe("D26-PORTFOLIO", "Dell", "D26", "strategy", "Item 1, Products and Services",
           "ieecfa9cdffdd430cb1da4c02ab2461d3_1099511629689",
           "ISG enables our customers", 2),
    Recipe("D26-AI", "Dell", "D26", "strategy", "Item 1, Products and Services",
           "ieecfa9cdffdd430cb1da4c02ab2461d3_1099511629689",
           "Given the scale and growth of our AI-optimized servers business"),
    Recipe("H26-PS", "HP Inc.", "H26", "driver", "Item 7, Personal Systems",
           "i1a17ed26632841f8b12a2e0c746799d6_61", "Personal Systems net revenue increased 14.1%", 2),
    Recipe("H26-PRINT", "HP Inc.", "H26", "driver", "Item 7, Printing",
           "i1a17ed26632841f8b12a2e0c746799d6_64", "Printing net revenue decreased 1.3%", 2),
    Recipe("H26-AI", "HP Inc.", "H26", "strategy", "Item 1, Business",
           "i1a17ed26632841f8b12a2e0c746799d6_13", "Our AI enabled portfolio includes AI PCs"),
    Recipe("L26-MIX", "Lenovo", "L26", "driver", "Financial Review, PDF page 7", "page=7",
           "When compared to last year, gross profit margin eroded"),
    Recipe("L26-PIPE", "Lenovo", "L26", "driver", "Infrastructure Solutions Group, PDF page 4", "page=4",
           "Driven by strong AI momentum across both CSP", claim_type="historical and pipeline commentary"),
    Recipe("L26-SSG", "Lenovo", "L26", "strategy", "Solutions and Services Group, PDF page 5", "page=5",
           "TruScale is a key growth driver"),
    Recipe("L26-QIRA", "Lenovo", "L26", "strategy", "Outlook, PDF page 6", "page=6",
           "In Personal AI, the Group officially rolled out", claim_type="post-year-end product event"),
    Recipe("L26-HYBRID", "Lenovo", "L26", "strategy", "Outlook, PDF page 6", "page=6",
           "Lenovo’s Hybrid AI platforms integrate private and public AI environments", claim_type="product positioning"),
)


class FilingText(HTMLParser):
    """Read text after the relevant section anchor, without executing HTML."""

    def __init__(self, fragment):
        super().__init__()
        self.fragment = fragment
        self.found = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if dict(attrs).get("id") == self.fragment:
            self.found = True
        if self.found and tag in {"p", "div", "tr", "td", "br"}:
            self.parts.append(" ")

    def handle_data(self, data):
        if self.found:
            self.parts.append(data)


def normalized(text):
    text = " ".join(text.split())
    text = re.sub(r"(?<=\w)(?: +-| *- +)(?=\w)", "-", text)
    return re.sub(r" +([.,;:])", r"\1", text)


def extract_excerpt(document, recipe):
    if recipe.fragment.startswith("page="):
        from pypdf import PdfReader

        page = int(recipe.fragment.split("=")[1])
        text = PdfReader(BytesIO(document)).pages[page - 1].extract_text()
    else:
        parser = FilingText(recipe.fragment)
        parser.feed(document.decode("utf-8"))
        if not parser.found:
            raise ValueError(f"{recipe.key}: source section missing")
        text = "".join(parser.parts)
    text = normalized(text)
    # Restrict the match to the opening of a sentence within the located section.
    opening = re.search(r"(?<!\w)" + re.escape(recipe.opening), text, re.IGNORECASE)
    if opening is None:
        raise ValueError(f"{recipe.key}: expected text missing")
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text[opening.start():], maxsplit=recipe.sentences)
    excerpt = " ".join(sentences[:recipe.sentences])
    if len(excerpt) > 650 or not excerpt.endswith((".", "!", "?")):
        raise ValueError(f"{recipe.key}: excerpt boundary changed")
    return excerpt


def write_corpus(cache, output, offline=False):
    with (ROOT / "data" / "sources.csv").open(encoding="utf-8", newline="") as stream:
        sources = {row["source_id"]: row for row in csv.DictReader(stream)}
    cache.mkdir(parents=True, exist_ok=True)
    documents = {}
    for source_id in dict.fromkeys(recipe.source for recipe in RECIPES):
        base = sources[source_id]["income_url"].split("#", 1)[0]
        path = cache / f"{source_id}{'.pdf' if base.endswith('.pdf') else '.html'}"
        if offline:
            documents[source_id] = path.read_bytes()
        else:
            request = Request(base, headers={"User-Agent": "TechScope AI public filing research research@techscope.example"})
            with urlopen(request, timeout=40) as response:
                documents[source_id] = response.read(32_000_001)
            if len(documents[source_id]) > 32_000_000:
                raise ValueError(f"{source_id}: disclosure exceeds the input limit")
            path.write_bytes(documents[source_id])

    evidence = []
    for recipe in RECIPES:
        source = sources[recipe.source]
        document = documents[recipe.source]
        base = source["income_url"].split("#", 1)[0]
        evidence.append({
            "id": recipe.key, "company": recipe.company, "fy": 2026, "topic": recipe.topic,
            "source": source["title"], "locator": recipe.locator,
            "url": f"{base}#{recipe.fragment}", "document_sha256": sha256(document).hexdigest(),
            "excerpt": extract_excerpt(document, recipe),
            "published": PUBLICATION_DATES[recipe.source], "claim_type": recipe.claim_type,
            "update_status": "verified filing snapshot",
        })
    identities = {(row["document_sha256"], row["excerpt"].casefold()) for row in evidence}
    if len(identities) != len(evidence) or len({row["id"] for row in evidence}) != len(evidence):
        raise ValueError("Duplicate evidence ID or excerpt. Review the extraction recipes before replacing the snapshot.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(evidence, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    temporary.replace(output)
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / ".research" / "filings")
    parser.add_argument("--output", type=Path, default=CORPUS)
    parser.add_argument("--offline", action="store_true", help="Read the cached official source files")
    args = parser.parse_args()
    rows = write_corpus(args.cache, args.output, args.offline)
    print(f"Extracted {len(rows)} cited excerpts from {len({row['source'] for row in rows})} official disclosures.")
