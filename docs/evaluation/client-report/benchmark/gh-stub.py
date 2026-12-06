#!/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3
import json, os, pathlib, sys
with open(os.environ['REPORT_BENCH_GH_LOG'], 'a', encoding='utf-8') as log:
    log.write(json.dumps(sys.argv[1:]) + '\n')
if sys.argv[1:3] != ['pr', 'list']:
    print('Unexpected stub command', file=sys.stderr)
    sys.exit(71)
sys.stdout.write(pathlib.Path(os.environ['REPORT_BENCH_FIXTURE']).read_text(encoding='utf-8'))
