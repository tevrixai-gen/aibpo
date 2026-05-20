class AgentPromptBuilderService:

    @staticmethod
    async def build_prompt(
        system_prompt: str,
        retrieved_chunks: list,
        user_message: str
    ):
        knowledge_context = "\n".join(retrieved_chunks)

        return f"""
System Instructions:
{system_prompt}

Knowledge Context:
{knowledge_context}

User Message:
{user_message}

Rules:
- Never hallucinate
- Answer only from available company knowledge
- Escalate if unsure
- Follow compliance rules
"""