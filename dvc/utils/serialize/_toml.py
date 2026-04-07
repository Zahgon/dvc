from contextlib import contextmanager

from funcy import reraise

from ._common import ParseError, _dump_data, _load_data, _modify_data


class TOMLFileCorruptedError(ParseError):
    def __init__(self, path):
        super().__init__(path, "TOML file structure is corrupted")


def load_toml(path, fs=None, **kwargs):
    pass


def _parse_toml(text, path):
    pass


def parse_toml(text, path, preserve_comments=False):
    pass


def parse_toml_for_update(text, path):
    pass


def _dump(data, stream, sort_keys=False):
    import tomlkit

    return tomlkit.dump(data, stream, sort_keys=sort_keys)


def dump_toml(path, data, fs=None, **kwargs):
    pass


@contextmanager
def modify_toml(path, fs=None):
    pass
