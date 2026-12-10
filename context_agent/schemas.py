"""Pydantic models for the agent's structured outputs.

The field descriptions are sent to the LLM as part of the schema, so they act
as instructions, not just documentation.
"""

from enum import Enum

from pydantic import BaseModel, Field


class Mode(str, Enum):
    JOB_APPLICATION = "job_application"
    RECRUITER_REPLY = "recruiter_reply"


class JobApplicationEmail(BaseModel):
    subject: str = Field(description="Email subject line. Specific and short, no clickbait.")
    recipient_email: str | None = Field(
        default=None,
        description=(
            "Recipient email address, copied exactly as written in the source. "
            "null if the source does not contain one. Never guess or construct one."
        ),
    )
    body: str = Field(description="Complete, ready-to-send email body, including greeting and sign-off.")


class RecruiterReply(BaseModel):
    body: str = Field(description="Complete, ready-to-send reply, including greeting and sign-off.")


OutputModel = JobApplicationEmail | RecruiterReply

OUTPUT_MODELS: dict[Mode, type[BaseModel]] = {
    Mode.JOB_APPLICATION: JobApplicationEmail,
    Mode.RECRUITER_REPLY: RecruiterReply,
}
