"""Container entry point. Only use inside the restricted replay container."""
import hashlib
import importlib.machinery
import importlib.metadata
import json
from pathlib import Path
import sys

import pytest

root = Path("/case")
module, relative, *ids = sys.argv[1:]
target = root / relative
sys.path[:0] = [str(root / "src"), str(root)]
digest = lambda b: hashlib.sha256(b).hexdigest()
data = target.read_bytes()
evidence = dict(python=sys.version.split()[0], disk=digest(data), loads=[], reports=[],
                calls=0, assertion=[], collected=[], errors=0,
                packages={p.name: p.version for p in importlib.metadata.distributions()})
loader = importlib.machinery.SourceFileLoader
original = loader.get_code


def source_only(self, name):
    path = Path(self.path).resolve()
    if path != target:
        return original(self, name)
    source = path.read_bytes()
    evidence["loads"].append([name, str(path), digest(source)])
    return compile(source, str(path), "exec")


def trace(frame, event, arg):
    if (event == "call" and frame.f_code.co_filename == str(target)
            and frame.f_code.co_name != "<module>" and frame.f_globals.get("__name__") == module):
        evidence["calls"] += 1


class Capture:
    def pytest_collection_finish(self, session):
        evidence["collected"] = [item.nodeid for item in session.items]

    def pytest_collectreport(self, report):
        if not report.passed:
            evidence["errors"] += 1

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):
        result = (yield).get_result()
        evidence["reports"].append([result.nodeid, result.when, result.outcome])
        if hasattr(result, "wasxfail"):
            evidence["errors"] += 1
        if call.when == "call" and call.excinfo:
            exc = call.excinfo
            evidence["exception"] = [exc.type.__name__, exc.traceback[-1].name,
                                     exc.traceback[-1].lineno + 1]
            if exc.type is AttributeError:
                evidence["attribute"] = [type(exc.value.obj).__name__, exc.value.name]
        if call.when == "call" and call.excinfo and call.excinfo.type is AssertionError:
            evidence["assertion"].append(item.nodeid)


try:
    compile(data, str(target), "exec")
except SyntaxError as exc:
    evidence["syntax"] = [type(exc).__name__, exc.lineno]
else:
    if module in sys.modules:
        raise RuntimeError("cached target")
    loader.get_code = source_only
    sys.setprofile(trace)
    evidence["exit"] = int(pytest.main(["-c", "/dev/null", "--rootdir=/case",
                                        "-p", "no:cacheprovider", "-q", "--tb=no", *ids],
                                       plugins=[Capture()]))
    sys.setprofile(None)
    loaded = sys.modules.get(module)
    evidence["origin"] = str(Path(loaded.__file__).resolve()) if getattr(loaded, "__file__", None) else None
print("PROBE=" + json.dumps(evidence, sort_keys=True))
