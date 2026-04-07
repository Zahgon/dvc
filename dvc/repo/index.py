import logging
import time
from collections import defaultdict
from collections.abc import Iterable, Iterator
from functools import partial
from itertools import chain
from typing import TYPE_CHECKING, Any, Callable, NamedTuple, Optional, Union

from funcy.debug import format_time

from dvc.dependency import ParamsDependency
from dvc.fs import LocalFileSystem
from dvc.fs.callbacks import DEFAULT_CALLBACK
from dvc.log import logger
from dvc.utils.objects import cached_property

if TYPE_CHECKING:
    from networkx import DiGraph
    from pygtrie import Trie
    from typing_extensions import Self

    from dvc.dependency import Dependency
    from dvc.fs.callbacks import Callback
    from dvc.output import Output
    from dvc.repo import Repo
    from dvc.repo.stage import StageInfo
    from dvc.stage import Stage
    from dvc.types import TargetType
    from dvc_data.hashfile.db import HashFileDB
    from dvc_data.hashfile.hash_info import HashInfo
    from dvc_data.index import DataIndex, DataIndexKey, DataIndexView
    from dvc_objects.fs.base import FileSystem


logger = logger.getChild(__name__)
ObjectContainer = dict[Optional["HashFileDB"], set["HashInfo"]]


def log_walk(seq):
    for root, dirs, files in seq:
        start = time.perf_counter()
        yield root, dirs, files
        duration = format_time(time.perf_counter() - start)
        logger.trace("%s in collecting stages from %s", duration, root)


def collect_files(
    repo: "Repo", onerror: Optional[Callable[[str, Exception], None]] = None
):
    """Collects all of the stages present in the DVC repo.

    Args:
        onerror (optional): callable that will be called with two args:
            the filepath whose collection failed and the exc instance.
            It can report the error to continue with the collection
            (and, skip failed ones), or raise the exception to abort
            the collection.
    """
    from dvc.dvcfile import is_valid_filename
    from dvc.exceptions import DvcException
    from dvc.utils import relpath

    scm = repo.scm
    fs = repo.fs
    sep = fs.sep
    outs: set[str] = set()

    is_local_fs = isinstance(fs, LocalFileSystem)

    def is_ignored(path: str) -> bool:
        # apply only for the local fs
        return is_local_fs and scm.is_ignored(path)

    def is_dvcfile_and_not_ignored(root: str, file: str) -> bool:
        pass

    def is_out_or_ignored(root: str, directory: str) -> bool:
        dir_path = f"{root}{sep}{directory}"
        # trailing slash needed to check if a directory is gitignored
        return dir_path in outs or is_ignored(f"{dir_path}{sep}")

    walk_iter = repo.dvcignore.walk(fs, repo.root_dir, followlinks=False)
    if logger.isEnabledFor(logging.TRACE):  # type: ignore[attr-defined]
        walk_iter = log_walk(walk_iter)

    for root, dirs, files in walk_iter:
        assert isinstance(dirs, list)
        assert isinstance(files, list)
        dvcfile_filter = partial(is_dvcfile_and_not_ignored, root)
        for file in filter(dvcfile_filter, files):
            file_path = fs.join(root, file)
            try:
                index = Index.from_file(repo, file_path)
            except DvcException as exc:
                if onerror:
                    onerror(relpath(file_path), exc)
                    continue
                raise

            outs.update(
                out.fspath
                for stage in index.stages
                for out in stage.outs
                if out.protocol == "local"
            )
            yield file_path, index
        dirs[:] = [d for d in dirs if not is_out_or_ignored(root, d)]


def _load_data_from_tree(index, prefix, ws, key, tree, hash_name):
    pass


def _load_data_from_outs(index, prefix, outs):
    pass


def _load_storage_from_import(storage_map, key, out):
    pass


def _load_storage_from_out(storage_map, key, out):
    pass


def _build_tree_from_outs(outs):
    pass


class Index:
    def __init__(
        self,
        repo: "Repo",
        stages: Optional[list["Stage"]] = None,
        metrics: Optional[dict[str, list[str]]] = None,
        plots: Optional[dict[str, list[str]]] = None,
        params: Optional[dict[str, Any]] = None,
        artifacts: Optional[dict[str, Any]] = None,
        datasets: Optional[dict[str, list[dict[str, Any]]]] = None,
        datasets_lock: Optional[dict[str, list[dict[str, Any]]]] = None,
    ) -> None:
        self.repo = repo
        self.stages = stages or []
        self._metrics = metrics or {}
        self._plots = plots or {}
        self._params = params or {}
        self._artifacts = artifacts or {}
        self._datasets: dict[str, list[dict[str, Any]]] = datasets or {}
        self._datasets_lock: dict[str, list[dict[str, Any]]] = datasets_lock or {}
        self._collected_targets: dict[int, list[StageInfo]] = {}

    @cached_property
    def rev(self) -> Optional[str]:
        pass

    def __repr__(self) -> str:
        rev = self.rev or "workspace"
        return f"Index({self.repo}, fs@{rev})"

    @classmethod
    def from_repo(
        cls,
        repo: "Repo",
        onerror: Optional[Callable[[str, Exception], None]] = None,
    ) -> "Index":
        onerror = onerror or repo.stage_collection_error_handler
        return cls.from_indexes(
            repo, (idx for _, idx in collect_files(repo, onerror=onerror))
        )

    @classmethod
    def from_file(cls, repo: "Repo", path: str) -> "Index":
        from dvc.dvcfile import load_file

        dvcfile = load_file(repo, path)
        return cls(
            repo,
            stages=list(dvcfile.stages.values()),
            metrics={path: dvcfile.metrics} if dvcfile.metrics else {},
            plots={path: dvcfile.plots} if dvcfile.plots else {},
            params={path: dvcfile.params} if dvcfile.params else {},
            artifacts={path: dvcfile.artifacts} if dvcfile.artifacts else {},
            datasets={path: dvcfile.datasets} if dvcfile.datasets else {},
            datasets_lock={path: dvcfile.datasets_lock}
            if dvcfile.datasets_lock
            else {},
        )

    def update(self, stages: Iterable["Stage"]) -> "Self":
        stages = set(stages)
        # we remove existing stages with same hashes at first
        # and then re-add the new ones later.
        stages_set = (set(self.stages) - stages) | stages
        return self.__class__(
            self.repo,
            stages=list(stages_set),
            metrics=self._metrics,
            plots=self._plots,
            params=self._params,
            artifacts=self._artifacts,
            datasets=self._datasets,
        )

    @classmethod
    def from_indexes(cls, repo, idxs: Iterable["Self"]) -> "Self":
        stages = []
        metrics = {}
        plots = {}
        params = {}
        artifacts = {}
        datasets = {}
        datasets_lock = {}

        for idx in idxs:
            stages.extend(idx.stages)
            metrics.update(idx._metrics)
            plots.update(idx._plots)
            params.update(idx._params)
            artifacts.update(idx._artifacts)
            datasets.update(idx._datasets)
            datasets_lock.update(idx._datasets_lock)

        return cls(
            repo,
            stages=stages,
            metrics=metrics,
            plots=plots,
            params=params,
            artifacts=artifacts,
            datasets=datasets,
            datasets_lock=datasets_lock,
        )

    @cached_property
    def outs_trie(self) -> "Trie":
        pass

    @cached_property
    def outs_graph(self) -> "DiGraph":
        pass

    @cached_property
    def graph(self) -> "DiGraph":
        pass

    def check_graph(self) -> None:
        if not getattr(self.repo, "_skip_graph_checks", False):
            self.graph  # noqa: B018

    @property
    def params(self) -> Iterator["ParamsDependency"]:
        pass

    @property
    def outs(self) -> Iterator["Output"]:
        pass

    @cached_property
    def out_data_keys(self) -> dict[str, set["DataIndexKey"]]:
        pass

    @property
    def decorated_outs(self) -> Iterator["Output"]:
        pass

    @property
    def metrics(self) -> Iterator["Output"]:
        pass

    @property
    def plots(self) -> Iterator["Output"]:
        pass

    @property
    def deps(self) -> Iterator["Dependency"]:
        pass

    @cached_property
    def _plot_sources(self) -> list[str]:
        pass

    @cached_property
    def data_keys(self) -> dict[str, set["DataIndexKey"]]:
        pass

    @cached_property
    def metric_keys(self) -> dict[str, set["DataIndexKey"]]:
        pass

    @cached_property
    def param_keys(self) -> dict[str, set["DataIndexKey"]]:
        pass

    @cached_property
    def plot_keys(self) -> dict[str, set["DataIndexKey"]]:
        pass

    @cached_property
    def data_tree(self):
        pass

    @cached_property
    def data(self) -> "dict[str, DataIndex]":
        pass

    @staticmethod
    def _hash_targets(targets: Iterable[Optional[str]], **kwargs: Any) -> int:
        return hash(
            (
                frozenset(targets),
                kwargs.get("with_deps", False),
                kwargs.get("recursive", False),
            )
        )

    def collect_targets(
        self, targets: Optional["TargetType"], *, onerror=None, **kwargs: Any
    ) -> list["StageInfo"]:
        from dvc.exceptions import DvcException
        from dvc.repo.stage import StageInfo
        from dvc.utils.collections import ensure_list

        if not onerror:

            def onerror(_target, _exc):
                raise  # noqa: PLE0704

        targets = ensure_list(targets)
        if not targets:
            return [StageInfo(stage) for stage in self.stages]
        targets_hash = self._hash_targets(targets, **kwargs)
        if targets_hash not in self._collected_targets:
            collected = []
            for target in targets:
                try:
                    collected.extend(self.repo.stage.collect_granular(target, **kwargs))
                except DvcException as exc:
                    onerror(target, exc)
            self._collected_targets[targets_hash] = collected

        return self._collected_targets[targets_hash]

    def used_objs(
        self,
        targets: Optional["TargetType"] = None,
        with_deps: bool = False,
        remote: Optional[str] = None,
        force: bool = False,
        recursive: bool = False,
        jobs: Optional[int] = None,
        push: bool = False,
    ) -> "ObjectContainer":
        used: ObjectContainer = defaultdict(set)
        pairs = self.collect_targets(targets, recursive=recursive, with_deps=with_deps)
        for stage, filter_info in pairs:
            for odb, objs in stage.get_used_objs(
                remote=remote,
                force=force,
                jobs=jobs,
                filter_info=filter_info,
                push=push,
            ).items():
                used[odb].update(objs)
        return used

    def _types_filter(self, types, out):
        ws, okey = out.index_key
        for typ in types:
            if typ == "plots":
                keys = self.plot_keys
            elif typ == "metrics":
                keys = self.metric_keys
            elif typ == "params":
                keys = self.param_keys
            else:
                raise ValueError(f"unsupported type {typ}")

            for key in keys.get(ws, []):
                if (len(key) >= len(okey) and key[: len(okey)] == okey) or (
                    len(key) < len(okey) and okey[: len(key)] == key
                ):
                    return True

        return False

    def targets_view(
        self,
        targets: Optional["TargetType"],
        stage_filter: Optional[Callable[["Stage"], bool]] = None,
        outs_filter: Optional[Callable[["Output"], bool]] = None,
        max_size: Optional[int] = None,
        types: Optional[list[str]] = None,
        **kwargs: Any,
    ) -> "IndexView":
        """Return read-only view of index for the specified targets.
        Args:
            targets: Targets to collect
            stage_filter: Optional stage filter to be applied after collecting
                targets.
            outs_filter: Optional output filter to be applied after collecting
                targets.
        Additional kwargs will be passed into the stage collector.
        Note:
            If both stage_filter and outs_filter are provided, stage_filter
            will be applied first, and the resulting view will only contain
            outputs from stages that matched stage_filter. Outputs from stages
            that did not match will be excluded from the view (whether or not
            the output would have matched outs_filter).
        """
        stage_infos = [
            stage_info
            for stage_info in self.collect_targets(targets, **kwargs)
            if not stage_filter or stage_filter(stage_info.stage)
        ]

        def _outs_filter(out):
            if max_size and out.meta and out.meta.size and out.meta.size >= max_size:
                return False

            if types and not self._types_filter(types, out):
                return False

            if outs_filter:
                return outs_filter(out)

            return True

        return IndexView(self, stage_infos, outs_filter=_outs_filter)


class _DataPrefixes(NamedTuple):
    explicit: set["DataIndexKey"]
    recursive: set["DataIndexKey"]


class IndexView:
    """Read-only view of Index.data using filtered stages."""

    def __init__(
        self,
        index: Index,
        stage_infos: Iterable["StageInfo"],
        outs_filter: Optional[Callable[["Output"], bool]],
    ):
        self._index = index
        self._stage_infos = stage_infos
        # NOTE: stage_infos might have the same stage multiple times but with
        # different filter_info
        self.stages = list({stage for stage, _ in stage_infos})
        self._outs_filter = outs_filter

    @property
    def repo(self) -> "Repo":
        pass

    @property
    def deps(self) -> Iterator["Dependency"]:
        pass

    @property
    def index(self) -> "Index":
        return self._index

    @property
    def _filtered_outs(self) -> Iterator[tuple["Output", Optional[str]]]:
        pass

    @property
    def outs(self) -> Iterator["Output"]:
        pass

    @cached_property
    def out_data_keys(self) -> dict[str, set["DataIndexKey"]]:
        pass

    @cached_property
    def _data_prefixes(self) -> dict[str, "_DataPrefixes"]:
        pass

    @cached_property
    def data_keys(self) -> dict[str, set["DataIndexKey"]]:
        pass

    @cached_property
    def data_tree(self):
        pass

    @cached_property
    def data(self) -> dict[str, Union["DataIndex", "DataIndexView"]]:
        pass


def build_data_index(  # noqa: C901, PLR0912
    index: Union["Index", "IndexView"],
    path: str,
    fs: "FileSystem",
    workspace: str = "repo",
    compute_hash: Optional[bool] = False,
    callback: "Callback" = DEFAULT_CALLBACK,
) -> "DataIndex":
    from dvc_data.index import DataIndex, DataIndexEntry, Meta
    from dvc_data.index.build import build_entries, build_entry
    from dvc_data.index.save import build_tree

    ignore = None
    if workspace == "repo" and isinstance(fs, LocalFileSystem):
        ignore = index.repo.dvcignore

    data = DataIndex()
    parents = set()
    for key in index.data_keys.get(workspace, set()):
        out_path = fs.join(path, *key)

        for key_len in range(1, len(key)):
            parents.add(key[:key_len])

        if not fs.exists(out_path):
            continue

        hash_name = _get_entry_hash_name(index, workspace, key)
        try:
            out_entry = build_entry(
                out_path,
                fs,
                compute_hash=compute_hash,
                state=index.repo.state,
                hash_name=hash_name,
            )
        except FileNotFoundError:
            out_entry = DataIndexEntry()

        out_entry.key = key
        data.add(out_entry)
        callback.relative_update(1)

        if not out_entry.meta or not out_entry.meta.isdir:
            continue

        for entry in build_entries(
            out_path,
            fs,
            compute_hash=compute_hash,
            state=index.repo.state,
            ignore=ignore,
            hash_name=hash_name,
        ):
            if not entry.key or entry.key == ("",):
                # NOTE: whether the root will be returned by build_entries
                # depends on the filesystem (e.g. local doesn't, but s3 does).
                continue

            entry.key = key + entry.key
            data.add(entry)
            callback.relative_update(1)

    for key in parents:
        parent_path = fs.join(path, *key)
        if not fs.exists(parent_path):
            continue
        direntry = DataIndexEntry(key=key, meta=Meta(isdir=True), loaded=True)
        data.add(direntry)
        callback.relative_update(1)

    if compute_hash:
        out_keys = index.out_data_keys.get(workspace, set())
        data_keys = index.data_keys.get(workspace, set())
        for key in data_keys.intersection(out_keys):
            hash_name = _get_entry_hash_name(index, workspace, key)

            out_entry = data.get(key)
            if not out_entry or not out_entry.isdir:
                continue

            tree_meta, tree = build_tree(data, key, name=hash_name)
            out_entry.meta = tree_meta
            out_entry.hash_info = tree.hash_info
            out_entry.loaded = True
            data.add(out_entry)
            callback.relative_update(1)

    return data


def _get_entry_hash_name(
    index: Union["Index", "IndexView"], workspace: str, key: "DataIndexKey"
) -> str:
    from dvc_data.hashfile.hash import DEFAULT_ALGORITHM

    for idx in reversed(range(len(key) + 1)):
        prefix = key[:idx]
        try:
            src_entry = index.data[workspace][prefix]
        except KeyError:
            continue

        if src_entry.hash_info and src_entry.hash_info.name:
            return src_entry.hash_info.name

    return DEFAULT_ALGORITHM


def index_from_targets(
    repo: "Repo",
    targets: Optional["TargetType"] = None,
    stage_filter: Optional[Callable[["Stage"], bool]] = None,
    outs_filter: Optional[Callable[["Output"], bool]] = None,
    max_size: Optional[int] = None,
    types: Optional[list[str]] = None,
    with_deps: bool = False,
    recursive: bool = False,
    **kwargs: Any,
) -> "IndexView":
    from dvc.stage.exceptions import StageFileDoesNotExistError, StageNotFound
    from dvc.utils import parse_target

    index: Optional[Index] = None
    if targets and all(targets) and not with_deps and not recursive:
        indexes: list[Index] = []
        try:
            for target in targets:
                if not target:
                    continue
                file, name = parse_target(target)
                if file and not name:
                    index = Index.from_file(repo, file)
                else:
                    stages = repo.stage.collect(target)
                    index = Index(repo, stages=list(stages))
                indexes.append(index)
        except (StageFileDoesNotExistError, StageNotFound):
            pass
        else:
            index = Index.from_indexes(repo, indexes)
            targets = None

    if index is None:
        index = repo.index
    return index.targets_view(
        targets,
        stage_filter=stage_filter,
        outs_filter=outs_filter,
        max_size=max_size,
        types=types,
        recursive=recursive,
        with_deps=with_deps,
        **kwargs,
    )
