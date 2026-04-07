import os
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Optional

DEFAULT_DVC_BIN = "dvc"
DEFAULT_DVC_REPO = os.fspath(Path(__file__).parents[3])
DEFAULT_PROJECT_REPO = "https://github.com/iterative/example-get-started"


def pytest_report_header(config):
    pass


def pytest_generate_tests(metafunc):
    pass


@dataclass
class DVCBenchConfig:
    dataset: str = "tiny"
    dvc_repo: str = DEFAULT_DVC_REPO
    dvc_bench_repo: Optional[str] = None
    project_repo: str = DEFAULT_PROJECT_REPO
    project_rev: Optional[str] = None
    dvc_bin: str = DEFAULT_DVC_BIN
    dvc_revs: Optional[list[str]] = None
    dvc_install_deps: Optional[str] = None

    def __repr__(self):
        args = ", ".join(
            f"{f.name}={val!r}"
            for f in fields(self)
            if (val := getattr(self, f.name)) != f.default
        )
        return f"{self.__class__.__name__}({args})"


def pytest_configure(config):
    pass


def resolve_path(path):
    pass


def pytest_addoption(parser):
    pass
