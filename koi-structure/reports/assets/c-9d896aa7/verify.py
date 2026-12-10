"""Verify every saved trajectory and aggregate outcomes."""
from collections import Counter
import gzip
import json
import math
from pathlib import Path
import sys

LIMITS = (15, 20, 30)


def check(case, record):
    assert record['id'] == case['id']
    visited = [case['walk'][0]['vertex']]
    traversed = set()
    previous_scores = {}
    cause = 'limit'
    prefixes = {}
    for decision in record['trace']:
        assert cause == 'limit' and len(traversed) < max(LIMITS)
        options = list(map(tuple, decision['options']))
        keys = {f'edge_{i}' for i in range(len(options))} | {'STOP'}
        assert len(options) == len(set(options)) <= 254
        assert not traversed.intersection(options)
        assert all(edge[0] in visited for edge in options)
        assert set(decision['scores']) == keys and decision['response_id']
        assert all(math.isfinite(p) and 0 <= p <= 1 for p in decision['scores'].values())
        fresh_count = sum(edge not in previous_scores for edge in options)
        assert all(edge not in previous_scores for edge in options[:fresh_count])
        ranked = sorted(previous_scores.values(), reverse=True)[:254 - fresh_count]
        assert [previous_scores[edge] for edge in options[fresh_count:]] == ranked
        previous_scores.update(
            (edge, decision['scores'][f'edge_{i}']) for i, edge in enumerate(options)
        )

        choice = decision['choice']
        assert choice in keys
        if choice == 'STOP':
            cause = 'stop' if options else 'dead_end'
        else:
            edge = options[int(choice.removeprefix('edge_'))]
            traversed.add(edge)
            del previous_scores[edge]
            if edge[3] not in visited:
                visited.append(edge[3])
            prefixes[len(traversed)] = list(visited)

    assert cause != 'limit' or len(traversed) == max(LIMITS)
    assert set(record['outcomes']) == set(map(str, LIMITS))
    for limit in LIMITS:
        outcome = record['outcomes'][str(limit)]
        steps = min(limit, len(traversed))
        expected_cause = 'limit' if steps == limit else cause
        expected_visited = prefixes[steps] if steps else visited[:1]
        assert outcome['steps'] == steps and outcome['cause'] == expected_cause
        assert outcome['visited'] == expected_visited and outcome['response_id']
        assert outcome['vertex'] in expected_visited
        assert outcome['correct'] == (outcome['vertex'] in case['answers'])
        assert outcome['reachable'] == bool(set(expected_visited).intersection(case['answers']))


def main():
    sample, run = map(Path, sys.argv[1:])
    with gzip.open(sample, 'rt') as stream:
        cases = json.load(stream)['input']['cases']
    indexed_cases = {case['id']: case for case in cases}
    assert len(indexed_cases) == len(cases) == 1115
    metrics = {str(limit): Counter() for limit in LIMITS}
    paired = {f'{a}-{b}': Counter() for a, b in zip(LIMITS, LIMITS[1:])}
    seen = set()
    with gzip.open(run, 'rt') as stream:
        for line in stream:
            record = json.loads(line)
            case_id = record['id']
            assert case_id not in seen
            seen.add(case_id)
            check(indexed_cases[case_id], record)
            for limit, outcome in record['outcomes'].items():
                metrics[limit]['correct'] += outcome['correct']
                metrics[limit]['reachable'] += outcome['reachable']
                metrics[limit][outcome['cause']] += 1
            for interval, counts in paired.items():
                a, b = interval.split('-')
                before = record['outcomes'][a]['correct']
                after = record['outcomes'][b]['correct']
                counts['new_correct'] += not before and after
                counts['lost_correct'] += before and not after
    assert seen == indexed_cases.keys(), f'Missing {len(indexed_cases.keys() - seen)} questions'
    print(json.dumps({'questions': len(seen), 'limits': metrics, 'paired': paired}, indent=2))


if __name__ == '__main__':
    main()
