import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.embedding_service import (
    EmbeddingService,
    EMBEDDING_DIMENSION,
)


def main():

    print("Testing embedding generation...")

    embedding = EmbeddingService.generate_embedding(
        "Cashback offers, payment partnerships and banking rewards"
    )

    print("Embedding generated successfully!")
    print("Dimensions:", len(embedding))
    print("Expected dimensions:", EMBEDDING_DIMENSION)
    print("First five values:", embedding[:5])

    assert len(embedding) == EMBEDDING_DIMENSION

    print("Dimension validation passed!")


if __name__ == "__main__":
    main()