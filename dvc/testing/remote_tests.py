import os
import shutil

import pytest

from dvc.utils.fs import remove
from dvc_data.hashfile.tree import Tree


def _check_status(status, **kwargs):
    pass


class TestRemote:
    def test(self, tmp_dir, dvc, remote):
        pass

    def test_stage_cache_push_pull(self, tmp_dir, dvc, remote):
        pass

    @pytest.mark.xfail(raises=NotImplementedError, strict=False)
    def test_pull_00_prefix(self, tmp_dir, dvc, remote, monkeypatch):
        # Related: https://github.com/treeverse/dvc/issues/6089

        pass

    @pytest.mark.xfail(raises=NotImplementedError, strict=False)
    def test_pull_no_00_prefix(self, tmp_dir, dvc, remote, monkeypatch):
        # Related: https://github.com/treeverse/dvc/issues/6244

        pass


class TestRemoteVersionAware:
    def test_file(self, tmp_dir, dvc, run_copy, remote_version_aware):
        pass

    def test_dir(self, tmp_dir, dvc, run_copy, remote_version_aware):  # noqa: PLR0915
        pass


class TestRemoteWorktree:
    def test_file(self, tmp_dir, dvc, remote_worktree):
        pass

    def test_dir(self, tmp_dir, dvc, remote_worktree):
        pass

    def test_deletion(self, tmp_dir, dvc, scm, remote_worktree):
        pass

    def test_update(self, tmp_dir, dvc, remote_worktree):
        pass
