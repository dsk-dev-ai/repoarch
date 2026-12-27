"""Configuration file support for repoarch (.repoarch)."""

import configparser
import os

DEFAULTS = {
    "exclude": [],
    "include_langs": [],
    "min_degree": 0,
    "name": None,
}


def find_config_file(start_dir):
    """Locate a .repoarch file walking up from start_dir."""
    d = os.path.abspath(start_dir)
    while True:
        c = os.path.join(d, ".repoarch")
        if os.path.isfile(c):
            return c
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def parse_config_file(cfg_file):
    """Return a dict of options from a .repoarch file (INI format)."""
    if not cfg_file or not os.path.isfile(cfg_file):
        return dict(DEFAULTS)
    parser = configparser.ConfigParser()
    parser.read(cfg_file)
    opts = dict(DEFAULTS)
    if parser.has_section("repoarch"):
        s = parser["repoarch"]
        if s.get("exclude"):
            opts["exclude"] = [
                x.strip() for x in s.get("exclude").split(",") if x.strip()
            ]
        if s.get("include_langs"):
            opts["include_langs"] = [
                x.strip().lower()
                for x in s.get("include_langs").split(",")
                if x.strip()
            ]
        if s.get("min_degree") and s.get("min_degree").strip():
            try:
                opts["min_degree"] = int(s.get("min_degree"))
            except ValueError:
                pass
        if s.get("name"):
            opts["name"] = s.get("name").strip()
    return opts
