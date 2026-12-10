"""Evaluate a second JEV decision on fixed CWQ walk prefixes."""
import concurrent.futures
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

MODEL = 'perplexity/pplx-decider-v1.2-20261016'
LIMITS = (5, 10, 15, 20)
INSTRUCTIONS = (
    'Select the vertex that best answers the original question. '
    'Use the ordered path and select one listed vertex.'
)


def decide(key, question, path, labels):
    def display(vertex):
        name = labels[vertex]
        return vertex if name == vertex else f'{name} [{vertex}]'

    choices = dict(zip((f'v{i}' for i in range(len(path))), dict.fromkeys(path)))
    payload = {'model': MODEL, 'state': json.dumps({
        'question': question, 'path': [display(vertex) for vertex in path],
    }, ensure_ascii=False), 'questions': {'answer': {
        'type': 'choice', 'instructions': INSTRUCTIONS,
        'criteria': {choice: display(vertex) for choice, vertex in choices.items()},
    }}}
    request = urllib.request.Request(
        'https://openrouter.ai/api/alpha/decisions', data=json.dumps(payload).encode(),
        headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'},
    )
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                result = json.load(response)
            choice = result.get('answers', {}).get('answer', {}).get('choice')
            if result.get('model') != MODEL or choice not in choices:
                raise ValueError('Unexpected model or answer choice')
            return {'vertex': choices[choice], 'response_id': result['id'],
                    'cost': result.get('usage', {}).get('cost')}
        except urllib.error.HTTPError as error:
            if (error.code < 500 and error.code not in (408, 429)) or attempt == 5:
                raise
        except (OSError, ValueError):
            if attempt == 5:
                raise
        time.sleep(2 ** attempt)


def evaluate(case, labels, key, output):
    destination = output / (case['id'] + '.json')
    if destination.exists():
        return
    decisions = {}
    outcomes = {}
    for limit in LIMITS:
        prefix = case['walk'][:limit + 1]
        path = tuple(step['vertex'] for step in prefix)
        last = prefix[-1]
        cause = {'STOP': 'stop', 'forced_stop': 'dead_end'}.get(
            last['action'] if isinstance(last['action'], str) else '', 'limit',
        )
        if path not in decisions:
            decisions[path] = decide(key, case['question'], path, labels)
        now = decisions[path]
        outcomes[limit] = {
            'steps': len(path) - 1, 'cause': cause, **now,
            'correct': now['vertex'] in case['answers'],
            'baseline': cause == 'stop' and path[-1] in case['answers'],
            'reachable': bool(set(path).intersection(case['answers'])),
        }
    temporary = destination.with_suffix('.tmp')
    temporary.write_text(json.dumps({'id': case['id'], 'outcomes': outcomes}))
    temporary.replace(destination)


def main():
    input_path, output_path, env_path, workers = sys.argv[1:]
    data = json.loads(Path(input_path).read_text())
    output = Path(output_path)
    output.mkdir(parents=True, exist_ok=True)
    key = re.search(r'sk-or-v1-[0-9a-f]{64}', Path(env_path).read_text()).group()
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(workers)) as pool:
        jobs = {pool.submit(evaluate, case, data['labels'], key, output): case['id']
                for case in data['cases']}
        for index, job in enumerate(concurrent.futures.as_completed(jobs), 1):
            try:
                job.result()
            except (OSError, ValueError, KeyError) as error:
                failed.append(jobs[job])
                print(f'{jobs[job]}: {type(error).__name__} {getattr(error, "code", "")}', flush=True)
            if index % 100 == 0 or index == len(jobs):
                print(f'{index}/{len(jobs)}. Failed: {len(failed)}', flush=True)
    return bool(failed)


if __name__ == '__main__':
    sys.exit(main())
