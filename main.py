"""Password excuse writer: two birthdays, one strict single line."""
from __future__ import annotations
import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

SENTENCE = (
    "I changed it to my dog's birthday, then remembered the dog has "
    "two birthdays: the real one and the one on his adoption certificate."
)
CAP = 140

@dataclass(frozen=True)
class Job:
    body: str
    directory: Path
    @property
    def target(self):
        return self.directory / "entry.txt"

def build_job():
    body = SENTENCE.strip()
    if not body:
        raise ValueError("nothing to write")
    if any(mark in body for mark in ("\n", "\r")):
        raise ValueError("multi-line input is not allowed")
    if len(body) > CAP:
        raise ValueError("input is over the character cap")
    env_value = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Job(body=body, directory=Path(env_value or "/output"))

def persist(job):
    job.directory.mkdir(parents=True, exist_ok=True)
    handle, staging = tempfile.mkstemp(dir=str(job.directory), prefix="staging-")
    staging_path = Path(staging)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as out:
            out.write(job.body + "\n")
        staging_path.chmod(0o644)
        staging_path.replace(job.target)
    except BaseException:
        staging_path.unlink(missing_ok=True)
        raise
    job.target.chmod(0o644)

def audit(job):
    on_disk = job.target.read_bytes().decode("utf-8")
    if on_disk != job.body + "\n":
        raise RuntimeError("verification mismatch after writing")
    if on_disk.count("\n") != 1:
        raise RuntimeError("output is not exactly one line")
    return len(job.body)

def entrypoint():
    try:
        job = build_job()
        persist(job)
        count = audit(job)
    except Exception as err:
        print(str(err), file=sys.stderr)
        return 1
    print(count)
    return 0

if __name__ == "__main__":
    sys.exit(entrypoint())
