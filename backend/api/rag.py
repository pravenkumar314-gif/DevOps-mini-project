from fastapi import APIRouter, HTTPException

from backend.utils.logger import logger

from backend.schemas.rag_schema import (
    QuestionRequest,
    QuestionResponse,
)

from agents.graph import graph


router = APIRouter(
    prefix="/rag",
    tags=["RAG"]
)


@router.post(
    "/query",
    response_model=QuestionResponse
)
def ask_question(
    request: QuestionRequest
):

    try:

        # ==================================================
        # Initial Agent State
        # ==================================================

        state = {

            "question": request.question,

            "execution_plan": [],

            "current_agent_index": 0,

            "current_agent": "",

            "agent_results": [],

            "resume_context": "",

            "jd_context": "",

            "final_answer": "",

            "sources": []

        }

        # ==================================================
        # Run Complete Agent Graph
        # ==================================================

        result = graph.invoke(
            state
        )

        # ==================================================
        # Log Result
        # ==================================================

        logger.info(
            "=" * 60
        )

        logger.info(
            "GRAPH EXECUTION COMPLETED"
        )

        logger.info(
            "Execution Plan: %s",
            result.get(
                "execution_plan",
                []
            )
        )

        logger.info(
            "Agents Executed: %s",
            [
                item.get("agent")
                for item in result.get(
                    "agent_results",
                    []
                )
            ]
        )

        logger.info(
            "Sources: %d",
            len(
                result.get(
                    "sources",
                    []
                )
            )
        )

        logger.info(
            "=" * 60
        )

        # ==================================================
        # Validate Final Answer
        # ==================================================

        final_answer = result.get(
            "final_answer",
            ""
        )

        if not final_answer:

            raise ValueError(
                "Agent workflow did not produce "
                "a final answer."
            )

        # ==================================================
        # Return API Response
        # ==================================================

        return QuestionResponse(

            question=request.question,

            answer=final_answer,

            sources=result.get(
                "sources",
                []
            )

        )

    except Exception as e:

        logger.exception(
            "RAG query failed"
        )

        raise HTTPException(

            status_code=500,

            detail=str(e)

        )
