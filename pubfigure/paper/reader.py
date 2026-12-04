from pathlib import Path
import hashlib

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def read_manuscript(path):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".rst"}:
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".docx":
        from docx import Document
        doc = Document(path)
        blocks = []
        for p in doc.paragraphs:
            if p.text.strip(): blocks.append(p.text.strip())
        for table in doc.tables:
            for row in table.rows:
                blocks.append("\t".join(cell.text.strip() for cell in row.cells))
        return "\n".join(blocks)
    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    raise ValueError(f"Unsupported manuscript format: {suffix}")

def extract_docx_tables(path, output_dir):
    path = Path(path)
    if path.suffix.lower() != ".docx":
        return []
    from docx import Document
    import pandas as pd
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    doc = Document(path); files = []
    for i, table in enumerate(doc.tables, start=1):
        rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
        if len(rows) < 2: continue
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        header = rows[0]
        if len(set(header)) != len(header) or any(not h for h in header):
            header = [h if h else f"column_{j+1}" for j, h in enumerate(header)]
            seen = {}; clean = []
            for h in header:
                seen[h] = seen.get(h, 0) + 1
                clean.append(h if seen[h] == 1 else f"{h}_{seen[h]}")
            header = clean
        df = pd.DataFrame(rows[1:], columns=header)
        f = out / f"docx_table_{i:02d}.csv"
        df.to_csv(f, index=False); files.append(str(f))
    return files
