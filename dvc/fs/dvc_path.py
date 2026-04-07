"""UPath implementation for DVCFileSystem.

This provides a `pathlib.Path` like interface to
work with DVCFileSystem.

Examples
--------

>>> from upath import UPath

>>> local = UPath("dvc://path/to/local/repo")
>>> https = UPath("dvc+https://github.com/iterative/example-get-started", rev="main")
>>> ssh = UPath("dvc+ssh://git@github.com:iterative/example-get-started.git")
"""

from urllib.parse import urlsplit

from upath import UPath  # ty: ignore[unresolved-import]


class DVCPath(UPath):
    @classmethod
    def _transform_init_args(cls, args, protocol, storage_options):
        pass

    def __str__(self):
        s = super().__str__()
        if url := self.storage_options.get("url"):
            return s.replace("dvc://", f"dvc+{url}", 1)
        return s

    def with_segments(self, *pathsegments):
        pass
