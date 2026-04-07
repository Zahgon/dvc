import typing

from . import locked

if typing.TYPE_CHECKING:
    from . import Repo


@locked
def _set(repo: "Repo", target, frozen):
    stage = repo.stage.get_target(target)
    stage.frozen = frozen
    stage.dump(update_lock=False)

    return stage


def freeze(repo, target):
    pass


def unfreeze(repo, target):
    pass
