from context_agent.gaps import MAX_QUESTIONS, find_questions, quote_is_supported
from context_agent.schemas import ContextAnalysis, Mode, RequestedDetail

PROFILE = "Backend developer.\nNotice period: 30 days.\nSkills: Python, FastAPI."


def analysis(*details: RequestedDetail) -> ContextAnalysis:
    return ContextAnalysis(ask_summary="Recruiter asks for a call.", requested_details=list(details))


def test_quote_must_really_appear():
    assert quote_is_supported("Notice period: 30 days.", PROFILE)
    assert quote_is_supported("notice   period:\n30 DAYS", PROFILE)  # case and whitespace are ignored
    assert not quote_is_supported("Notice period: 60 days", PROFILE)  # a made-up quote is rejected
    assert not quote_is_supported(None, PROFILE)
    assert not quote_is_supported("   ", PROFILE)
    assert not quote_is_supported("Notice period", None, "")


def test_quote_can_come_from_instructions():
    assert quote_is_supported("I can join in two weeks", PROFILE, "Say I can join in two weeks.")


def test_reply_without_instructions_asks_for_intent():
    questions = find_questions(Mode.RECRUITER_REPLY, "  ", PROFILE, analysis())
    assert [q.id for q in questions] == ["intent"]
    assert "Recruiter asks for a call." in questions[0].text


def test_reply_with_instructions_and_nothing_requested_asks_nothing():
    assert find_questions(Mode.RECRUITER_REPLY, "Decline politely.", PROFILE, analysis()) == []


def test_job_without_profile_asks_for_background():
    questions = find_questions(Mode.JOB_APPLICATION, "", None, analysis())
    assert [q.kind for q in questions] == ["profile"]


def test_job_with_profile_does_not_ask_for_background():
    assert find_questions(Mode.JOB_APPLICATION, "", PROFILE, analysis()) == []


def test_supported_detail_is_not_asked():
    detail = RequestedDetail(detail="notice period", supporting_quote="Notice period: 30 days.")
    assert find_questions(Mode.RECRUITER_REPLY, "Interested.", PROFILE, analysis(detail)) == []


def test_unsupported_or_fabricated_detail_is_asked():
    missing = RequestedDetail(detail="expected CTC", supporting_quote=None)
    fake_quote = RequestedDetail(detail="notice period", supporting_quote="Notice period: 90 days")
    questions = find_questions(Mode.RECRUITER_REPLY, "Interested.", PROFILE, analysis(missing, fake_quote))
    assert [q.detail for q in questions] == ["expected CTC", "notice period"]
    assert all(q.kind == "detail" for q in questions)


def test_questions_are_capped_and_ordered():
    details = [RequestedDetail(detail=f"item {i}") for i in range(5)]
    questions = find_questions(Mode.RECRUITER_REPLY, "", PROFILE, analysis(*details))
    assert len(questions) == MAX_QUESTIONS
    assert questions[0].kind == "intent"  # intent comes first