from pathlib import Path
import re


class ProjectPaths:

    def __init__(self, base_dir):

        self.root = Path(base_dir).resolve()

        self.input = self.root / "data/input"
        self.config = self.root / "config/dynamic"
        self.output = self.root / "data/output/dynamic"
        self.legacy = self.root / "data/output/pilot"
        self.baseline = self.root / "baseline/v1.0"

    def create_run_directory(self, scenario_id, run_id):

        for value in (scenario_id, run_id):

            if not re.fullmatch(
                r"[A-Za-z0-9_-]+", value
            ):
                raise ValueError("Identificador inválido.")

        target = self.output / scenario_id / run_id

        target.mkdir(
            parents=True,
            exist_ok=False
        )

        return target
