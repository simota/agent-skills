#!/usr/bin/env python3
"""Run an unchanged external acceptance suite on two anonymous package copies.

This is deterministic CLI/asset evaluation, NOT isolated model A/B/C evaluation.
Each suite invocation must create a fresh workspace per task. No LLM is used.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import tempfile
import time


def manifest(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob('*')) if p.is_file() and not p.is_symlink()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True, type=Path, help='baseline skill directory')
    parser.add_argument('--candidate', required=True, type=Path, help='candidate skill directory')
    parser.add_argument('--suite', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path, help='new result directory')
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    suite = args.suite.resolve()
    rng = random.Random(20261206)
    identities = ['p17', 'p42']
    rng.shuffle(identities)
    sources = dict(zip(identities, [args.baseline.resolve(), args.candidate.resolve()]))
    schedule = [(slot, repetition) for repetition in range(1, 4) for slot in identities]
    rng.shuffle(schedule)
    registration = {
        'seed': 20261206, 'repetitions': 3, 'kind': 'mechanical package comparison',
        'suite_sha256': hashlib.sha256(suite.read_bytes()).hexdigest(),
        'schedule': schedule, 'sources': {k: str(v) for k, v in sources.items()},
        'condition_key': {'baseline': identities[0], 'candidate': identities[1]},
        'manifests': {k: manifest(v) for k, v in sources.items()},
        'python': sys.version, 'platform': platform.platform(),
        'node': subprocess.check_output(['node', '--version'], text=True).strip(),
        'model': None, 'model_trials': 'not run; no authenticated isolated runner',
    }
    (output / 'registration.json').write_text(json.dumps(registration, indent=2) + '\n')
    self_test = subprocess.run([sys.executable, str(suite), '--self-test',
                               '--output', str(output / 'grader-fixtures.json')],
                               capture_output=True, text=True, timeout=600)
    (output / 'grader-self-test.json').write_text(json.dumps({
        'exit': self_test.returncode, 'stdout': self_test.stdout, 'stderr': self_test.stderr,
    }, indent=2) + '\n')
    if self_test.returncode:
        raise SystemExit('Acceptance grader self-test failed; no comparison run')
    records = []
    for index, (slot, repetition) in enumerate(schedule):
        with tempfile.TemporaryDirectory(prefix='report-comparison-') as temporary:
            root = Path(temporary)
            package = root / 'package'
            shutil.copytree(sources[slot], package, symlinks=True)
            result_path = output / f'{index:02d}-{slot}-r{repetition}.json'
            argv = [sys.executable, str(suite), '--package', str(package), '--output', str(result_path)]
            env = os.environ.copy()
            env.pop('NODE_OPTIONS', None)
            start = time.monotonic()
            try:
                run = subprocess.run(argv, cwd=root, env=env, capture_output=True, text=True, timeout=600)
                record = dict(exit=run.returncode, stdout=run.stdout, stderr=run.stderr)
            except subprocess.TimeoutExpired as error:
                record = dict(exit=None, timeout=True, stdout=str(error.stdout or ''), stderr=str(error.stderr or ''))
            record.update(slot=slot, repetition=repetition, command=argv,
                          elapsed_seconds=time.monotonic() - start,
                          package_unchanged=manifest(package) == registration['manifests'][slot],
                          result_file=result_path.name if result_path.exists() else None)
            records.append(record)
            (output / 'runs.json').write_text(json.dumps(records, indent=2) + '\n')
            print(json.dumps({k: record[k] for k in ['slot', 'repetition', 'exit', 'elapsed_seconds', 'result_file']}), flush=True)
    if any(not r['package_unchanged'] for r in records):
        raise SystemExit('Package mutation detected; comparison invalid')


if __name__ == '__main__':
    main()
