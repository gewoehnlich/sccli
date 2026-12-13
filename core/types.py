from collections.abc import Callable
from typing import Any

type ConfigFileData = dict[str, str | None]
type ShellOutputMethod = Callable[[str], None]

type PythonFormattedJson = dict[str, Any]
