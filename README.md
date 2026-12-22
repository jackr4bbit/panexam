# Panexam
## A test runner for everything.

---

![PyPI Version](https://img.shields.io/pypi/v/panexam?style=for-the-badge)


## Installation

```bash
pip install panexam
```

## Usage

`px [-v --verbose] [tests]`  
You may pass multiple tests. Tests can be:
- a file (typically with the extension `.px`)
- a directory which Panexam will look for all `.px` files inside of. If Panexam finds a dir inside that dir, and the subdir ends in `.px`, it'll search inside *that* dir too
- a Panexam "bundle": a zip file containing `.px` files or `.px` dirs (typically the zip file itself will be renamed to `.px` instead of `.zip`)

You never have to end files, dirs, or bundles/zips in `.px`, but the advantage in doing so is that it'll be automatically found and that others will know what it is.

`-v`/`--verbose` shows the output of each test.

## Syntax

A Panexam test file has a key/value pair on each line, seperated by a space. You can't define the value of the same key twice. One line may not have a space, in which case it will be used to (fuzzy) search for the name of the test type. If no line has a space, Panexam will iterate through all test types and the first one found to be present in your test's name or description will be used. If none match that, it will use the default test type, which always succeeds with no output. Searching in the name and description is not fuzzy. Descriptions are typically not required, however some test types may require them. The order of lines does not matter. 


```panexam
name Ping
desc Check if jackhuey.com is accessable
host jackhuey.com
```
In this example, the user doesn't need to declare the test type because `ping` is found in the name and `ping` is the name of a built-in test type.

## Test types

---

If you're interested in making your own, [scroll down](#making-your-own) or use [the template](https://github.com/jackr4bbit/panexam-test-type-template/).

To use custom test types:
1. Install the package with its instructions
    - The simplest way would be to do `pip install <package-name>`
      > [!Note]
      > The **Python package name** may be different from the **plugin/import name** (Panexam plugins are importable as `px_NAME`).  
      > See [Python's documentation](https://packaging.python.org/en/latest/discussions/distribution-package-vs-import-package/) for more info.
2. You use the test type(s)'s name(s) in your tests.


### Making your own
Panexam test types are instances of `panexam.Test`. They *must* define
- a classvar `name`, which is what the user puts in their tests and
- a method `execute` that accepts no parameters and returns a `panexam.Test.response`, which is a type alias for a tuple containing
  - a `bool` for whether or not the test passed and
  - a `str` to show if the user runs the test in verbose mode

They *may* define a method `__init__` with parameters for each key available in tests of that type that accept `str`s. In addition, their `__init__` must also accept a `str` `name` and a `str` `desc` (which may default to None) and store them as attributes of the same names. You may pass them to `super().__init__`.

```python
class MyTest(Test):
    name = "abc"

    def __init__(self, name: str, succeed: str, desc: str | None = None):
        super().__init__(name, desc)
        self.succeed = succeed == "yes"

    def execute(self) -> Test.response:
        return self.succeed, f"The user said to {"succeed" if self.succeed else "fail"}."
```