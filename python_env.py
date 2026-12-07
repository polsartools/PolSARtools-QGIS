# polsar_tools/python_env.py
"""Find the Python interpreter that QGIS itself runs on.

Inside QGIS, ``sys.executable`` is often the QGIS application rather than
Python (``qgis-bin.exe`` on Windows, ``QGIS`` inside the macOS app bundle).
Running ``[sys.executable, "-m", "pip", ...]`` there starts a second QGIS
instead of pip, so the automatic install of ``polsartools`` never happens.

``get_python_executable()`` returns the real interpreter of the QGIS Python
environment, so installing ``polsartools`` and running the processing
scripts both use the same Python. This module has no QGIS imports, so it can
be tested on its own.
"""
import os
import platform
import shutil
import sys


def _looks_like_python(path):
    return os.path.basename(path).lower().startswith("python")


def python_candidates(executable=None, exec_prefix=None, system=None):
    """Return interpreter paths to try, most likely first."""
    executable = sys.executable if executable is None else executable
    exec_prefix = sys.exec_prefix if exec_prefix is None else exec_prefix
    system = platform.system() if system is None else system

    candidates = []
    if executable and _looks_like_python(executable):
        candidates.append(executable)

    if system == "Windows":
        # OSGeo4W and the standalone installer: <QGIS>\apps\Python3xx\python.exe
        candidates += [
            os.path.join(exec_prefix, "python.exe"),
            os.path.join(exec_prefix, "python3.exe"),
        ]
    else:
        exe_dir = os.path.dirname(executable) if executable else ""
        candidates += [
            os.path.join(exec_prefix, "bin", "python3"),
            os.path.join(exec_prefix, "bin", "python"),
        ]
        if exe_dir:
            # macOS QGIS.app ships Python next to the QGIS binary
            candidates += [
                os.path.join(exe_dir, "bin", "python3"),
                os.path.join(exe_dir, "python3"),
            ]
    return candidates


def get_python_executable(executable=None, exec_prefix=None, system=None,
                          isfile=os.path.isfile, which=shutil.which):
    """Return the path of the Python interpreter QGIS runs on.

    Falls back to ``python``/``python3`` on PATH, then to ``sys.executable``.
    """
    system = platform.system() if system is None else system
    for candidate in python_candidates(executable, exec_prefix, system):
        if candidate and isfile(candidate):
            return candidate

    names = ("python", "python3") if system == "Windows" else ("python3", "python")
    for name in names:
        found = which(name)
        if found:
            return found
    return sys.executable if executable is None else executable
