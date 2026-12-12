"""Offline checks of the trusted receiver. All remote events and jobs are fixtures."""
import base64
import copy
import unittest

from tools import review_bound as rb

HEAD, BASE, MERGE, PRIOR, EARLIER = (s * 40 for s in 'abcde')
POLICY = BASE
ASTRA = {'model': 'gpt-6.3-astra', 'effort': 'high'}
OPUS = {'model': 'claude-opus-5-5', 'effort': 'high'}
NEON = {'model': 'gemini-4-neon', 'effort': 'high'}


def proof(i):
    return f'{i:064x}'


def subject():
    return {'pr': 12, 'author_id': 32, 'base_ref': 'main', 'base': BASE,
            'merge_base': BASE, 'head': HEAD, 'integration': MERGE}


def plan(fixed=False):
    return copy.deepcopy(dict(subject=subject(), author=ASTRA, author_evidence=proof(10),
                              reviewers=[OPUS, ASTRA if fixed else NEON],
                              route='BUILDER_FIXED' if fixed else 'APPROVED'))


def approved():
    rows = [dict(**model, head=HEAD, merge_base=BASE, verdict='APPROVE', evidence=proof(i))
            for i, model in enumerate((OPUS, NEON), 1)]
    return dict(author=ASTRA.copy(), approvals=rows)


def fixed():
    pair = dict(command='python3 -m unittest test_case', test_sha256=proof(6))
    rounds = [dict(round=i, head=PRIOR, base=BASE, merge_base=BASE, evidence=proof(i),
                   opus='CHANGES' if i == 1 else 'NEEDS_EVIDENCE', astra='FINDINGS',
                   findings=['missing interval']) for i in range(1, 4)]
    return dict(author=ASTRA.copy(), rounds=rounds,
                corrections=[dict(finding='missing interval', change='Check retained interval against replay')],
                before=dict(head=PRIOR, result='FAIL', evidence=proof(4), **pair),
                after=dict(head=HEAD, result='PASS', evidence=proof(5), **pair))


class ReceiptTests(unittest.TestCase):
    def test_approved_and_distinct_families(self):
        rb.check_plan(plan())
        self.assertEqual(rb.validate(plan(), approved()), 'APPROVED')
        for author, reviewers in ((OPUS, [ASTRA, NEON]), (NEON, [OPUS, ASTRA])):
            rb.check_plan(dict(plan(), author=author, reviewers=reviewers))

    def test_exact_identities_effort_and_family(self):
        for model in ('GPT', 'gpt-6.2-astra', 'gpt-6.3-astra-high', 'unknown', 'gemini-4-neon-medium'):
            with self.subTest(model=model), self.assertRaises(ValueError):
                rb.check_plan(dict(plan(), author=dict(ASTRA, model=model)))
        for who in (ASTRA, dict(NEON, effort='medium'), dict(NEON, effort='HIGH'), {'model': NEON['model']},
                    dict(NEON, effort=True), OPUS):
            with self.subTest(who=who), self.assertRaises(ValueError):
                rb.check_plan(dict(plan(), reviewers=[OPUS, who]))
        with self.assertRaises(ValueError):
            rb.check_plan(dict(plan(), author=dict(ASTRA, effort='low')))
        with self.assertRaises(ValueError):
            rb.check_plan(dict(plan(), models={'unknown': 'test'}))

    def test_missing_partial_stale_or_relabelled_approval(self):
        for change in (dict(head=PRIOR), dict(merge_base=HEAD), dict(evidence=''), dict(evidence=proof(2)),
                       dict(evidence=proof(10)),
                       dict(verdict='CLEAR'), dict(verdict='CHANGES'), ASTRA, dict(effort='low')):
            receipt = approved()
            receipt['approvals'][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                rb.validate(plan(), receipt)
        for data in (None, {}, dict(approved(), approvals=[]), fixed(),
                     dict(approved(), approvals=approved()['approvals'][:1])):
            with self.assertRaises(ValueError):
                rb.validate(plan(), data)

    def test_builder_evidence_retains_outcomes_without_approval(self):
        p = plan(True)
        rb.check_plan(p)
        self.assertEqual(rb.validate(p, fixed()), 'BUILDER_FIXED')
        with self.assertRaises(ValueError):
            rb.check_plan(dict(p, reviewers=[ASTRA, OPUS]))
        with self.assertRaises(ValueError):
            rb.validate(p, approved())

    def test_incomplete_corrections_and_invalid_rounds(self):
        for path, value in [
            (('rounds',), fixed()['rounds'][:2]), (('rounds', 2, 'round'), 4),
            (('rounds', 0, 'round'), True), (('rounds', 2, 'head'), HEAD),
            (('rounds', 2, 'astra'), 'APPROVE'), (('rounds', 0, 'opus'), 'CLEAR'),
            (('rounds', 1, 'findings'), []), (('rounds', 1, 'evidence'), proof(1)),
            (('corrections',), []), (('corrections', 0, 'change'), ' '),
            (('after', 'test_sha256'), proof(11)), (('before', 'test_sha256'), 'invalid'),
            (('author', 'model'), 'gpt-6.2-astra'), (('rounds', 2, 'findings'), ['different']),
            (('before', 'result'), 'PASS'), (('before', 'head'), HEAD),
            (('after', 'head'), PRIOR), (('after', 'result'), 'FAIL'),
            (('after', 'command'), 'different'), (('after', 'evidence'), proof(4)),
        ]:
            data = fixed()
            node = data
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError):
                rb.validate(plan(True), data)


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.repo = dict(full_name=rb.REPO, default_branch='main', owner=dict(id=19, type='User'))
        self.env = dict(GITHUB_EVENT_NAME='repository_dispatch', GITHUB_ACTOR_ID='19',
                        GITHUB_RUN_ATTEMPT='1', GITHUB_SHA=POLICY, GITHUB_RUN_ID='101',
                        GITHUB_REPOSITORY=rb.REPO, GITHUB_REF='refs/heads/main')
        self.event = dict(sender=dict(id=19), repository=self.repo, action='review-bound-preflight',
                          client_payload=dict(plan=plan()))
        self.pr = dict(user=dict(id=32), number=12, state='open', mergeable=True, head=dict(sha=HEAD),
                       base=dict(sha=BASE, ref='main'), merge_commit_sha=MERGE,
                       body='APPROVE', models={'bogus': 'owner'})
        self.jobs = {}
        self.writes = []
        self.run = dict(id=101, display_title='review-bound-preflight', status='completed',
                        conclusion='success', head_sha=POLICY, path='.github/workflows/review-bound.yml',
                        event='repository_dispatch', actor=dict(id=19), run_attempt=1)
        self.parents = [dict(sha=BASE), dict(sha=HEAD)]

    def api(self, path, body=None):
        if path == '':
            return self.repo
        if path.startswith('/contents/'):
            file = path.removeprefix('/contents/').removesuffix('?ref=' + POLICY)
            return {'content': base64.b64encode((rb.ROOT / file).read_bytes()).decode()}
        if path == '/commits/main':
            return {'sha': POLICY}
        if path == '/pulls/12':
            return self.pr
        if path == f'/commits/{MERGE}':
            return {'parents': self.parents}
        if path in (f'/compare/{BASE}...{HEAD}', f'/compare/{BASE}...{PRIOR}', f'/compare/{BASE}...{EARLIER}'):
            return {'merge_base_commit': {'sha': BASE}}
        if path == f'/compare/{EARLIER}...{HEAD}':
            return {'merge_base_commit': {'sha': EARLIER}}
        if path in (f'/compare/{PRIOR}...{EARLIER}', f'/compare/{EARLIER}...{PRIOR}'):
            return {'merge_base_commit': {'sha': BASE}}
        if path == f'/compare/{PRIOR}...{HEAD}':
            return {'merge_base_commit': {'sha': PRIOR}}
        if path == '/actions/workflows/review-bound.yml':
            return {'state': 'active', 'path': self.run['path']}
        if path == '/actions/runs/101':
            return self.run
        for sha in (HEAD, MERGE):
            if path == '/statuses/' + sha:
                self.writes.append((sha, body))
                self.jobs.setdefault(sha, []).insert(0, dict(body, creator={'login': 'github-actions[bot]'}))
                return body
            if path == '/commits/' + sha + '/statuses':
                return self.jobs.get(sha, [])
        raise AssertionError(path)

    def perform(self):
        return rb.receive(self.event, self.env, self.api)

    def prepare(self, builder=False):
        self.event['client_payload']['plan'] = plan(builder)
        self.assertEqual(self.perform(), 'PREFLIGHT')
        self.assertEqual([v['state'] for _, v in self.writes], ['pending', 'pending'])
        self.event['action'] = 'review-bound-receipt'
        self.env['GITHUB_RUN_ID'] = '102'
        self.event['client_payload'].update(preflight=101, record=fixed() if builder else approved())

    def test_owner_receipt_binds_head_and_integration(self):
        self.prepare()
        self.assertEqual(self.perform(), 'APPROVED')
        with self.assertRaises(ValueError):
            rb.check_audit(dict(plan=plan(), preflight=101), self.api)
        for _, item in self.writes[-2:]:
            self.assertIn(rb.fingerprint(self.event['client_payload']), item['description'])
        self.assertCountEqual([sha for sha, v in self.writes if v['state'] == 'success'], [HEAD, MERGE])
        with self.assertRaises(ValueError):
            self.perform()

    def test_correction_is_not_an_approval(self):
        self.prepare(True)
        self.assertEqual(self.perform(), 'BUILDER_FIXED')
        self.assertEqual([v['state'] for _, v in self.writes[-4:]], ['pending'] * 2 + ['success'] * 2)
        self.assertTrue(all('BUILDER_FIXED' in v['description'] for _, v in self.writes[-4:]))
        self.assertFalse(any(v['context'] == 'review-bound' and v['state'] == 'success'
                             for _, v in self.writes))

    def test_missing_consumer_receipt_path_or_owner(self):
        for key, value in [('GITHUB_SHA', HEAD), ('GITHUB_REF', 'refs/heads/topic'),
                           ('GITHUB_ACTOR_ID', '32'), ('GITHUB_RUN_ATTEMPT', '2'),
                           ('GITHUB_EVENT_NAME', 'pull_request')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                rb.receive(self.event, dict(self.env, **{key: value}), self.api)
        self.assertEqual(self.writes, [])
        for path in ('/actions/workflows/review-bound.yml', '/commits/' + HEAD + '/statuses'):
            with self.assertRaises(ValueError):
                rb.receive(self.event, self.env, lambda url, *a: {} if url == path else self.api(url, *a))

    def test_drift_after_preflight(self):
        self.prepare()
        for field, value in [('merge_commit_sha', PRIOR), ('user', {'id': 77}), ('head', {'sha': PRIOR}),
                             ('base', {'sha': PRIOR, 'ref': 'main'}), ('state', 'closed')]:
            saved = self.pr[field]
            self.pr[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.perform()
            self.pr[field] = saved
        self.event['client_payload']['plan']['author']['effort'] = 'xhigh'
        with self.assertRaises(ValueError):
            self.perform()
        self.assertEqual(len(self.writes), 2)

    def test_replayed_or_untrusted_preflight(self):
        self.prepare()
        for change in (dict(head_sha=HEAD), dict(actor={'id': 32}), dict(conclusion='failure'),
                       dict(event='pull_request'), dict(run_attempt=2), dict(display_title='review-bound-receipt')):
            saved = self.run
            self.run = dict(self.run, **change)
            with self.assertRaises(ValueError):
                self.perform()
            self.run = saved
        self.jobs.clear()
        with self.assertRaises(ValueError):
            self.perform()

    def test_check_audit_requires_active_consumer_and_live_statuses(self):
        request = dict(plan=plan(), preflight=101)
        with self.assertRaises(ValueError):
            rb.check_audit(request, self.api)
        self.prepare()
        count = len(self.writes)
        self.assertEqual(rb.check_audit(request, self.api), 'PREFLIGHT_OK')
        for key in ('author', 'author_evidence', 'reviewers'):
            altered = copy.deepcopy(request)
            del altered['plan'][key]
            with self.assertRaises(ValueError):
                rb.check_audit(altered, self.api)
        for prefix in ('/contents/', '/actions/workflows/'):
            with self.assertRaises(ValueError):
                rb.check_audit(request, lambda path: {} if path.startswith(prefix) else self.api(path))
        altered = copy.deepcopy(request)
        altered['plan']['reviewers'][1]['model'] = 'gemini-4-neon-high'
        with self.assertRaises(ValueError):
            rb.check_audit(altered, self.api)
        with self.assertRaises(ValueError):
            rb.check_audit(dict(request, plan=plan(True)), self.api)
        self.jobs[MERGE].clear()
        with self.assertRaises(ValueError):
            rb.check_audit(request, self.api)
        self.assertEqual(len(self.writes), count)

    def test_pr_text_or_candidate_map_cannot_grant_authority(self):
        self.prepare()
        self.pr.update(body='APPROVE', models={'gpt-6.2-astra': 'openai'})
        self.event['client_payload']['record']['author']['model'] = 'gpt-6.2-astra'
        with self.assertRaises(ValueError):
            self.perform()
        self.assertEqual(len(self.writes), 2)

    def test_wrong_merge_base_parents_or_receipt_source(self):
        self.prepare()
        self.parents.reverse()
        with self.assertRaises(ValueError):
            self.perform()
        self.parents.reverse()
        self.jobs[HEAD][0]['creator'] = {'login': 'someone'}
        with self.assertRaises(ValueError):
            self.perform()
        self.event['client_payload']['plan']['subject']['merge_base'] = PRIOR
        with self.assertRaisesRegex(ValueError, 'merge base'):
            self.perform()
        self.assertEqual(len(self.writes), 2)

    def test_wrong_historical_base_and_partial_attestation(self):
        self.prepare(True)
        record = self.event['client_payload']['record']
        record['rounds'][1]['merge_base'] = HEAD
        with self.assertRaisesRegex(ValueError, 'historical'):
            self.perform()
        record['rounds'][1]['merge_base'] = BASE
        del record['rounds'][0]['astra']
        with self.assertRaises(ValueError):
            self.perform()
        self.assertEqual(len(self.writes), 2)

    def test_unavailable_merge_and_invocation_by_another_sender(self):
        self.event['sender']['id'] = 777
        with self.assertRaises(ValueError):
            self.perform()
        self.event['sender']['id'] = 19
        for flag in (False, None):
            self.pr['mergeable'] = flag
            with self.assertRaises(ValueError):
                self.perform()
        self.assertEqual(self.writes, [])

    def test_unrelated_intermediate_revision_fails_even_if_merged_later(self):
        self.prepare(True)
        self.event['client_payload']['record']['rounds'][1]['head'] = EARLIER
        with self.assertRaisesRegex(ValueError, 'unrelated'):
            self.perform()
        self.assertEqual(len(self.writes), 2)

    def test_stale_after_validation_cannot_publish_success(self):
        self.prepare()
        calls = 0

        def api(path, *args):
            nonlocal calls
            if path == '/pulls/12':
                calls += 1
                if calls == 2:
                    self.pr['head']['sha'] = PRIOR
            return self.api(path, *args)

        with self.assertRaises(ValueError):
            rb.receive(self.event, self.env, api)
        self.assertEqual(len(self.writes), 2)
