from pathlib import Path
import zipfile
from .test import Test
import inspect
import itertools
import importlib

def getTestsInDir(dir: Path) -> list[Path]:
    return list(dir.glob("*.px"))

def extract(tests: Path | list[Path]) -> list[Path]:
    if isinstance(tests, list):
        return list(itertools.chain.from_iterable([extract(test) for test in tests]))

    if tests.is_dir():
        return extract(getTestsInDir(tests))
    else:
        if tests.read_bytes().startswith(b"PK\x03\x04"):
            return unbundle(tests)
        else:
            return [tests]

def getTestTypesInImport(moduleName: str) -> set[type[Test]]:
    testTypes = set()
    mod = importlib.import_module(moduleName, package="panexam")
    for name, obj in inspect.getmembers(mod):
        if inspect.isclass(obj) and obj.__module__ == mod.__name__:
            if issubclass(obj, Test):
                testTypes.add(obj)
    return testTypes

def unbundle(path: Path) -> list[Path]:
    return extract(zipfile.Path(path))