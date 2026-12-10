"""Single-prompt baseline: one LLM call, no graph.

Run from the project root:  python scripts/baseline.py --mode job --source job.txt

It reuses the same prompts and schemas as the graph on purpose, so any later
difference in output comes from the graph's extra steps, not from different wording.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from context_agent.cli import MODE_FLAGS, format_result, read_source  # noqa: E402
from context_agent.config import load_settings  # noqa: E402
from context_agent.llm import create_llm  # noqa: E402
from context_agent.profile import load_profile  # noqa: E402
from context_agent.prompts import build_system_prompt, build_user_prompt  # noqa: E402
from context_agent.schemas import OUTPUT_MODELS  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=MODE_FLAGS, required=True)
    p.add_argument("--source", required=True)
    p.add_argument("--instructions", default="")
    p.add_argument("--profile-dir", default="profile")
    args = p.parse_args()

    mode = MODE_FLAGS[args.mode]
    llm = create_llm(load_settings())
    result = llm.generate(
        OUTPUT_MODELS[mode],
        build_system_prompt(mode),
        build_user_prompt(mode, read_source(args.source), args.instructions, load_profile(Path(args.profile_dir))),
    )
    print(format_result(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
