"""Trusted issue-comment consumer. Protocol adapted from Build Commons at 83ac4e327a24."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import review_bound as rb
else:
    from tools import review_bound as rb

require, digest, number = rb.require, rb.digest, rb.number
ASTRA, OPUS = 'gpt-6.3-astra', 'claude-opus-5-5'
MARKER = '<!-- review-bound v1 -->'
MISSING = 'Need two independent cross-family approvals'
ERRORS = (ValueError, KeyError, TypeError, AttributeError, IndexError, OSError, subprocess.SubprocessError,
          RecursionError)


def body_hash(body):
    return hashlib.sha256((body or '').strip().encode()).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def owner_comment(comment, owner):
    user = comment['user']
    return user['id'] == owner['id'] and user['login'].lower() == owner['login'].lower()


def removed_marker(event):
    if event.get('action') not in ('edited', 'deleted'):
        return False
    comment = event['comment']
    if not owner_comment(comment, event['repository']['owner']):
        return False
    if event['action'] == 'deleted':
        return comment['body'].strip().startswith(MARKER)
    old = event.get('changes', {}).get('body', {}).get('from')
    # With no previous text we cannot establish that the edit was harmless.
    return not isinstance(old, str) or old.strip().startswith(MARKER)


def evidence(get, n, owner):
    comments = [c for c in pages(get, f'/issues/{n}/comments')
                if owner_comment(c, owner) and c['body'].strip().startswith(MARKER)]
    # Keep only a commitment in the run URL fragment. Status history can veto
    # an apparent vote but never supply a missing record or grant an approval.
    sequence = [(number(c['id']), rb.fingerprint([c['body'], c['created_at'], c['updated_at']]))
                for c in comments]
    return comments, sequence


def checkpoint(n, sequence):
    return f'#rb1-{n}-{len(sequence)}-' + rb.fingerprint(sequence)


def check_history(get, n, head, sequence):
    prefix = f'#rb1-{n}-'
    seen = {}
    for item in pages(get, f'/commits/{head}/statuses'):
        if (item['context'].casefold() != 'review-bound'
                or item['creator']['login'] != 'github-actions[bot]'):
            continue
        url = item['target_url']
        require(url.startswith(rb.RUN_URL))
        run, sep, fragment = url[len(rb.RUN_URL):].partition('#')
        require(run.isdigit() and sep and fragment.startswith('rb1-'))
        if not ('#' + fragment).startswith(prefix):
            continue
        require(fragment != f'rb1-{n}-unverified', 'Owner evidence history unavailable')
        size = int(fragment.split('-')[2])
        require(0 <= size <= len(sequence), 'Owner evidence removed')
        if size not in seen:
            seen[size] = checkpoint(n, sequence[:size])
        require('#' + fragment == seen[size], 'Owner evidence changed')


def records(comments, owner):
    rows = {}
    for c in comments:
        if not owner_comment(c, owner):
            continue
        body = c['body'].strip()
        if not body.startswith(MARKER):
            continue
        key = number(c['id'])
        require(key > max(rows, default=0) and rb.written(c['created_at']) == c['updated_at'])
        match = re.fullmatch(re.escape(MARKER) + r'\s*```json\s*([\s\S]*?)\s*```', body)
        require(match and '```' not in match[1])
        row = json.loads(match[1], object_pairs_hook=unique)
        require(type(row) is dict and row)
        rows[key] = row
    return rows


def pages(get, path):
    sep = '&' if '?' in path else '?'
    for i in range(1, 101):
        rows = get(f'{path}{sep}per_page=100&page={i}')
        require(type(rows) is list)
        yield from rows
        if len(rows) < 100:
            return
    raise ValueError('Incomplete pagination')


def identity(models, model, effort):
    family = rb.family(dict(model=model, effort=effort))
    require(models[model] == family)
    return family


def author(pr, owner, models):
    lines = (pr['body'] or '').splitlines()
    names, efforts = [[line[len(k):].strip() for line in lines if line.startswith(k)]
                      for k in ('Built-by:', 'Built-by-effort:')]
    if not names and not efforts and number(pr['user']['id']) != owner['id']:
        require(not any(re.match(r'\s*built-by(?:-effort)?\s*:', line, re.I) for line in lines))
        return 'external', None, 'external'
    require(len(names) == len(efforts) == 1)
    return names[0], efforts[0], identity(models, names[0], efforts[0])


def ordinary(rows, subject, who, models, body):
    model, effort, family = who
    votes = {}
    for row in rows.values():
        if digest(row['head_sha']) != subject['head']:
            continue
        if row.get('verdict') == 'BUILDER_FIXED' or row.get('kind') == 'grouped_review':
            # Summary comments never supply a vote.
            votes.clear()
            continue
        reviewer = row.get('reviewer_model')
        group = rb.FAMILIES.get(reviewer)
        if not group:
            votes.clear()
            continue
        votes.pop(group, None)
        if group == family or row.get('verdict') != 'APPROVE':
            continue
        if (row.get('author_model') != model or row.get('author_effort') != effort
                or row.get('base_sha') != subject['merge_base'] or row.get('pr_body_sha256') != body
                or row.get('effort') not in ('high', 'xhigh') or row.get('findings', []) != []
                or not 1 <= number(row['round']) <= 3):
            continue
        identity(models, reviewer, row['effort'])
        if 'author_evidence_sha256' in row and 'evidence_sha256' in row:
            votes[group] = row
    if len(votes) < 2:
        return False
    proofs = {digest(v['evidence_sha256'], 64) for v in votes.values()}
    attribution = {digest(v['author_evidence_sha256'], 64) for v in votes.values()}
    return len(proofs) == len(votes) and len(attribution) == 1 and not proofs & attribution


def verify_ci(get, subject, final, parent):
    head = subject['head']
    rb.written(final['checks'])
    require(parent == final['reviewed_parent'])
    commit = get('/commits/' + head)
    require(commit['sha'] == head and [p['sha'] for p in commit['parents']] == [parent])
    run_id = number(final['check_run_id'])
    run = get(f'/actions/runs/{run_id}')
    require(run['id'] == run_id and run['status'] == 'completed' and run['conclusion'] == 'success'
            and run['repository']['full_name'] == run['head_repository']['full_name'] == rb.REPO
            and run['event'] == 'pull_request' and run['head_sha'] == head and run['name'] == 'CI'
            and run['path'] == '.github/workflows/ci.yml'
            and any(p['number'] == subject['pr'] for p in run['pull_requests']))


def historical(get, rows, s, who, archive, body, models):
    model, effort, _ = who
    n = s['pr']
    require(n != 42 and model == ASTRA and archive['repository'] == rb.REPO)
    pin = archive['pulls'][str(n)]
    last = rows[next(reversed(rows))]
    proof = digest(pin['digest'], 64)
    quota = digest(archive['quotaEvidence'], 64)
    require(last['mode'] == 'neon-quota-outage' and last['repo'] == rb.REPO
            and number(last['pull_number']) == n and last['target_sha'] == s['base']
            and last['head_sha'] == s['head'] == pin['candidate'] and last['base_sha'] == s['merge_base']
            and last['pr_body_sha256'] == body and last['author_model'] == model
            and last['author_effort'] == effort and 'reviewer_model' not in last
            and last['quota_evidence_sha256'] == quota and last['evidence_sha256'] == proof != quota
            and number(last['round']) == pin['round'] == 3 and pin['opus'] == 'APPROVE')
    fixed = (last['kind'], last['verdict']) == ('builder_correction', 'BUILDER_FIXED')
    if not fixed:
        require((last['kind'], last['verdict']) == ('grouped_review', 'RECORDED'))
    steps = last['rounds'] if fixed else [last]
    require(type(steps) is list and len(steps) == (3 if fixed else 1))
    require(steps[-1]['head_sha'] == pin['reviewed'] and steps[-1]['base_sha'] == pin['base'])
    refs = [number(step[k]) for step in steps for k in ('technical', 'supplementary')]
    # No missing, substituted or intervening records, including a withdrawn parent vote.
    require(list(rows) == refs + [next(reversed(rows))])
    sources = {proof, quota}
    rounds = []
    previous = None
    for i, step in enumerate(steps, 1 if fixed else 3):
        head, base = digest(step['head_sha']), digest(step['base_sha'])
        require(number(step['round']) == i and rb.merge_base(get, s['base'], head) == base)
        if previous and previous != head:
            require(rb.merge_base(get, previous, head) == previous)
        previous = head
        tech, extra = rows[step['technical']], rows[step['supplementary']]
        for row, reviewer, key, allowed in [(tech, OPUS, 'opus', rb.OPUS),
                                            (extra, ASTRA, 'astra', {'CLEAR', 'FINDINGS'})]:
            source = digest(row['review_id'], 64)
            require(source == archive['sources'][str(i)][key] and source not in sources)
            sources.add(source)
            require(row['reviewer_model'] == reviewer and row['author_model'] == model
                    and row['author_effort'] == effort and number(row['round']) == i
                    and row['head_sha'] == head and row['base_sha'] == base
                    and row['pr_body_sha256'] == body and row['evidence_sha256'] == proof
                    and row['verdict'] in allowed and type(row['findings']) is list
                    and bool(row['findings']) == (row['verdict'] not in ('APPROVE', 'CLEAR')))
            identity(models, reviewer, row['effort'])
        rounds.append(dict(round=i, head=head, base=s['base'], merge_base=base, opus=tech['verdict'],
                           astra=extra['verdict'], findings=tech['findings'] + extra['findings'],
                           evidence=rb.fingerprint([tech, extra])))
    require(rounds[-1]['opus'] == pin['opus'] and rounds[-1]['astra'] == pin['astra'])
    if not fixed:
        require(pin['astra'] == 'CLEAR')
        return 'Verified historical pair'
    fixes = last['fixes']
    require(type(fixes) is list)
    for fix in fixes:
        for field in ('finding', 'correction', 'test', 'before', 'after'):
            rb.written(fix[field])
        require(fix['before'].strip() != fix['after'].strip())
    plan = dict(subject=s, author=dict(model=model, effort=effort), author_evidence=proof,
                reviewers=[dict(model=r['reviewer_model'], effort=r['effort']) for r in (tech, extra)],
                route='BUILDER_FIXED')
    rb.validate(plan, dict(author=plan['author'], rounds=rounds, before=last['before'], after=last['after'],
                           corrections=[dict(finding=f['id'], change=f['correction']) for f in fixes]))
    verify_ci(get, s, last, previous)
    return 'Verified historical correction'


def snapshot(get, n, trusted, models):
    repo = get('')
    owner = rb.active_owner(get, repo)
    require(repo['owner']['login'].lower() == rb.REPO.split('/')[0])
    pr = get(f'/pulls/{number(n)}')
    require(n != 42 and pr['base']['repo']['full_name'] == rb.REPO and not pr['merged'])
    head = digest(pr['head']['sha'])
    branch = rb.written(pr['base']['ref'])
    target = digest(get('/branches/' + quote(branch, safe=''))['commit']['sha'])
    s = dict(pr=n, author_id=number(pr['user']['id']), base_ref=branch, base=target, head=head,
             merge_base=digest(rb.merge_base(get, target, head)), integration=digest(pr['merge_commit_sha']))
    rb.current(get, s, trusted, live_branch=target)
    require(s['merge_base'] != head)
    require([p['number'] for p in pages(get, '/pulls?state=open') if p['head']['sha'] == head] == [n])
    comments, sequence = evidence(get, n, repo['owner'])
    check_history(get, n, head, sequence)
    rows = records(comments, repo['owner'])
    return (s, author(pr, repo['owner'], models), body_hash(pr['body']), rows, owner,
            binding(pr, target, checkpoint(n, sequence)), (pr['head'].get('repo') or {}).get('full_name'))


def evaluate(get, n, trusted, policy, expected=None):
    try:
        models = policy['models']
        first = snapshot(get, n, trusted, models)
        subject, who, body, rows, owner, stamp, origin = first
        require(expected is None or stamp == expected)
        if ordinary(rows, subject, who, models, body):
            message = 'Two independent approvals'
        elif rows and rows[next(reversed(rows))].get('mode') == 'neon-quota-outage':
            require(subject['author_id'] == owner and origin == rb.REPO)
            message = historical(get, rows, subject, who, policy['groupedReviews'], body, models)
        else:
            message = MISSING
        require(first == snapshot(get, n, trusted, models))
        return message != MISSING, message
    except ERRORS:
        return False, 'Invalid or changed review evidence'


def binding(pr, target, fragment):
    return rb.fingerprint([pr['number'], pr['user']['id'], pr['head']['sha'], pr['base']['ref'],
                           target, pr['merge_commit_sha'], pr['body'], fragment])


def consume(get, post, env, event, policy):
    require(env['GITHUB_REPOSITORY'] == event['repository']['full_name'] == rb.REPO
            and env['GITHUB_REF'] == 'refs/heads/main' and env['GITHUB_RUN_ATTEMPT'] == '1')
    trusted = digest(env['GITHUB_SHA'])
    name = env['GITHUB_EVENT_NAME']
    run = event.get('workflow_run', {})
    if name == 'issue_comment' and event['issue'].get('pull_request'):
        return report(get, post, env, policy, number(event['issue']['number']), trusted, event=event)
    if name == 'push' and event['ref'] == 'refs/heads/main':
        branch = 'main'
    elif name == 'workflow_run' and run['event'] == 'push':
        # A permissions-free push notification can wake the reader, never
        # choose the policy, commit to check out, or result of the review.
        branch = rb.written(run['head_branch'])
    elif name == 'workflow_run' and run['event'] == 'pull_request':
        trigger = digest(run['head_sha'])
        for p in pages(get, '/pulls?state=open'):
            if p['head']['sha'] == trigger:
                return report(get, post, env, policy, number(p['number']), trusted, trigger=trigger)
        return True
    else:
        return True
    targets = [number(p['number']) for p in pages(get, '/pulls?state=open') if p['base']['ref'] == branch]
    passed = True
    for n in targets:
        try:
            # Do not short-circuit. Every affected head needs a fresh decision.
            if not report(get, post, env, policy, n, trusted, branch=branch):
                passed = False
        except ERRORS:
            passed = False
    return passed


def report(get, post, env, policy, n, trusted, *, trigger=None, branch=None, event=None):
    pr = get(f'/pulls/{n}')
    head = digest(pr['head']['sha'])
    if (pr['state'] != 'open' or pr['merged'] or (trigger and trigger != head)
            or (branch is not None and pr['base']['ref'] != branch)):
        return True
    fragment = f'#rb1-{n}-unverified'
    ok, reason, stamp = False, 'Unverified review evidence', ''
    try:
        require(not event or not removed_marker(event), 'Owner record removed')
        owner = get('')['owner']
        _, sequence = evidence(get, n, owner)
        fragment = checkpoint(n, sequence)
        path = '/branches/' + quote(pr['base']['ref'], safe='')
        target = digest(get(path)['commit']['sha'])
        stamp = binding(pr, target, fragment)
        ok, reason = evaluate(get, n, trusted, policy, stamp)
        live = get(f'/pulls/{n}')
        if live['state'] != 'open' or live['merged'] or live['head']['sha'] != head:
            return True
        if ok:
            # An edit or deletion may arrive while this run is checking the target.
            require(evidence(get, n, owner)[1] == sequence)
            check_history(get, n, head, sequence)
        if (binding(live, get(path)['commit']['sha'], fragment) != stamp
                or get('/commits/main')['sha'] != trusted):
            ok, reason = False, 'Revision changed'
    except ERRORS:
        ok, reason = False, 'Review history or target unavailable'
    item = dict(context='review-bound', state='success' if ok else 'failure',
                description=reason + ' ' + stamp,
                target_url=rb.RUN_URL + str(number(int(env['GITHUB_RUN_ID']))) + fragment)
    post(head, item)
    rb.confirm(get, head, item)
    return ok


def preflight(get, actor, args):
    raw, author_role, left, right = args
    require(re.fullmatch('[1-9][0-9]*', raw))
    n = int(raw)
    tip = digest(get('/commits/main')['sha'])
    workflow = get('/actions/workflows/review-bound.yml')
    for name in (rb.WORKFLOW, '.github/workflows/review-metadata.yml', rb.MODELS,
                 'tools/review_bound.py', 'tools/review_comments.py'):
        data = get(f'/contents/{name}?ref={tip}')
        require(base64.b64decode(data['content']) == (rb.ROOT / name).read_bytes())
    policy = json.loads((rb.ROOT / rb.MODELS).read_text(), object_pairs_hook=unique)
    models = policy['models']
    first = snapshot(get, n, tip, models)
    subject, (model, effort, group), _, _, owner, stamp, _ = first
    require(number(actor) == owner and get('')['permissions']['push'] is True)
    require(author_role == ('external' if model == 'external' else model + '@' + effort))
    require(len({group, identity(models, *left.split('@')), identity(models, *right.split('@'))}) == 3)
    pr = get('/pulls/' + raw)
    require(not pr['locked'])
    head = subject['head']
    status = next((v for v in get('/commits/' + head + '/statuses')
                   if v['context'].casefold() == 'review-bound'), {})
    require(status.get('creator', {}).get('login') == 'github-actions[bot]')
    url, _, fragment = status['target_url'].partition('#')
    require(stamp == binding(pr, subject['base'], '#' + fragment))
    require(status['state'] == 'failure' and status['description'] == MISSING + ' ' + stamp,
            'No current, working consumer requesting independent reviews')
    run_id = number(int(url.removeprefix(rb.RUN_URL)))
    require(url == rb.RUN_URL + str(run_id))
    run = get(f'/actions/runs/{run_id}')
    require(run['id'] == run_id and run['workflow_id'] == workflow['id'] and run['path'] == rb.WORKFLOW
            and run['event'] in ('issue_comment', 'workflow_run') and run['status'] == 'completed'
            and run['head_sha'] == tip and run['run_attempt'] == 1 and run['conclusion'] == status['state'])
    require(evaluate(get, n, tip, policy, stamp) == (False, MISSING))
    require(first == snapshot(get, n, tip, models) and not get('/pulls/' + raw)['locked'])
    rb.confirm(get, head, status)
    return head


def request(route, payload=None):
    args = ['gh', 'api', '--hostname', 'github.com', '--method', 'GET' if payload is None else 'POST', route]
    if payload is not None:
        require(re.fullmatch('repos/' + rb.REPO + '/statuses/[0-9a-f]{40}', route)
                and payload['context'] == 'review-bound' and payload['state'] in ('success','failure'))
        args.extend(['--input', '-'])
    response = subprocess.run(args, input=json.dumps(payload) if payload else None, capture_output=True,
                              text=True, check=True, timeout=15)
    return json.loads(response.stdout)


def main():
    root = 'repos/' + rb.REPO

    def get(path):
        return request(root + path)

    if sys.argv[1:2] == ['check-audit']:
        print('PREFLIGHT_OK', preflight(get, request('user')['id'], sys.argv[2:]))
        return True
    require(len(sys.argv) == 1 and os.environ['GITHUB_ACTIONS'] == 'true')
    event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    policy = json.loads((rb.ROOT / rb.MODELS).read_text(), object_pairs_hook=unique)
    return consume(get, lambda sha, item: request(root + '/statuses/' + sha, item), os.environ, event, policy)


if __name__ == '__main__':
    try:
        if not main():
            sys.exit('Review requirements not satisfied')
    except ERRORS:
        sys.exit('Stop. Missing, stale or unverifiable review evidence or consumer.')
