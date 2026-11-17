"""Shared loaders. CIOS_TEST_BIN / CIOS_TEST_QUEUE point at a sandbox copy
when cios-self-improve runs the suite; default is the live tree."""
import importlib.machinery, importlib.util, os, sys
from pathlib import Path
import pytest

HOME = Path.home()
BIN = Path(os.environ.get("CIOS_TEST_BIN", HOME / "cios/bin"))
QDIR = Path(os.environ.get("CIOS_TEST_QUEUE", HOME / "cios/queue"))


def load_script(name, path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


@pytest.fixture(scope="session")
def model():
    return load_script("cios_model_t", BIN / "cios-model")


@pytest.fixture(scope="session")
def queue_mods():
    sys.path.insert(0, str(QDIR))
    import importlib
    mods = {}
    for n in ("cq", "routing", "scheduler", "autodebug", "worker"):
        if n in sys.modules and not str(getattr(sys.modules[n], "__file__", "")).startswith(str(QDIR)):
            del sys.modules[n]
        mods[n] = importlib.import_module(n)
    return mods
