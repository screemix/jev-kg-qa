"""Compare JEV frontier walk prefixes on the same CWQ questions."""
from collections import deque
import concurrent.futures
import functools
import gzip
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from transition import MODEL, decide

FINAL_HELPER = Path(__file__).resolve().parent.parent / 'c-0494a28b'
sys.path.append(str(FINAL_HELPER))
from choose import decide as final_decision

LIMITS = (15, 20, 30)
MAX_TRANSITIONS = 254
NS = 'http://rdf.freebase.com/ns/'
GRAPH = 'https://qlever.dev/api/freebase'


def query(sparql):
    params = urllib.parse.urlencode({'query': f'PREFIX ns: <{NS}>\n{sparql}'})
    request = urllib.request.Request(
        f'{GRAPH}?{params}', headers={'Accept': 'application/sparql-results+json'},
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                return json.load(response)['results']['bindings']
        except (OSError, ValueError):
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


@functools.lru_cache(maxsize=8192)
def neighbor_page(source, offset):
    rows = query(f"""
        SELECT DISTINCT ?direction ?relation ?target WHERE {{
          {{ ns:{source} ?relation ?target . BIND("out" AS ?direction) }}
          UNION {{ ?target ?relation ns:{source} . BIND("in" AS ?direction) }}
          FILTER(REGEX(STR(?target), "^{NS.replace('.', '[.]')}[mg][.][a-z0-9_]+$"))
          FILTER(STRSTARTS(STR(?relation), STR(ns:)))
        }}
        ORDER BY STR(?relation) STR(?direction) STR(?target)
        LIMIT {MAX_TRANSITIONS} OFFSET {offset}
    """)
    return tuple((source, row['direction']['value'],
                  row['relation']['value'].removeprefix(NS),
                  row['target']['value'].removeprefix(NS)) for row in rows)


def load_frontier(frontier, pending):
    # When the unevaluated options already fill the request, later pages
    # cannot affect the shortlist. Keep their original discovery order.
    unevaluated = sum(score is None for score in frontier.values())
    while pending and unevaluated < MAX_TRANSITIONS:
        source, offset = pending.popleft()
        page = neighbor_page(source, offset)
        frontier.update(dict.fromkeys(page))
        unevaluated += len(page)
        if len(page) == MAX_TRANSITIONS:
            pending.appendleft((source, offset + len(page)))


def load_labels(labels, vertices):
    missing = sorted(set(vertices) - labels.keys())
    if missing:
        values = ' '.join(f'ns:{vertex}' for vertex in missing)
        rows = query(f"""
            SELECT ?v (MIN(STR(?name)) AS ?label) WHERE {{
              VALUES ?v {{ {values} }}
              ?v ns:type.object.name ?name .
              FILTER(LANG(?name) = "en")
            }} GROUP BY ?v
        """)
        labels.update(dict.fromkeys(missing))
        labels.update({row['v']['value'].removeprefix(NS): row['label']['value']
                       for row in rows})
        for vertex in missing:
            if labels[vertex] is None:
                labels[vertex] = vertex


def shortlist(frontier):
    fresh = [edge for edge, score in frontier.items() if score is None]
    if len(fresh) >= MAX_TRANSITIONS:
        return fresh[:MAX_TRANSITIONS]
    scored = (edge for edge, score in frontier.items() if score is not None)
    return fresh + sorted(scored, key=frontier.__getitem__, reverse=True)[
        :MAX_TRANSITIONS - len(fresh)
    ]


def choose_transition(key, question, visited, history, options, labels):
    def display(vertex):
        name = labels[vertex]
        return vertex if name == vertex else f'{name} [{vertex}]'

    state = {
        'question': question,
        'current_vertex': display(history[-1][3] if history else visited[0]),
        'history': [{'from': display(src), 'direction': direction,
                     'relation': rel, 'to': display(dst)}
                    for src, direction, rel, dst in history],
    }
    criteria = {
        f'edge_{i}': f'{direction} | {rel} | {display(dst)} | from {display(src)}'
        for i, (src, direction, rel, dst) in enumerate(options)
    }
    criteria['STOP'] = 'Stop at the current vertex and return it as the answer.'
    for attempt in range(5):
        response = {}
        try:
            response = decide(key, json.dumps(state, ensure_ascii=False), criteria)
        except (OSError, ValueError):
            if attempt == 4:
                raise
        else:
            if response.get('status', 200) not in (408, 429, 500, 502, 503, 504):
                break
        time.sleep(2 ** attempt)
    action = response.get('answers', {}).get('action', {})
    probabilities = action.get('probabilities')
    choice = action.get('choice')
    if (response.get('model') != MODEL or choice not in criteria
            or not isinstance(probabilities, dict)
            or probabilities.keys() != criteria.keys()
            or not all(type(p) in (int, float) and math.isfinite(p) and 0 <= p <= 1
                       for p in probabilities.values())):
        raise ValueError(f"Invalid transition response, HTTP {response.get('status', 200)}")
    return choice, probabilities, response['id']


def walk(case, labels, key):
    start = case['walk'][0]['vertex']
    visited = [start]
    history = []
    trace = []
    frontier = {}
    pending = deque([(start, 0)])
    prefixes = {}
    for step in range(1, max(LIMITS) + 1):
        load_frontier(frontier, pending)
        options = shortlist(frontier)
        load_labels(labels, [*visited, *(edge[3] for edge in options)])
        choice, scores, response_id = choose_transition(
            key, case['question'], visited, history, options, labels,
        )
        trace.append({'options': options, 'scores': scores,
                      'choice': choice, 'response_id': response_id})
        if choice == 'STOP':
            cause = 'dead_end' if not options else 'stop'
            break
        edge = options[int(choice.removeprefix('edge_'))]
        history.append(edge)
        del frontier[edge]
        for index, candidate in enumerate(options):
            if candidate != edge:
                frontier[candidate] = scores[f'edge_{index}']
        target = edge[3]
        if target not in visited:
            visited.append(target)
            pending.append((target, 0))
        if step in LIMITS:
            prefixes[step] = (tuple(visited), step, 'limit')
    else:
        cause = 'limit'

    answers = {}
    outcomes = {}
    for limit in LIMITS:
        path, steps, reason = prefixes.get(limit, (tuple(visited), len(history), cause))
        if path not in answers:
            answers[path] = final_decision(key, case['question'], path, labels)
        decision = answers[path]
        outcomes[limit] = {
            **decision, 'correct': decision['vertex'] in case['answers'],
            'reachable': bool(set(path).intersection(case['answers'])),
            'steps': steps, 'cause': reason, 'visited': path,
        }
    return {'id': case['id'], 'outcomes': outcomes, 'trace': trace}


def evaluate(case, starting_labels, key, output):
    destination = output / (case['id'] + '.json.gz')
    if destination.exists():
        return
    result = walk(case, starting_labels.copy(), key)
    temporary = destination.with_suffix('.tmp')
    with gzip.open(temporary, 'wt') as stream:
        json.dump(result, stream, ensure_ascii=False)
    temporary.replace(destination)


def main():
    import re

    source, output, env_file, workers, *count = sys.argv[1:]
    with gzip.open(source, 'rt') as stream:
        data = json.load(stream)['input']
    cases = data['cases'][:int(count[0])] if count else data['cases']
    output = Path(output)
    output.mkdir(exist_ok=True, parents=True)
    key = re.search(r'sk-or-v1-[0-9a-f]{64}', Path(env_file).read_text()).group()
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=int(workers)) as pool:
        jobs = {pool.submit(evaluate, case, data['labels'], key, output): case['id']
                for case in cases}
        for index, job in enumerate(concurrent.futures.as_completed(jobs), 1):
            try:
                job.result()
            except (OSError, ValueError, KeyError) as error:
                failed += 1
                print(f'{jobs[job]}: {type(error).__name__}: {error}', flush=True)
            if index % 25 == 0 or index == len(jobs):
                print(f'{index}/{len(jobs)} finished. Failed: {failed}', flush=True)
    return bool(failed)


if __name__ == '__main__':
    sys.exit(main())
