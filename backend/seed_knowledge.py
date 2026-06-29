from pathlib import Path

from rag import KnowledgeBase


BASE_DIR = Path(__file__).resolve().parent


def main() -> None:
    knowledge = KnowledgeBase(BASE_DIR / "data" / "knowledge.json")
    added = knowledge.add_file(BASE_DIR / "sample_ksum_knowledge.md")
    print(f"Indexed {added} chunks from sample_ksum_knowledge.md")


if __name__ == "__main__":
    main()
