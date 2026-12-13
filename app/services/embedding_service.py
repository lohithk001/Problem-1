from functools import lru_cache

from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """
    Load and cache the embedding model.

    The model is loaded only once per application process.
    """
    return SentenceTransformer(MODEL_NAME)


class EmbeddingService:

    @staticmethod
    def generate_embedding(text: str) -> list[float]:
        """
        Convert text into a normalized 384-dimensional embedding.
        """
        model = get_embedding_model()

        embedding = model.encode(
            text,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        return embedding.tolist()

    @staticmethod
    def generate_post_embedding(
        title: str,
        content: str,
        category: str,
    ) -> list[float]:

        text = f"""
        Title: {title}
        Category: {category}
        Content: {content}
        """

        return EmbeddingService.generate_embedding(text)

    @staticmethod
    def generate_agent_embedding(
        name: str,
        company_name: str,
        industry: str,
        description: str,
        interests: str,
    ) -> list[float]:

        text = f"""
        Agent: {name}
        Company: {company_name}
        Industry: {industry}
        Description: {description}
        Interests: {interests}
        """

        return EmbeddingService.generate_embedding(text)