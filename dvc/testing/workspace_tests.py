import os
from typing import Union

import pytest
from funcy import first

from dvc.exceptions import URLMissingError
from dvc.repo import Repo
from dvc.repo.ls_url import ls_url, parse_external_url
from dvc.utils.fs import remove


class TestImport:
    def test_import(self, tmp_dir, dvc, workspace):
        pass

    @pytest.fixture
    def stage_md5(self):
        pass

    @pytest.fixture
    def dir_md5(self):
        pass

    def test_import_dir(self, tmp_dir, dvc, workspace, stage_md5, dir_md5):
        pass

    @pytest.fixture
    def is_object_storage(self):
        pass

    def test_import_empty_dir(self, tmp_dir, dvc, workspace, is_object_storage):
        # prefix based storage services (e.g s3) doesn't have the real concept
        # of directories. So instead we create an empty file that ends with a
        # trailing slash in order to actually support this operation
        pass


class TestImportURLVersionAware:
    def test_import_file(self, tmp_dir, dvc, remote_version_aware):
        pass

    def test_import_dir(self, tmp_dir, dvc, remote_version_aware):
        pass

    def test_import_no_download(self, tmp_dir, dvc, remote_version_aware, scm):
        pass


def match_files(fs, entries, expected):
    pass


class TestLsUrl:
    @pytest.mark.parametrize("fname", ["foo", "foo.dvc", "dir/foo"])
    def test_file(self, cloud, fname):
        pass

    def test_dir(self, cloud):
        pass

    def test_recursive(self, cloud):
        pass

    def test_nonexistent(self, cloud):
        pass


class TestGetUrl:
    def test_get_file(self, cloud, tmp_dir):
        pass

    def test_get_dir(self, cloud, tmp_dir):
        pass

    @pytest.mark.parametrize("dname", [".", "dir", "dir/subdir"])
    def test_get_url_to_dir(self, cloud, tmp_dir, dname):
        pass

    def test_get_url_nonexistent(self, cloud):
        pass


class TestToRemote:
    def test_add_to_remote(self, tmp_dir, dvc, remote, workspace):
        pass

    def test_import_url_to_remote_file(self, tmp_dir, dvc, workspace, remote):
        pass

    def test_import_url_to_remote_dir(self, tmp_dir, dvc, workspace, remote):
        pass
