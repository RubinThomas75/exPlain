"""JSON files and the project lock shared by the service and the job runner."""

import fcntl
import json
from contextlib import contextmanager
from pathlib import Path


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


@contextmanager
def file_lock(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = path.open("a+")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(handle, fcntl.LOCK_UN)
        handle.close()


def append_jsonl(path, payload, lock_path):
    path = Path(path)
    with file_lock(lock_path):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")


def bump_count(path, key, lock_path):
    path = Path(path)
    with file_lock(lock_path):
        path.parent.mkdir(parents=True, exist_ok=True)
        data = read_json(path) if path.is_file() else {}
        data[key] = int(data.get(key, 0)) + 1
        write_json(path, data)
        return data
