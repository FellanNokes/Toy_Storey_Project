import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

STEPS = [
    ("Generate data", ["uv", "run", "create_data.py"], ROOT / "data_generation"),
    ("Load raw data with dlt", ["uv", "run", "python", "pipeline.py"], ROOT / "ingestion"),
    ("Install dbt packages", ["uv", "run", "dbt", "deps"], ROOT / "dbt_core"),
    ("Build dbt models", ["uv", "run", "dbt", "build"], ROOT / "dbt_core"),
]

# Known, harmless warnings from the Snowflake connector used by dlt and dbt.
# Only these two are hidden, every other warning is still shown.
QUIET_WARNINGS = ",".join(
    [
        "ignore::FutureWarning:snowflake.connector.connection._connection",
        "ignore::UserWarning:snowflake.connector._internal.decorators",
    ]
)


def main():
    parser = argparse.ArgumentParser(description="Generate data, load it with dlt and build it with dbt.")
    parser.add_argument("--clean", action="store_true", help="Generate clean data without the dirty data step")
    args = parser.parse_args()

    env = os.environ.copy()
    env["PYTHONWARNINGS"] = QUIET_WARNINGS
    if args.clean:
        env["DIRTY_DATA"] = "off"

    for name, command, cwd in STEPS:
        print(f"\n=== {name} ===")
        if subprocess.run(command, cwd=cwd, env=env).returncode != 0:
            sys.exit(f"Step failed: {name}")

    print("\nPipeline done. Start the API and dashboard to see the result.")


if __name__ == "__main__":
    main()
