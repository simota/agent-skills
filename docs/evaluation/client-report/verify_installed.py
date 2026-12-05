#!/usr/bin/env python3
"""Verify disposable CLI install links and run the installed report entry point.

Never writes to the real user skill roots. This is a file/CLI loading probe,
not evidence that a model selected or read a skill.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('repo', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    records = []
    files = ['SKILL.md', 'reference/client-report-templates.md',
             'scripts/generate-report.js', 'templates/client-report.html']
    with tempfile.TemporaryDirectory(prefix='skill-load-') as temporary:
        base = Path(temporary)
        for cli, variable in [('claude', 'CLAUDE_DIR'), ('codex', 'CODEX_DIR'), ('agy', 'AGY_DIR')]:
            target = base / cli / 'skills'
            target.mkdir(parents=True)
            foreign = target / 'unrelated-skill'
            foreign.mkdir()
            (foreign / 'SKILL.md').write_text('Unrelated user content\n')
            command = ['make', '--no-print-directory', f'link-{cli}', f'{variable}={target}']
            for repetition in [1, 2]:
                run = subprocess.run(command, cwd=repo, capture_output=True, text=True, check=True)
                records.append(dict(cli=cli, operation='link', repetition=repetition,
                                    exit=run.returncode, stdout=run.stdout, stderr=run.stderr))
            hashes = {}
            for name in files:
                source = repo / 'launch' / name
                installed = target / 'launch' / name
                digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
                assert installed.resolve() == source.resolve()
                assert digest(installed) == digest(source)
                hashes[name] = digest(installed)
            assert (target / 'launch/_common/BOUNDARIES.md').resolve() == (repo / '_common/BOUNDARIES.md').resolve()
            fixture = base / f'{cli}-input.json'
            fixture.write_text('[]\n')
            destination = base / f'{cli}-report.html'
            run = subprocess.run(['node', str(target / 'launch/scripts/generate-report.js'),
                                  '--input', str(fixture), '--repo', 'example/project',
                                  '--as-of', '2026-12-05T23:59:59Z', '--output', str(destination)],
                                 cwd=base, capture_output=True, text=True, check=True)
            assert destination.is_file() and '対象期間' in destination.read_text()
            records.append(dict(cli=cli, operation='execute-installed-entry', hashes=hashes,
                                exit=run.returncode, stdout=run.stdout, stderr=run.stderr))
            run = subprocess.run(['make', '--no-print-directory', f'unlink-{cli}', f'{variable}={target}'],
                                 cwd=repo, capture_output=True, text=True, check=True)
            assert (foreign / 'SKILL.md').read_text() == 'Unrelated user content\n'
            assert not (target / 'launch').exists()
            records.append(dict(cli=cli, operation='unlink', exit=run.returncode,
                                stdout=run.stdout, stderr=run.stderr, foreign_content_preserved=True))
    args.output.write_text(json.dumps({'kind': 'disposable file/CLI load probe', 'records': records}, indent=2) + '\n')


if __name__ == '__main__':
    main()
