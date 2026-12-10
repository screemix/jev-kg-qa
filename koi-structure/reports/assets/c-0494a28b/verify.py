"""Validate recorded decisions and aggregate paired comparisons."""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

from choose import LIMITS


def verify(data, records):
    expected_ids = {case['id'] for case in data['cases']}
    assert len(expected_ids) == len(data['cases']) == 1115
    by_id = {record['id']: record['outcomes'] for record in records}
    assert len(by_id) == len(records) == 1115 and by_id.keys() == expected_ids
    totals = {limit: Counter() for limit in LIMITS}
    decisions = {}
    for case in data['cases']:
        outcomes = by_id[case['id']]
        for limit in LIMITS:
            item = outcomes[str(limit)]
            prefix = case['walk'][:limit + 1]
            path = [step['vertex'] for step in prefix]
            assert all(vertex in data['labels'] for vertex in path)
            assert item['vertex'] in path and item['steps'] == len(path) - 1
            assert item['response_id']
            cost = decisions.setdefault(item['response_id'], item['cost'])
            assert item['cost'] == cost
            action = prefix[-1]['action']
            cause = 'stop' if action == 'STOP' else 'dead_end' if action == 'forced_stop' else 'limit'
            assert item['cause'] == cause and (cause != 'limit' or item['steps'] == limit)
            correct = item['vertex'] in case['answers']
            baseline = cause == 'stop' and path[-1] in case['answers']
            reachable = any(vertex in case['answers'] for vertex in path)
            assert (correct, baseline, reachable) == (item['correct'], item['baseline'], item['reachable'])
            counts = totals[limit]
            counts.update({cause: 1, 'correct': correct, 'baseline': baseline, 'reachable': reachable,
                           'gained': correct and not baseline, 'lost': baseline and not correct,
                           f'{cause}_correct': correct})
    assert [totals[k]['baseline'] for k in LIMITS] == [174, 190, 195, 195]
    return {'by_limit': totals, 'requests': len(decisions),
            'cost_usd': round(sum(cost for cost in decisions.values() if cost is not None), 8)}


if __name__ == '__main__':
    with gzip.open(sys.argv[1], 'rt') as source:
        artifact = json.load(source)
    print(json.dumps(verify(artifact['input'], artifact['results']), indent=2))
