import pytest

from dvc import api
from dvc.api import DVCFileSystem
from dvc.testing import matchers as M
from dvc.utils.fs import remove


class TestAPI:
    def test_get_url(self, tmp_dir, dvc, remote):
        pass

    def test_open(self, tmp_dir, dvc, remote):
        pass

    @pytest.mark.parametrize("clear_cache", [True, False], ids=["cache", "no_cache"])
    @pytest.mark.parametrize(
        "fs_kwargs",
        [
            {},
            {"repo": "{path}"},
            {"repo": "{path}", "rev": "{default_branch}"},
            {"repo": "file://{posixpath}"},
            {"repo": "file://{posixpath}", "rev": "{default_branch}"},
            {"url": "{path}"},  # test for backward compatibility
        ],
        ids=["current", "local", "local_rev", "git", "git_rev", "local_url"],
    )
    def test_filesystem(
        self,
        tmp_dir,
        make_tmp_dir,
        scm,
        dvc,
        remote,
        fs_kwargs,
        clear_cache,
    ):
        pass
