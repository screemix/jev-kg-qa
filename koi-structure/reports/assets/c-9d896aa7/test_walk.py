"""Exercise frontier selection and all three limits without network access."""
import unittest
from unittest.mock import patch

import walk


class WalkTest(unittest.TestCase):
    def setUp(self):
        self.edges = [('start', 'out', f'r{i}', f'v{i}') for i in range(256)]
        self.case = {
            'id': 'test', 'question': 'Q', 'walk': [{'vertex': 'start'}],
            'answers': ['start'],
        }

    def test_shortlist_prefers_fresh_then_highest_last_scores(self):
        scored = {edge: i / 256 for i, edge in enumerate(self.edges)}
        self.assertEqual(walk.shortlist(scored), list(reversed(self.edges[2:])))
        scored[self.edges[0]] = None
        self.assertEqual(walk.shortlist(scored), [self.edges[0], *reversed(self.edges[3:])])

    def test_prefixes_and_stop(self):
        def neighbor_page(src, offset):
            return tuple(self.edges[offset:offset + walk.MAX_TRANSITIONS]) if src == 'start' else ()

        def choose(key, question, visited, history, options, labels):
            self.assertEqual(len(options), min(254, 256 - len(history)))
            self.assertTrue(set(options).isdisjoint(history))
            self.assertTrue(all(edge[0] == 'start' for edge in options))
            scores = {f'edge_{i}': i / 255 for i in range(len(options))}
            return 'edge_0', scores, 'mock'

        def answer(key, question, path, labels):
            return {'vertex': path[-1]}

        with (patch.object(walk, 'neighbor_page', neighbor_page),
              patch.object(walk, 'load_labels'),
              patch.object(walk, 'choose_transition', choose),
              patch.object(walk, 'final_decision', answer)):
            data = walk.walk(self.case, {}, '')
            self.assertEqual([o['steps'] for o in data['outcomes'].values()], [15, 20, 30])
            self.assertEqual([len(o['visited']) for o in data['outcomes'].values()], [16, 21, 31])
            for outcome in data['outcomes'].values():
                self.assertEqual(outcome['vertex'], outcome['visited'][-1])
                self.assertFalse(outcome['correct'])

        with (patch.object(walk, 'neighbor_page', neighbor_page),
              patch.object(walk, 'load_labels'),
              patch.object(walk, 'choose_transition', return_value=('STOP', {'STOP': 1}, 'mock')),
              patch.object(walk, 'final_decision', side_effect=answer) as final):
            data = walk.walk(self.case, {}, '')
            final.assert_called_once()
            for outcome in data['outcomes'].values():
                self.assertEqual((outcome['steps'], outcome['cause']), (0, 'stop'))
                self.assertTrue(outcome['correct'])

    def test_dead_end_uses_stop_and_reuses_visited_vertices(self):
        edge = self.edges[0]

        def neighbors(source, offset):
            return (edge,) if source == 'start' else ()

        def choose(key, question, visited, history, options, labels):
            if not history:
                self.assertEqual(options, [edge])
                return 'edge_0', {'edge_0': 0.9, 'STOP': 0.1}, 'mock'
            self.assertEqual(options, [])
            return 'STOP', {'STOP': 1}, 'mock'

        with (patch.object(walk, 'neighbor_page', neighbors),
              patch.object(walk, 'load_labels'),
              patch.object(walk, 'choose_transition', choose),
              patch.object(walk, 'final_decision', return_value={'vertex': 'start'}) as final):
            data = walk.walk(self.case, {}, '')
            final.assert_called_once()
            for outcome in data['outcomes'].values():
                self.assertEqual(outcome['visited'], ('start', 'v0'))
                self.assertEqual((outcome['steps'], outcome['cause']), (1, 'dead_end'))


if __name__ == '__main__':
    unittest.main()
