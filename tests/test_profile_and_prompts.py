from pathlib import Path

from context_agent.profile import Profile, load_profile
from context_agent.prompts import build_extraction_prompts, build_system_prompt, build_user_prompt
from context_agent.schemas import Mode


def test_load_profile_reads_both_files(example_profile_dir):
    profile = load_profile(example_profile_dir)
    assert profile.facts and "FastAPI" in profile.facts
    assert profile.writing_samples and "Priya" in profile.writing_samples


def test_load_profile_missing_dir_and_none(tmp_path):
    assert load_profile(tmp_path / "nope") == Profile()
    assert load_profile(None) == Profile()


def test_load_profile_empty_file_is_none(tmp_path: Path):
    (tmp_path / "personal_profile.md").write_text("   \n")
    assert load_profile(tmp_path).facts is None


def test_user_prompt_without_profile_forbids_personal_claims():
    prompt = build_user_prompt(Mode.JOB_APPLICATION, "Some job", "", Profile())
    assert "Make no personal claims" in prompt
    assert "<writing_samples>" not in prompt


def test_user_prompt_keeps_facts_and_samples_in_separate_blocks(example_profile_dir):
    profile = load_profile(example_profile_dir)
    prompt = build_user_prompt(Mode.RECRUITER_REPLY, "Hello", "Decline", profile)
    assert prompt.index("<profile>") < prompt.index("<writing_samples>")
    assert "<instructions>\nDecline\n</instructions>" in prompt


def test_additional_info_gets_its_own_block():
    prompt = build_user_prompt(
        Mode.RECRUITER_REPLY, "Hello", "Reply", Profile(facts="Facts"), {"notice period": "30 days"}
    )
    assert "<additional_info>\n- notice period: 30 days\n</additional_info>" in prompt
    assert "<additional_info>" not in build_user_prompt(Mode.RECRUITER_REPLY, "Hello", "Reply", Profile(facts="Facts"))


def test_extraction_prompts_leave_out_writing_samples():
    system, user = build_extraction_prompts(
        Mode.RECRUITER_REPLY, "Hello", "Reply", "Notice period: 30 days."
    )
    assert "verbatim" in system
    assert "<profile>\nNotice period: 30 days.\n</profile>" in user
    assert "<writing_samples>" not in user


def test_system_prompt_forbids_unstated_attachments_and_calls():
    for mode in Mode:
        prompt = build_system_prompt(mode)
        assert "attached, linked or enclosed" in prompt
        assert "Do not accept, propose or confirm a call" in prompt


def test_system_prompt_differs_by_mode():
    assert build_system_prompt(Mode.JOB_APPLICATION) != build_system_prompt(Mode.RECRUITER_REPLY)
    assert "style guide only" in build_system_prompt(Mode.JOB_APPLICATION)