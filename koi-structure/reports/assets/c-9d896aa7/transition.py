import json
import urllib.error
import urllib.request

MODEL = 'perplexity/pplx-decider-v1.2-20261016'
INSTRUCTIONS = (
    'Select the relationship and neighboring vertex that best advance the walk '
    'toward an answer to the original question. Use the current vertex and the '
    'ordered history of traversed relationships and vertices. Select STOP if the '
    'current vertex already answers the original question. Select one listed option.'
)
def decide(key, state, criteria):
    payload = {'model': MODEL, 'state': state, 'questions': {
        'action': {'type': 'choice', 'instructions': INSTRUCTIONS, 'criteria': criteria}}}
    request = urllib.request.Request(
        'https://openrouter.ai/api/alpha/decisions', data=json.dumps(payload).encode(),
        headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        return {'status': error.code, 'error': json.load(error).get('error', {})}
