
"""Step 5: Build and run the HR RAG assistant."""

from hr_assistant import config

from hr_assistant.agent import create_hr_agent
from hr_assistant.document_loader import load_document
from hr_assistant.llm import get_llm
from hr_assistant.splitter import split_into_chunks
from hr_assistant.tools import create_search_tool

from hr_assistant.guardrails import (
    REFUSAL_MESSAGE,
    check_input,
    check_output,
)

from hr_assistant.vector_store import (
    build_vector_store,
    get_retriever,
    load_vector_store,
    vector_store_exists,
)

from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def build_vector_store_for_document(file_path: str = config.DATA_DIR):
    """Build a new vector store or reuse an existing one."""

    if vector_store_exists():

        print(
            "Found existing Qdrant Cloud collection. "
            "Connecting to it..."
        )

        logger.info(
            "Existing Qdrant collection found. Reusing it."
        )

        return load_vector_store()

    print(
        "No Qdrant Cloud collection found. "
        "Building a new vector store..."
    )

    logger.info(
        "Building a new Qdrant Cloud collection."
    )

    # Load documents
    documents = load_document(file_path)

    if not documents:
        raise ValueError("No documents found in the data directory.")

    # Split documents into chunks
    chunks = split_into_chunks(documents)

    if not chunks:
        raise ValueError("Document splitting produced no chunks.")

    # Create and upload vector store
    vector_store = build_vector_store(chunks)

    print("Vector store successfully built and uploaded.")

    return vector_store


def build_hr_assistant(file_path: str = config.DATA_DIR):
    """Build the complete HR RAG assistant."""

    logger.info("Building HR assistant...")

    # Step 1: Build or load vector store
    vector_store = build_vector_store_for_document(file_path)

    # Step 2: Create retriever
    retriever = get_retriever(vector_store)

    # Step 3: Create search tool
    search_tool = create_search_tool(retriever)

    # Step 4: Load LLM
    llm = get_llm()

    # Step 5: Create HR agent
    agent = create_hr_agent(llm, [search_tool])

    logger.info("HR assistant is ready.")

    return agent


def ask(agent, question: str) -> str:
    """Ask a question to the HR assistant."""

    logger.info("User question: %s", question)

    # Input guardrail
    input_is_safe, _ = check_input(question)

    if not input_is_safe:
        return REFUSAL_MESSAGE

    # Invoke agent
    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": question,
                }
            ]
        }
    )

    answer = response["messages"][-1].content

    logger.info("Final answer: %s", answer)

    # Output guardrail
    output_is_safe, _ = check_output(answer)

    if not output_is_safe:
        return REFUSAL_MESSAGE

    return answer
