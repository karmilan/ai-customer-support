from pydantic import BaseModel, Field, model_validator


class ResolutionConfirmationRequest(BaseModel):
    confirmed: bool
    message: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def require_message_when_not_confirmed(self):
        if not self.confirmed and (self.message is None or len(self.message.strip()) < 3):
            raise ValueError("Please tell the agent why the issue is not resolved")
        return self
