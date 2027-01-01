import argparse
import sys
from pathlib import Path
from datetime import datetime

from config import DEVICE_PROFILES
from generator import generate_planner


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate hyperlinked Supernote annual PDF planners."
    )
    parser.add_argument("--year", type=int, default=datetime.now().year)
    parser.add_argument(
        "--devices", default="all",
        choices=["all", "manta", "nomad", "a5x"],
    )
    parser.add_argument("--week-start", choices=["monday", "sunday"])
    parser.add_argument("--output-dir", default="./output")
    return parser.parse_args()


def choose_week_start() -> str:
    while True:
        answer = input("Weeks should start on Monday or Sunday? [Monday]: ").strip().lower()
        if answer in ("", "m", "mon", "monday"):
            return "monday"
        if answer in ("s", "sun", "sunday"):
            return "sunday"
        print("Please enter Monday or Sunday.")


def main() -> int:
    args = parse_args()
    if args.year < 1 or args.year > 9999:
        print("Error: --year must be between 1 and 9999.", file=sys.stderr)
        return 2

    week_start = args.week_start or choose_week_start()
    profiles = (
        list(DEVICE_PROFILES.values())
        if args.devices == "all"
        else [DEVICE_PROFILES[args.devices]]
    )
    output_dir = Path(args.output_dir).expanduser()

    for profile in profiles:
        generate_planner(profile, args.year, week_start, output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
