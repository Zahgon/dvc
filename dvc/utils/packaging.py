import logging

from funcy import once_per_args

from dvc.log import logger

logger = logger.getChild(__name__)


@once_per_args
def check_required_version(pkg: str, dist: str = "dvc", log_level=logging.WARNING):
    pass
