"""Plan, batch-render and verify individual MATLAB scripts for local and CI builds."""

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
COMMON = Path("figures/matlab")
CATALOG = COMMON / "figures.csv"
STATE = ".matlab.json"


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@dataclass
class Job:
    course: str
    script: str
    outputs: list
    inputs: dict

    @property
    def directory(self):
        return Path(self.course) / "figures"

    @property
    def key(self):
        return f"{self.course}/{self.script}"


def dependencies(root, source, extra):
    """Follow named local and shared MATLAB helpers, including package functions."""
    helpers = {p.stem: p.relative_to(root) for folder in (COMMON, source.parent)
               for p in (root / folder).rglob("*.m")}
    todo = [source, COMMON / "build_figures.m"]
    for name in filter(None, extra.split("|")):
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError(f"{source}: invalid input {name}")
        todo.append(source.parent / name)
    inputs = {}
    while todo:
        path = todo.pop()
        if path.as_posix() in inputs:
            continue
        file = root / path
        if not file.is_file() or file.resolve() != file:
            raise ValueError(f"{source}: missing or symlinked input {path}")
        inputs[path.as_posix()] = checksum(file)
        if path.suffix == ".m":
            # Conservative: also count names used as strings or function handles.
            code = "\n".join(line for line in file.read_text(encoding="utf-8").splitlines()
                             if not line.lstrip().startswith("%"))
            words = set(re.findall(r"\b[A-Za-z]\w*\b", code))
            todo.extend(helpers[word] for word in words & helpers.keys())
    return inputs


def jobs_for(root, courses):
    jobs, outputs, seen = [], set(), set()
    with (root / CATALOG).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            course, script = row["course"], row["script"]
            if course not in courses:
                continue
            if not re.fullmatch(r"[A-Za-z]\w*", script) or (course, script) in seen:
                raise ValueError(f"{CATALOG}: invalid or duplicate script {course}/{script}")
            seen.add((course, script))
            directory = Path(course) / "figures"
            source = directory / "matlab" / (script + ".m")
            names = row["outputs"].split("|")
            for name in names:
                path = directory / name
                if (not re.fullmatch(r"[\w.-]+\.(pdf|png)", name) or name == "tikz.pdf"
                        or path in outputs or (root / path).is_symlink()):
                    raise ValueError(f"{source}: unsafe or duplicate output {path}")
                outputs.add(path)
            jobs.append(Job(course, script, names, dependencies(root, source, row["inputs"])))
    for course in set(courses) - {job.course for job in jobs}:
        raise ValueError(f"{CATALOG}: no scripts for {course}")
    # Only the checked-in catalog may name destinations. Never trust cache paths.
    if outputs and (root / ".git").exists():
        result = subprocess.run(["git", "check-ignore", "-z", "--stdin"], cwd=root,
                                input=b"".join(os.fsencode(p) + b"\0" for p in outputs),
                                stdout=subprocess.PIPE, check=False)
        if result.returncode not in (0, 1):
            result.check_returncode()
        ignored = {Path(os.fsdecode(p)) for p in result.stdout.split(b"\0") if p}
        if outputs - ignored:
            raise ValueError(f"Refusing to overwrite non-ignored figures: {outputs - ignored}")
    return jobs


def read_state(directory):
    try:
        state = json.loads((directory / STATE).read_text(encoding="utf-8"))
        return state if isinstance(state, dict) else {}
    except (OSError, ValueError):
        return {}


def reason(job, old, directory):
    if not isinstance(old, dict) or not isinstance(old.get("inputs"), dict):
        return "no build record"
    previous = old["inputs"]
    if previous != job.inputs:
        changed = sorted(k for k in job.inputs.keys() | previous.keys() if previous.get(k) != job.inputs.get(k))
        return "changed input: " + ", ".join(changed)
    files = old.get("outputs")
    if not isinstance(files, dict) or set(files) != set(job.outputs):
        return "output list changed"
    for name in job.outputs:
        path = directory / name
        if path.is_symlink() or not path.is_file() or not path.stat().st_size:
            return f"missing output: {name}"
        if checksum(path) != files[name]:
            return f"changed output: {name}"
    return None


def stage_jobs(root, work, pending):
    # Only the declared inputs are staged. Old plots cannot mask missing outputs.
    for name in {CATALOG, *(Path(p) for job in pending for p in job.inputs)}:
        (work / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, work / name)
    keys = ", ".join(f'"{job.key}"' for job in pending)
    (work / "run_pending.m").write_text(
        f"addpath('figures/matlab')\nbuild_figures([{keys}])\n", encoding="utf-8")


def render(work, log):
    matlab = shutil.which(os.environ.get("MATLAB", "matlab"))
    if not matlab and "MATLAB" not in os.environ and sys.platform == "darwin":
        matlab = shutil.which("/Applications/MATLAB_R2025b.app/bin/matlab")
    if not matlab:
        raise RuntimeError("MATLAB required for the scripts above. Set MATLAB to the matlab executable.")
    with log.open("w", encoding="utf-8", buffering=1) as stream, subprocess.Popen(
        [matlab, "-batch", "run_pending"], cwd=work, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, errors="replace",
    ) as process:
        for line in process.stdout:
            print(line, end="", flush=True)
            stream.write(line)
        if process.wait():
            raise RuntimeError(f"MATLAB failed (exit code {process.returncode}). See {log}")


def publish(src, dst):
    """Replace complete files only, keeping timestamps of unchanged figures."""
    if dst.is_symlink():
        raise ValueError(f"Refusing to write through symlink: {dst}")
    if dst.is_file() and checksum(src) == checksum(dst):
        return
    with TemporaryDirectory(dir=dst.parent) as tmp:
        staged = Path(tmp) / dst.name
        shutil.copyfile(src, staged)
        staged.replace(dst)


def collect(work, pending, states, stores):
    # In CI the renderer runs in a separate step. Verify the inputs a second time
    # before attributing its outputs to this checkout.
    for job in pending:
        for name, expected in job.inputs.items():
            if checksum(work / name) != expected:
                raise RuntimeError(f"{job.key}.m: input changed during rendering: {name}")
        hashes = {}
        for name in job.outputs:
            path = work / job.directory / name
            if path.is_symlink() or not path.is_file() or not path.stat().st_size:
                raise RuntimeError(f"{job.key}.m did not generate {name}")
            hashes[name] = checksum(path)
        states[job.course][job.script] = {"inputs": job.inputs, "outputs": hashes}
    for job in pending:
        store = stores[job.course]
        store.mkdir(parents=True, exist_ok=True)
        for name in job.outputs:
            publish(work / job.directory / name, store / name)
    for course in {job.course for job in pending}:
        index = work / course / STATE
        index.write_text(json.dumps(states[course], sort_keys=True), encoding="utf-8")
        publish(index, stores[course] / STATE)


def prepare(courses, *, force=False, plan=False, cache=None, stage=None, root=ROOT):
    if not courses:
        return
    if cache:
        cache = Path(cache).resolve()
        if cache.is_relative_to(root) or cache in root.parents:
            raise ValueError("MATLAB_CACHE must be a dedicated directory outside the checkout")
    jobs = jobs_for(root, courses)
    stores = {c: cache / c if cache else root / c / "figures" for c in courses}
    if any(directory.is_symlink() for directory in stores.values()):
        raise ValueError("Symlinked MATLAB figure directory")
    states = {c: read_state(directory) for c, directory in stores.items()}
    pending = []
    for job in jobs:
        old = states[job.course].get(job.script)
        why = "forced" if force else reason(job, old, stores[job.course])
        if why:
            print(f"MATLAB {job.key}.m -> {', '.join(job.outputs)} ({why})", flush=True)
            pending.append(job)
    if plan:
        if stage and pending:
            Path(stage).mkdir(parents=True, exist_ok=False)
            stage_jobs(root, Path(stage), pending)
        return
    print(f"MATLAB: {len(pending)} of {len(jobs)} scripts require updates", flush=True)
    if pending and stage:
        collect(Path(stage), pending, states, stores)
    elif pending:
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            stage_jobs(root, work, pending)
            render(work, root / "matlab.build.log")
            collect(work, pending, states, stores)
    if cache:
        for job in jobs:
            for name in job.outputs:
                publish(stores[job.course] / name, root / job.directory / name)
