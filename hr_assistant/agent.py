
from langchain.agents import create_agent

from hr_assistant import config
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def create_hr_agent(llm, tools):
    """Create an HR Policy Assistant agent with the provided tools."""

    logger.info("Creating HR agent with %d tools", len(tools))

    try:
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=config.SYSTEM_PROMPT
        )

        logger.info("HR agent is ready")

        return agent

    except Exception:
        logger.exception("Failed to create HR agent")
        raise
