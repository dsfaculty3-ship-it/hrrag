
"""Step 4: Store chunk embeddings in Qdrant Cloud."""

from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

from hr_assistant import config
from hr_assistant.embeddings import get_embeddings_model
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def build_vector_store(chunks):
    """Embed documents and upload them to Qdrant Cloud."""

    if not chunks:
        raise ValueError("No document chunks available to store.")

    logger.info(
        "Embedding %d chunks and uploading to Qdrant collection '%s'...",
        len(chunks),
        config.QDRANT_COLLECTION_NAME,
    )

    embeddings_model = get_embeddings_model()

    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings_model,
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )

    logger.info(
        "Successfully uploaded documents to Qdrant collection '%s'",
        config.QDRANT_COLLECTION_NAME,
    )

    return vector_store


def load_vector_store():
    """Connect to an existing Qdrant Cloud collection."""

    logger.info(
        "Connecting to Qdrant collection '%s'",
        config.QDRANT_COLLECTION_NAME,
    )

    embeddings_model = get_embeddings_model()

    vector_store = QdrantVectorStore.from_existing_collection(
        embedding=embeddings_model,
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )

    return vector_store


def vector_store_exists() -> bool:
    """Check whether the Qdrant collection exists."""

    client = QdrantClient(
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
    )

    try:
        return client.collection_exists(
            config.QDRANT_COLLECTION_NAME
        )
    finally:
        client.close()


def get_retriever(vector_store, k: int = config.TOP_K_RESULTS):
    """Create a retriever for similarity search."""

    logger.info("Creating retriever with top_k=%d", k)

    return vector_store.as_retriever(
        search_kwargs={"k": k}
    )
