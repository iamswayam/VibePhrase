"""Pydantic models for structured outputs.

The field descriptions are sent to the LLM as part of the schema, so they act
as instructions, not just documentation.
"""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Mode(str, Enum):
    JOB_APPLICATION = "job_application"
    RECRUITER_REPLY = "recruiter_reply"


# ---- Final outputs -------------------------------------------------------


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


# ---- Context analysis (step 2) -------------------------------------------


class RequestedDetail(BaseModel):
    detail: str = Field(
        description="Short name of a personal fact the source asks the user to provide, e.g. 'current CTC' or 'notice period'."
    )
    supporting_quote: str | None = Field(
        default=None,
        description=(
            "A verbatim excerpt, copied exactly, from <profile> or <instructions> that provides this detail. "
            "null if neither provides it. Never paraphrase and never guess."
        ),
    )


class ContextAnalysis(BaseModel):
    ask_summary: str = Field(description="One sentence: what the source asks of the user or proposes.")
    requested_details: list[RequestedDetail] = Field(
        default_factory=list,
        description="Personal facts the source asks the user to provide. Do not list attachments or documents.",
    )


class Question(BaseModel):
    """One follow-up question for the user. Built by plain Python, not by the LLM."""

    id: str
    kind: Literal["intent", "profile", "detail"]
    text: str
    detail: str | None = None