import inspect
import os
import shutil
import sys
from pathlib import Path
from subprocess import check_call, check_output
from typing import Optional

import pytest
from dulwich.porcelain import clone
from funcy import first
from packaging import specifiers, version

from dvc.types import StrPath


@pytest.fixture(scope="session")
def bench_config(request):
    pass


class VirtualEnv:
    def __init__(self, path: StrPath) -> None:
        self.path = Path(path)
        self.bin = self.path / ("Scripts" if os.name == "nt" else "bin")

    def create(self) -> None:
        check_call([sys.executable, "-m", "uv", "venv", self.path])  # noqa:S603

    def install(self, *packages: str) -> None:
        check_call([sys.executable, "-m", "uv", "pip", "install", *packages])  # noqa: S603

    def run(self, cmd: str, *args: str, env: Optional[dict[str, str]] = None) -> None:
        exe = self.which(cmd)
        check_call([exe, *args], env=env)  # noqa: S603

    def which(self, cmd: str) -> str:
        assert self.bin.exists()
        return shutil.which(cmd, path=self.bin) or cmd


@pytest.fixture(scope="session")
def make_dvc_venv(tmp_path_factory):
    pass


def _sanitize_venv_name(name):
    pass


@pytest.fixture(scope="session")
def dvc_venvs():
    pass


@pytest.fixture(scope="session")
def dvc_repo(tmp_path_factory, bench_config):
    pass


@pytest.fixture(scope="session")
def dvc_bench_repo(tmp_path_factory, bench_config):
    pass


@pytest.fixture(scope="session")
def make_dvc_bin(
    dvc_rev,
    dvc_venvs,
    make_dvc_venv,
    dvc_repo,
    bench_config,
    request,
):
    pass


@pytest.fixture
def dvc_bin(request, make_dvc_bin):
    pass


@pytest.fixture
def make_bench(request):
    def _make_bench(name):
        pass

    return _make_bench


@pytest.fixture
def bench_dvc(request, dvc_bin, make_bench):
    def _bench_dvc(*args, **kwargs):
        pass

    return _bench_dvc


def _pull(repo, *args):
    from dvc.exceptions import CheckoutError, DownloadError

    while True:
        try:
            return repo.pull(*args)
        except (CheckoutError, DownloadError):
            pass


@pytest.fixture
def make_dataset(request, bench_config, tmp_dir, dvc_bench_repo):
    def _make_dataset(
        dvcfile=False, files=True, cache=False, commit=False, remote=False
    ):
        pass

    return _make_dataset


@pytest.fixture
def dataset(make_dataset):
    pass


@pytest.fixture
def remote_dataset():
    pass


@pytest.fixture
def make_project(tmp_path_factory):
    def _make_project(url, rev=None):
        pass

    return _make_project


@pytest.fixture
def project(bench_config, monkeypatch, make_project):
    rev = bench_config.project_rev
    url = bench_config.project_repo

    if os.path.isdir(url):
        path = url
        assert not rev
    else:
        path = make_project(url, rev=rev)

    monkeypatch.chdir(path)
