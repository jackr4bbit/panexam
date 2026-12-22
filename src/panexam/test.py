import subprocess
import icmplib
from typing import Self
from pathlib import Path
import requests
import inspect
import difflib

class TestMeta(type):
    def __str__(cls) -> str:
        return cls.name

    def __eq__(cls, other) -> bool:
        if isinstance(other, type):
            if issubclass(other, Test):
                return cls.name == other.name
        return False

    def __hash__(cls) -> int:
        return hash(cls.name)

class Test(metaclass=TestMeta):
    name: str = "default"

    type response = tuple[bool, str]

    def __init__(self, name: str, desc: str | None = None):
        self.name = name
        self.description = desc

    def __str__(self) -> str:
        return self.name

    def __eq__(self, other) -> bool:
        if isinstance(other, Test):
            return self.name == other.name
        return False

    def __hash__(self) -> int:
        return hash(self.name)

    def execute(self) -> Test.response:
        return True, ""

    @classmethod
    def parse(cls, test: Path, testTypes: set[type[Test]]) -> Self:
        settings = {}
        testType = None
        for line in test.read_text().splitlines():
            line = line.split(" ", maxsplit=1)
            if len(line) == 1:
                if testType:
                    raise ValueError(f"Duplicate test type setting in test {test.name}")
                testType = {str(testType): testType for testType in testTypes}[difflib.get_close_matches(line[0], [str(testType) for testType in testTypes], n=1, cutoff=0)[0]]
            else:
                setting, value = tuple(line)
                if setting in settings:
                    raise ValueError(f"Duplicate setting \"{setting}\" in test {test.name}")
                settings[setting] = value

        if testType == None:
            for string in [settings["name"], *([settings["desc"]] if "desc" in settings else [])]:
                for type in testTypes:
                    if str(type).lower() in string.lower():
                        testType = type
                        break
                else:
                    continue
                break
            else:
                testType = cls
        validParams = inspect.signature(testType).parameters
        settings = {key: value for key, value in settings.items() if key in validParams}
        return testType(**settings)

class CommandTest(Test):
    name = "command"

    def __init__(self, name: str, command: str, desc: str | None = None):
        super().__init__(name, desc)
        self.command = command

    def execute(self) -> Test.response:
        result = subprocess.run(self.command.split(), capture_output=True, text=True)
        statusCode = result.returncode
        stdout = result.stdout
        stderr = result.stderr

        if statusCode == 0:
            return True, stdout
        else:
            return False, f"Exited with code {statusCode}.J\n{stderr}"

class PingTest(Test):
    name = "ping"

    def __init__(self, name: str, host: str, desc: str | None = None):
        super().__init__(name, desc)
        self.host = host

    def execute(self) -> Test.response:
        response = icmplib.ping("8.8.8.8", count=2, privileged=False)
        return response.is_alive, f"Average Latency: {response.avg_rtt} ms." if response.is_alive else "Host not alive."

class WebTest(Test):
    name = "web"

    def __init__(self, name: str, url: str, desc: str | None = None):
        super().__init__(name, desc)
        self.url = url

    def execute(self) -> Test.response:
        code = requests.get(self.url).status_code
        return code == 200, f"HTTP code {code}"