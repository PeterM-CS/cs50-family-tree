import re
import csv
from pathlib import Path
from docx import Document

# Input files
SOURCES = {
    "dad": Path("data/dad.docx"),
    "mom": Path("data/mom.docx"),
}

# Matches headers like: "2 - 3." or "2 – 3."
BLOCK_HEADER_RE = re.compile(r"^\s*(\d+)\s*[-–]\s*(\d+)\s*\.\s*$")

def normalize(text: str) -> str:
    """Collapse whitespace and trim ends so matching/parsing is more reliable."""
    return re.sub(r"\s+", " ", text).strip()

def extract_one(side: str, source_path: Path): # parts of this function were made with AI, edited by me and understood by me
    """Extract couple blocks from one docx and write raw CSV outputs."""
    if not source_path.exists():
        raise FileNotFoundError(f"Source file not found: {source_path}")

    doc = Document(str(source_path))

    # Read all paragraphs, normalize, and drop empties
    paragraphs = [normalize(p.text) for p in doc.paragraphs]
    paragraphs = [p for p in paragraphs if p]

    blocks = []
    current = None

    for line in paragraphs:
        m = BLOCK_HEADER_RE.match(line)
        if m:
            # Save previous block
            if current:
                blocks.append(current)

            left_id = int(m.group(1))
            right_id = int(m.group(2))

            # Start new block
            current = {
                "side": side,
                "left_id": left_id,
                "right_id": right_id,
                "lines": []
            }
        else:
            # Regular line inside a block
            if current:
                current["lines"].append(line)

    # Save last block
    if current:
        blocks.append(current)

    out_blocks = Path(f"data/{side}_raw_blocks.csv")
    out_lines = Path(f"data/{side}_raw_lines.csv")

    # Write block-level CSV
    with out_blocks.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["side", "left_id", "right_id", "block_text"])
        w.writeheader()
        for block in blocks:
            w.writerow({
                "side": block["side"],
                "left_id": block["left_id"],
                "right_id": block["right_id"],
                "block_text": "\n".join(block["lines"])
            })

    # Write line-level CSV
    with out_lines.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["side", "left_id", "right_id", "line_no", "line"])
        w.writeheader()
        for block in blocks:
            for i, line in enumerate(block["lines"], start=1):
                w.writerow({
                    "side": block["side"],
                    "left_id": block["left_id"],
                    "right_id": block["right_id"],
                    "line_no": i,
                    "line": line
                })

    print(f"{side}: extracted {len(blocks)} blocks → {out_blocks} and {out_lines}")

def main():
    for side, source_path in SOURCES.items():
        extract_one(side, source_path)

if __name__ == "__main__":
    main()
