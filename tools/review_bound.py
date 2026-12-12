"""Consume owner dispatches on the trusted default branch. Never load a PR tree."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import urllib.request

REPO = 'thepianistdirector/grid-horizons'
WORKFLOW = '.github/workflows/review-bound.yml'
ROOT = Path(__file__).resolve().parents[1]
MODELS = '.github/review-models.json'
RUN_URL = f'https://github.com/{REPO}/actions/runs/'
FAMILIES = {
    'claude-opus-5-5': 'anthropic', 'gpt-6.3-astra': 'openai',
    'gemini-4-neon': 'google', 'gemini-4-neon-high': 'google',
}
OPUS = {'APPROVE', 'NEEDS_EVIDENCE', 'CHANGES'}
SUPPLEMENTARY = {'CLEAR', 'FINDINGS', 'UNVERIFIED'}


def require(ok, message='invalid or incomplete receipt'):
    if not ok:
        raise ValueError(message)


def fields(obj, names):
    require(type(obj) is dict and set(obj) == set(names.split()))


def number(value):
    require(type(value) is int and value > 0)
    return value


def digest(value, size=40):
    require(isinstance(value, str) and re.fullmatch(f'[0-9a-f]{{{size}}}', value)
            and value != '0' * size, 'invalid digest')
    return value


def written(value):
    require(isinstance(value, str) and value.strip(), 'missing evidence text')
    return value


def family(profile):
    fields(profile, 'model effort')
    model = written(profile['model'])
    require(model in FAMILIES and profile['effort'] == 'high', 'unsupported model or effort')
    return FAMILIES[model]


def check_plan(plan):
    fields(plan, 'subject author author_evidence reviewers route')
    digest(plan['author_evidence'], 64)
    s = plan['subject']
    fields(s, 'pr author_id base_ref base merge_base head integration')
    number(s['pr'])
    number(s['author_id'])
    written(s['base_ref'])
    for key in ('base', 'merge_base', 'head', 'integration'):
        digest(s[key])
    require(s['head'] != s['merge_base'] and s['integration'] not in (s['head'], s['base']))
    models = json.loads((ROOT / MODELS).read_text(encoding='utf-8'))['models']
    require(all(models.get(k) == v for k, v in FAMILIES.items()), 'trusted model map mismatch')
    author = family(plan['author'])
    reviewers = plan['reviewers']
    require(type(reviewers) is list and len(reviewers) == 2)
    pair = [family(r) for r in reviewers]
    if plan['route'] == 'APPROVED':
        require(len({author, *pair}) == 3, 'independent model families required')
    else:
        # The Astra supplement is historical technical evidence only.
        require(plan['route'] == 'BUILDER_FIXED' and author == 'openai'
                and pair == ['anthropic', 'openai'], 'unsupported correction route')


def validate(plan, record):
    check_plan(plan)
    s = plan['subject']
    require(type(record) is dict and record.get('author') == plan['author'], 'author mismatch')
    proofs = {plan['author_evidence']}

    def evidence(row):
        key = digest(row['evidence'], 64)
        require(key not in proofs, 'repeated evidence')
        proofs.add(key)

    if plan['route'] == 'APPROVED':
        fields(record, 'author approvals')
        require(type(record['approvals']) is list and len(record['approvals']) == 2)
        for row, identity in zip(record['approvals'], plan['reviewers'], strict=True):
            fields(row, 'model effort head merge_base verdict evidence')
            require(all(row[k] == v for k, v in identity.items()))
            require(row['head'] == s['head'] and row['merge_base'] == s['merge_base']
                    and row['verdict'] == 'APPROVE', 'stale or missing approval')
            evidence(row)
        return 'APPROVED'

    fields(record, 'author rounds corrections before after')
    rounds = record['rounds']
    require(type(rounds) is list and len(rounds) == 3, 'three rounds required')
    issues = set()
    for i, row in enumerate(rounds, 1):
        fields(row, 'round head base merge_base opus astra findings evidence')
        require(number(row['round']) == i and written(row['opus']) in OPUS
                and written(row['astra']) in SUPPLEMENTARY)
        for key in ('head', 'base', 'merge_base'):
            digest(row[key])
        require(type(row['findings']) is list)
        if row['opus'] != 'APPROVE' or row['astra'] != 'CLEAR':
            require(row['findings'], 'missing findings')
        issues.update(written(item) for item in row['findings'])
        evidence(row)
    require(rounds[-1]['findings'] and type(record['corrections']) is list)
    for fix in record['corrections']:
        fields(fix, 'finding change')
        written(fix['change'])
        require(written(fix['finding']) in issues)
        issues.remove(fix['finding'])
    require(not issues, 'unaddressed finding')
    prior = rounds[-1]['head']
    require(prior != s['head'], 'correction must change the reviewed head')
    for key, head, result in [('before', prior, 'FAIL'), ('after', s['head'], 'PASS')]:
        test = record[key]
        fields(test, 'head result command test_sha256 evidence')
        digest(test['test_sha256'], 64)
        require(test['head'] == head and test['result'] == result)
        written(test['command'])
        evidence(test)
    for key in ('command', 'test_sha256'):
        require(record['before'][key] == record['after'][key], 'regression test changed')
    return 'BUILDER_FIXED'


def merge_base(api, base, head):
    return api(f'/compare/{base}...{head}')['merge_base_commit']['sha']


def current(api, subject, trusted):
    require(api('/commits/main')['sha'] == trusted, 'default branch moved')
    p = api(f"/pulls/{subject['pr']}")
    require(p['state'] == 'open' and p['mergeable'] is True and p['number'] == subject['pr']
            and (subject['base_ref'] != 'main' or subject['base'] == trusted)
            and p['user']['id'] == subject['author_id']
            and p['head']['sha'] == subject['head'] and p['base']['sha'] == subject['base']
            and p['base']['ref'] == subject['base_ref']
            and p['merge_commit_sha'] == subject['integration'], 'PR binding changed')
    require(merge_base(api, subject['base'], subject['head']) == subject['merge_base'], 'wrong merge base')
    parents = api('/commits/' + subject['integration'])['parents']
    require([p['sha'] for p in parents] == [subject['base'], subject['head']], 'stale integration')


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def active_owner(api, repo):
    require(repo['full_name'] == REPO and repo['owner']['type'] == 'User' and repo['default_branch'] == 'main')
    workflow = api('/actions/workflows/review-bound.yml')
    require(workflow.get('state') == 'active' and workflow.get('path') == WORKFLOW, 'consumer unavailable')
    return number(repo['owner']['id'])


def revisions(plan):
    return plan['subject']['integration'], plan['subject']['head']


def pending(plan, run_id):
    return dict(context='review-bound', state='pending', description='Awaiting owner evidence ' + fingerprint(plan),
                target_url=RUN_URL + str(run_id))


def confirm(api, sha, expected):
    rows = api('/commits/' + sha + '/statuses')
    require(isinstance(rows, list), 'status readback unavailable')
    last = next((r for r in rows if r['context'].casefold() == expected['context']), {})
    require(last.get('creator', {}).get('login') == 'github-actions[bot]' and
            all(last.get(k) == v for k, v in expected.items()), 'receipt path missing or superseded')


def preflight(api, plan, trusted, owner, run_id):
    run = api(f'/actions/runs/{number(run_id)}')
    require(run['event'] == 'repository_dispatch' and run['actor']['id'] == owner and run['id'] == run_id
            and run['path'] == WORKFLOW and run['head_sha'] == trusted and run['run_attempt'] == 1
            and run['display_title'] == 'review-bound-preflight' and run['status'] == 'completed'
            and run['conclusion'] == 'success', 'preflight not verified')
    for sha in revisions(plan):
        confirm(api, sha, pending(plan, run_id))


def check_audit(request, api):
    """Read-only launch gate for an audit runner using the installed policy."""
    fields(request, 'plan preflight')
    plan = request['plan']
    check_plan(plan)
    require(plan['route'] == 'APPROVED', 'correction records cannot launch audits')
    owner = active_owner(api, api(''))
    trusted = digest(api('/commits/main')['sha'])
    for name in (MODELS, 'tools/review_bound.py'):
        data = api(f'/contents/{name}?ref={trusted}')
        require(data.get('content') and base64.b64decode(data['content']) == (ROOT / name).read_bytes(),
                'installed policy mismatch')
    preflight(api, plan, trusted, owner, request['preflight'])
    current(api, plan['subject'], trusted)
    return 'PREFLIGHT_OK'


def receive(event, env, api):
    owner = active_owner(api, event['repository'])
    trusted = digest(env['GITHUB_SHA'])
    require(env['GITHUB_REPOSITORY'] == REPO and env['GITHUB_EVENT_NAME'] == 'repository_dispatch'
            and env['GITHUB_REF'] == 'refs/heads/main' and env['GITHUB_RUN_ATTEMPT'] == '1'
            and number(event['sender']['id']) == owner and str(owner) == env['GITHUB_ACTOR_ID'],
            'trusted owner dispatch required')
    action = event['action']
    require(action in ('review-bound-preflight', 'review-bound-receipt'))
    probe = action == 'review-bound-preflight'
    payload = event['client_payload']
    fields(payload, 'plan' if probe else 'plan preflight record')
    plan = payload['plan']
    check_plan(plan)
    subject = plan['subject']
    current(api, subject, trusted)
    run_id = number(int(env['GITHUB_RUN_ID']))

    def publish(item):
        for sha in revisions(plan):
            api('/statuses/' + sha, item)
            confirm(api, sha, item)

    if probe:
        publish(pending(plan, run_id))
        return 'PREFLIGHT'

    preflight(api, plan, trusted, owner, payload['preflight'])
    record = payload['record']
    decision = validate(plan, record)
    if decision == 'BUILDER_FIXED':
        successor = subject['head']
        for row in reversed(record['rounds']):
            head = row['head']
            require(merge_base(api, row['base'], head) == row['merge_base'], 'wrong historical base')
            if head != successor:
                require(merge_base(api, head, successor) == head, 'unrelated reviewed revision')
            successor = head
    current(api, subject, trusted)
    item = dict(context='review-bound', target_url=RUN_URL + str(run_id),
                description=decision + ' receipt SHA-256 ' + fingerprint(payload))
    if decision == 'APPROVED':
        publish(dict(item, state='success'))
    else:
        publish(dict(item, state='pending'))
        publish(dict(item, context='review-bound/evidence', state='success'))
    return decision


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def github(path, data=None):
    headers = {'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'}
    if data is not None or os.environ.get('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    req = urllib.request.Request('https://api.github.com/repos/' + REPO + path,
                                 data=json.dumps(data).encode() if data else None,
                                 headers=headers)
    with urllib.request.build_opener(NoRedirect).open(req, timeout=15) as response:
        return json.load(response)


if __name__ == '__main__':
    try:
        if len(sys.argv) == 3 and sys.argv[1] == 'check-audit':
            print(check_audit(json.loads(Path(sys.argv[2]).read_text()), github))
        else:
            require(len(sys.argv) == 1)
            print(receive(json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text()), os.environ, github))
    except (KeyError, TypeError, ValueError, OSError, IndexError):
        sys.exit('review-bound rejected missing, inconsistent or unverifiable evidence')
