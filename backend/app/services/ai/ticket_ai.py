from pydantic import BaseModel, Field

from app.models.ticket import Ticket
from app.services.ai.llm_client import GroqClient
from app.services.ai.prompts import analysis_prompt, response_prompt


class GeneratedResponse(BaseModel):
    response: str = Field(min_length=10)


class TicketAIService:
    def __init__(self) -> None:
        self.client = GroqClient()

    async def analyze(self, ticket: Ticket, messages):
        from app.schemas.ai import TicketAnalysisResult

        result, model_name = await self.client.generate_json(
            analysis_prompt(ticket, messages),
            TicketAnalysisResult,
        )
        return result, model_name

    async def generate_response(self, ticket: Ticket, analysis, messages):
        result, model_name = await self.client.generate_json(
            response_prompt(ticket, analysis, messages),
            GeneratedResponse,
        )
        return result.response, model_name
