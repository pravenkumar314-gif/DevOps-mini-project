from backend.utils.logger import logger
from backend.services.search_service import SearchService


class RetrievalAgent:

    def __init__(self):

        self.search = SearchService()

    def _build_context(self, result):

        documents = result.get("documents", [])
        metadatas = result.get("metadatas", [])

        if not documents:
            return ""

        context = []

        for doc, meta in zip(documents[0], metadatas[0]):

            context.append(
                f"""
[Source: {meta['document_name']} | Chunk {meta['chunk_id']}]

{doc}
"""
            )

        return "\n\n".join(context)

    def run(self, state):

        logger.info("=" * 60)
        logger.info("Retrieval Agent Started")

        result = self.search.search(
            state["question"]
        )

        state["resume_context"] = self._build_context(result)

        state["sources"] = result["metadatas"][0]

        logger.info(
            "Retrieved %d chunks",
            len(result["documents"][0])
        )

        logger.info("Retrieval Agent Finished")
        logger.info("=" * 60)

        return state
