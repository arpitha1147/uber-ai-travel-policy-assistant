
import os
import re
from pathlib import Path

POLICY_DIR = Path("data/company_policy")

METADATA_MAP = {
    "travel_policy_india.txt": {"policy_type": "travel", "country": "India"},
    "travel_policy_us.txt": {"policy_type": "travel", "country": "US"},
    "airport_policy.txt": {"policy_type": "airport", "country": "All"},
    "employee_eligibility.txt": {"policy_type": "eligibility", "country": "All"},
    "expense_policy.txt": {"policy_type": "expense", "country": "All"},
    "cancellation_policy.txt": {"policy_type": "cancellation", "country": "All"},
    "approval_policy.txt": {"policy_type": "approval", "country": "All"},
}


def load_documents(policy_dir: Path = POLICY_DIR) -> list[dict]:
    """Load all .txt policy files from the given directory."""
    if not policy_dir.exists():
        raise FileNotFoundError(f"Policy directory not found: {policy_dir}")

    documents = []
    for file_path in sorted(policy_dir.glob("*.txt")):
        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError as e:
            print(f"Skipping {file_path.name}: could not read ({e})")
            continue

        if not content.strip():
            print(f"Warning: {file_path.name} is empty — skipping.")
            continue

        meta = METADATA_MAP.get(
            file_path.name, {"policy_type": "general", "country": "All"}
        )
        documents.append(
            {
                "source": file_path.name,
                "content": content,
                "metadata": {
                    "source": file_path.name,
                    "policy_type": meta["policy_type"],
                    "country": meta["country"],
                },
            }
        )
    return documents


def clean_text(text: str) -> str:
    """Normalize whitespace and line breaks while keeping headings intact."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    """Split text into overlapping character chunks."""
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start += chunk_size - overlap
    return chunks


def ingest_policies(
    policy_dir: Path = POLICY_DIR, chunk_size: int = 500, overlap: int = 100
) -> list[dict]:
    """Load, clean, attach metadata, and chunk all policy documents."""
    raw_docs = load_documents(policy_dir)

    print(f"{'Document':<32} {'Characters':>10}")
    print("-" * 44)
    all_chunks = []

    for doc in raw_docs:
        cleaned = clean_text(doc["content"])
        print(f"{doc['source']:<32} {len(cleaned):>10,}")

        pieces = chunk_text(cleaned, chunk_size=chunk_size, overlap=overlap)
        for idx, piece in enumerate(pieces):
            all_chunks.append(
                {
                    "text": piece,
                    "metadata": {
                        **doc["metadata"],
                        "chunk_index": idx,
                    },
                }
            )

    print("-" * 44)
    print(f"Total documents: {len(raw_docs)} | Total chunks: {len(all_chunks)}")
    return all_chunks


if __name__ == "__main__":
    chunks = ingest_policies()
    if chunks:
        print("\nSample chunk:")
        print(chunks[0]["metadata"])
        print(chunks[0]["text"][:200], "...")