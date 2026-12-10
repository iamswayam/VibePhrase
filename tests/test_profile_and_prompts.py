from pathlib import Path

from context_agent.profile import Profile, load_profile
from context_agent.prompts import build_system_prompt, build_user_prompt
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


def test_system_prompt_differs_by_mode():
    assert build_system_prompt(Mode.JOB_APPLICATION) != build_system_prompt(Mode.RECRUITER_REPLY)
    assert "style guide only" in build_system_prompt(Mode.JOB_APPLICATION)
