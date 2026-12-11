"""Deterministic checks: what is still missing before we can write? No LLM calls.

The LLM only reports what the source asks for and quotes where the user's own
material answers it. Python decides whether that quote is real. If the quote is
not found we ask, which is the safe direction: a needless question costs a few
seconds, a guessed salary costs much more.
"""

import re

from context_agent.schemas import ContextAnalysis, Mode, Question

# Never interrogate the user. Questions beyond this are left out; the prompt
# already forbids stating details nobody supplied.
MAX_QUESTIONS = 3


def _normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def quote_is_supported(quote: str | None, *sources: str | None) -> bool:
    """True only if `quote` really appears (ignoring case and whitespace) in one of the sources."""
    if not quote or not quote.strip():
        return False
    needle = _normalise(quote)
    return any(source and needle in _normalise(source) for source in sources)


def find_questions(
    mode: Mode,
    instructions: str,
    profile_facts: str | None,
    analysis: ContextAnalysis,
) -> list[Question]:
    questions: list[Question] = []

    if mode is Mode.RECRUITER_REPLY and not instructions.strip():
        questions.append(
            Question(
                id="intent",
                kind="intent",
                text=(
                    f"The message says: {analysis.ask_summary}\n"
                    "What do you want to say in your reply? "
                    "(for example: interested, decline, ask about salary, ask for details)"
                ),
            )
        )

    if mode is Mode.JOB_APPLICATION and not profile_facts:
        questions.append(
            Question(
                id="profile",
                kind="profile",
                text=(
                    "No personal profile was found, so I cannot mention any experience. "
                    'Type a short background in one line, or "skip" to write without personal claims.'
                ),
            )
        )

    for index, requested in enumerate(analysis.requested_details, start=1):
        if quote_is_supported(requested.supporting_quote, profile_facts, instructions):
            continue
        questions.append(
            Question(
                id=f"detail_{index}",
                kind="detail",
                detail=requested.detail,
                text=f'The message asks for: {requested.detail}. What should I say? (or "skip" to leave it out)',
            )
        )

    return questions[:MAX_QUESTIONS]