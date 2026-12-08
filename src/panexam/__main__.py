import argparse
import inspect
import importlib
import pkgutil
from pathlib import Path
import itertools
from colorama import Fore
import sys
from .test import Test

def getTestsInDir(dir: Path) -> list[Path]:
    return list(dir.glob("*.px"))

def extractTests(tests: Path | list[Path]) -> list[Path]:
    if isinstance(tests, list):
        return list(itertools.chain.from_iterable([extractTests(test) for test in tests]))

    if tests.is_dir():
        return extractTests(getTestsInDir(tests))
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

def main():
    parser = argparse.ArgumentParser(description="The Panexam tester.")
    parser.add_argument("tests", type=Path, nargs="*", help="Path to the test files (default all .px files in the current working dir).", default=[])
    parser.add_argument("-v", "--verbose", action="store_true", help="Show the outputs of tests.")

    args = parser.parse_args()

    testTypes = set()
    for module_info in pkgutil.iter_modules():
        if module_info.name.startswith("px_"):
            testTypes |= getTestTypesInImport(module_info.name)
    testTypes |= getTestTypesInImport(".test")
    if not args.tests:
        args.tests = getTestsInDir(Path.cwd())

    tests: list[Path] = extractTests(args.tests)
    tests: list[Test] = [Test.parse(test, testTypes) for test in tests]
    results: dict[Test, Test.response] = {}

    for test in tests:
        try:
            results[test] = test.execute()
        except:
            results[test] = False, "An error occured while executing the test."

    total = len(results)
    successes = sum(result for result, output in results.values())
    percent = (successes / total) * 100
    good = percent == 100

    print(f"{Fore.GREEN if good else Fore.RED}{successes}/{total} ({percent}%) tests passed{"!" if good else "."}")

    for test, (result, output) in results.items():
        print(f"{Fore.GREEN if result else Fore.RED}{test}{f" ({test.description})" if test.description else ""}: {"Success!" if result else "Failure."}{f"\n{output}" if args.verbose else ""}")

    sys.exit(int(not good))

if __name__ == "__main__":
    main()