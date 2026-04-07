import os
import signal
import subprocess
import threading
from functools import cache

from packaging.version import InvalidVersion, Version

from dvc.log import logger
from dvc.utils import fix_env

from .decorators import unlocked_repo
from .exceptions import StageCmdFailedError

logger = logger.getChild(__name__)


@cache
def _fish_supports_no_config(executable) -> bool:
    """
    Check if the fish shell supports the --no-config option.

    Parameters:
    executable (str): The path to the fish shell executable.

    Returns:
    bool: True if the fish version is greater than 3.3.0, False otherwise.
    """
    try:
        output = subprocess.check_output(  # noqa: S603
            [executable, "--version"],
            text=True,
        )
        version = Version(output.split(" ")[-1].strip())
        version_to_check = Version("3.3.0")
        return version >= version_to_check
    except (subprocess.CalledProcessError, IndexError, InvalidVersion):
        logger.trace("could not check fish version, defaulting to False")
        return False


def _warn_if_fish(executable):
    pass


def _make_cmd(executable, cmd):
    if executable is None:
        return cmd
    opts = {
        "zsh": ["--no-rcs"],
        "bash": ["--noprofile", "--norc"],
        "fish": [],
    }
    name = os.path.basename(executable).lower()
    opt = opts.get(name, [])
    if name == "fish" and _fish_supports_no_config(executable):
        opt.append("--no-config")
    return [executable, *opt, "-c", cmd]


def _enforce_cmd_list(cmd):
    pass


def prepare_kwargs(stage, run_env=None):
    pass


def display_command(cmd):
    pass


def get_executable():
    pass


def _run(executable, cmd, **kwargs):
    main_thread = isinstance(
        threading.current_thread(),
        threading._MainThread,  # type: ignore[attr-defined]
    )
    old_handler = None

    exec_cmd = _make_cmd(executable, cmd)

    try:
        p = subprocess.Popen(exec_cmd, **kwargs)  # noqa: S603
        if main_thread:
            old_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)

        p.communicate()

        if p.returncode != 0:
            raise StageCmdFailedError(cmd, p.returncode)
    finally:
        if old_handler:
            signal.signal(signal.SIGINT, old_handler)


def cmd_run(stage, dry=False, run_env=None):
    pass


def _pull_missing_deps(stage):
    from dvc.dependency import DatasetDependency, DbDependency

    for dep in stage.deps:
        if isinstance(dep, (DatasetDependency, DbDependency)):
            continue
        if not dep.exists:
            stage.repo.pull(dep.def_path)


def run_stage(stage, dry=False, force=False, run_env=None, **kwargs):
    if not force:
        if kwargs.get("pull") and not dry:
            _pull_missing_deps(stage)

        from .cache import RunCacheNotFoundError

        try:
            stage.repo.stage_cache.restore(stage, dry=dry, **kwargs)
            if not dry:
                return
        except RunCacheNotFoundError:
            if not dry:
                stage.save_deps()

    run = cmd_run if dry else unlocked_repo(cmd_run)
    run(stage, dry=dry, run_env=run_env)
