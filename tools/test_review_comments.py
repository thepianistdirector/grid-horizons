"""Offline exercises of the installed reader with a simulated GitHub API."""
import json
import unittest
from tools import review_comments as rc
from tools import review_bound as rb

OWNER = dict(id=7, login='thepianistdirector', type='User')
ASTRA, OPUS, NEON = 'gpt-6.3-astra', 'claude-opus-5-5', 'gemini-4-neon'
HEAD, BASE, TARGET, MERGE, PRIOR = [x * 40 for x in 'abcde']
BODY = f'Built-by: {ASTRA}\nBuilt-by-effort: high\n'
PATH = rb.ROOT / rb.MODELS


def comment(i, entry):
    return dict(id=i, user=OWNER.copy(), created_at='time', updated_at='time',
                body=rc.MARKER + '\n```json\n' + json.dumps(entry) + '\n```')


class Reviews(unittest.TestCase):
    def setUp(self):
        self.pr = dict(number=27, user=OWNER.copy(), state='open', merged=False, locked=False,
                       mergeable=True, merge_commit_sha=MERGE, body=BODY,
                       head=dict(sha=HEAD, repo=dict(full_name=rb.REPO)),
                       base=dict(ref='main', sha=TARGET, repo=dict(full_name=rb.REPO)))
        self.repo = dict(full_name=rb.REPO, owner=OWNER, default_branch='main', permissions=dict(push=True))
        self.policy = json.loads(PATH.read_text())
        self.archive = self.policy['groupedReviews']
        self.pin = self.archive['pulls']['27']
        self.pin.update(candidate=HEAD, reviewed=HEAD, base=BASE)
        self.common = dict(author_model=ASTRA, author_effort='high', round=3, head_sha=HEAD, base_sha=BASE,
                           pr_body_sha256=rc.body_hash(BODY), evidence_sha256=self.pin['digest'])
        self.rows = [self.row(OPUS, 'APPROVE'), self.row(ASTRA, 'CLEAR'),
                     dict(self.common, kind='grouped_review', verdict='RECORDED', technical=1, supplementary=2,
                          repo=rb.REPO, pull_number=27, target_sha=TARGET, mode='neon-quota-outage',
                          quota_evidence_sha256=self.archive['quotaEvidence'])]
        self.run = dict(id=17, name='CI', path='.github/workflows/ci.yml', event='pull_request',
                        status='completed', conclusion='success', head_sha=HEAD, pull_requests=[dict(number=27)],
                        repository=dict(full_name=rb.REPO), head_repository=dict(full_name=rb.REPO))
        self.parents = [dict(sha=PRIOR)]
        self.override = {}
        self.writes = []

    def row(self, model, verdict, i=3, **kwargs):
        source = self.archive['sources'][str(i)]['opus' if model == OPUS else 'astra']
        return dict(self.common, reviewer_model=model, effort='high', verdict=verdict, round=i,
                    review_id=source, findings=[] if verdict in ('APPROVE', 'CLEAR') else ['F1'], **kwargs)

    def comments(self):
        return [comment(i, row) for i, row in enumerate(self.rows, 1)]

    def api(self, path):
        if path in self.override:
            return self.override[path]
        if path.startswith('/commits/' + HEAD + '/statuses?'):
            return self.override.get('/commits/' + HEAD + '/statuses', [])
        if path.startswith('/compare/'):
            return dict(merge_base_commit=dict(sha=BASE if path.startswith('/compare/' + TARGET) else PRIOR))
        if path.startswith('/contents/'):
            import base64
            file = path.split('?')[0][10:]
            return dict(content=base64.b64encode((rb.ROOT / file).read_bytes()).decode())
        return {'': self.repo, '/pulls/27': self.pr, '/branches/main': dict(commit=dict(sha=TARGET)),
                '/commits/main': dict(sha=TARGET), '/commits/' + MERGE: dict(parents=[dict(sha=TARGET), dict(sha=HEAD)]),
                '/issues/27/comments?per_page=100&page=1': self.comments(),
                '/pulls?state=open&per_page=100&page=1': [self.pr],
                '/commits/' + HEAD: dict(sha=HEAD, parents=self.parents), '/actions/runs/17': self.run,
                '/actions/workflows/review-bound.yml': dict(id=8, path=rb.WORKFLOW, state='active')}[path]

    def check(self, expected=False):
        ok, reason = rc.evaluate(self.api, 27, TARGET, self.policy)
        self.assertEqual(ok, expected, reason)

    def test_archive_requires_exact_owner_pair_and_binding(self):
        self.check(True)
        for i, key, bad in [(0,'effort','medium'), (0,'reviewer_model',ASTRA), (1,'review_id','d'*64),
                            (0,'verdict','CHANGES'), (1,'verdict','APPROVE'), (1,'findings',['F']),
                            (1,'pr_body_sha256','b'*64), (0,'head_sha',BASE), (0,'base_sha',TARGET),
                            (2,'quota_evidence_sha256','c'*64), (2,'target_sha',BASE), (2,'pull_number',28),
                            (2,'repo','other/repo'), (2,'mode','outage'), (2,'technical',True)]:
            with self.subTest(key=key):
                previous = self.rows[i][key]
                self.rows[i][key] = bad
                self.check()
                self.rows[i][key] = previous

    def test_empty_incomplete_or_different_archive(self):
        for key in ['sources', 'quotaEvidence', 'repository', 'pulls']:
            old = self.archive.pop(key)
            self.check()
            self.archive[key] = old
        for key in ['candidate', 'reviewed', 'base', 'digest', 'opus', 'astra', 'round']:
            old = self.pin[key]
            self.pin[key] = PRIOR
            self.check()
            self.pin[key] = old
        self.policy['groupedReviews'] = {}
        self.check()

    def test_comment_origin_and_revocation(self):
        for index in range(3):
            for patch in [dict(user=dict(id=8, login=OWNER['login'])), dict(updated_at='new'),
                          dict(body=rc.MARKER + '\n```json\n{\n```'), dict(body=rc.MARKER + ' extra')]:
                comments = self.comments()
                comments[index].update(patch)
                self.override['/issues/27/comments?per_page=100&page=1'] = comments
                self.check()
        self.override.clear()
        self.rows.insert(1, self.row(OPUS, 'CHANGES'))
        self.rows[-1]['supplementary'] = 3
        self.check()
        self.rows.pop(1)
        self.rows[-1]['supplementary'] = 2
        self.rows.append(self.row(NEON, 'CHANGES'))
        self.check()

    def ordinary(self):
        self.rows = [self.row(OPUS, 'APPROVE'), self.row(NEON, 'APPROVE')]
        for i, row in enumerate(self.rows):
            row.pop('review_id')
            row.update(evidence_sha256=str(i+1)*64, author_evidence_sha256='f'*64)

    def test_independent_only_and_later_objections(self):
        self.ordinary()
        self.rows[1]['effort'] = 'xhigh'
        self.check(True)
        for model in [ASTRA, OPUS, 'gpt-6.2-astra', 'gemini-4-neon-medium', 'GPT', None]:
            self.rows[1]['reviewer_model'] = model
            self.check()
        self.ordinary()
        for effort in ['medium', None, True, ['high']]:
            self.rows[1]['effort'] = effort
            self.check()
        self.ordinary()
        self.rows.append(dict(self.rows[0], verdict='CHANGES', effort=None))
        self.check()
        self.rows[-1] = {}
        self.check()
        self.rows = self.rows[:1]
        self.check()

    def test_external_contributor_and_no_relabel(self):
        self.pr['body'] = 'Submitted independently'
        self.pr['user'] = dict(id=33)
        self.check()
        self.ordinary()
        for row in self.rows:
            row.update(author_model='external', pr_body_sha256=rc.body_hash(self.pr['body']))
            del row['author_effort']
        self.check(True)
        self.pr['user'] = OWNER
        self.check()
        for name in ['OpenAI Codex (Cloud)', 'gpt-6.2-astra', 'GPT', ASTRA + '\nBuilt-by: ' + ASTRA]:
            self.pr['body'] = BODY.replace(ASTRA, name)
            self.check()

    def correction(self):
        self.pin.update(reviewed=PRIOR, astra='FINDINGS')
        final = dict(self.rows[-1], kind='builder_correction', verdict='BUILDER_FIXED', rounds=[],
                     reviewed_parent=PRIOR, checks='python3 -m unittest', check_run_id=17)
        del final['technical'], final['supplementary']
        self.rows = []
        for i in range(1, 4):
            final['rounds'].append(dict(round=i, head_sha=PRIOR, base_sha=BASE,
                                        technical=i*2-1, supplementary=i*2))
            for model, vote in [(OPUS, 'APPROVE' if i == 3 else 'CHANGES'), (ASTRA, 'FINDINGS')]:
                self.rows.append(dict(self.row(model, vote, i), head_sha=PRIOR))
        final['fixes'] = [dict(id='F1', finding='wrong interval', correction='replay interval',
                               test='python3 -m unittest', before='accepted', after='rejected')]
        for key, head, result, proof in [('before',PRIOR,'FAIL','7'), ('after',HEAD,'PASS','8')]:
            final[key] = dict(head=head, command='python3 -m unittest', test_sha256='b'*64,
                              result=result, evidence=proof*64)
        self.rows.append(final)

    def test_correction_proof_ancestry_and_ci(self):
        self.correction()
        self.check(True)
        for key, value in [('head_sha',PRIOR), ('event','push'), ('conclusion','skipped'),
                           ('repository',{}), ('head_repository',{}), ('pull_requests',[]),
                           ('status','in_progress'), ('path','other.yml')]:
            old = self.run[key]
            self.run[key] = value
            self.check()
            self.run[key] = old
        self.parents.append(dict(sha=BASE))
        self.check()
        self.parents = [dict(sha=BASE)]
        self.check()

    def test_correction_rejects_partial_or_revoked_history(self):
        self.correction()
        last = self.rows[-1]
        for key in ('rounds','fixes','before','after','checks','reviewed_parent','check_run_id'):
            old = last.pop(key)
            self.check()
            last[key] = old
        for row, key, value in [(self.rows[4],'verdict','NEEDS_EVIDENCE'), (self.rows[2],'review_id',''),
                                (self.rows[1],'verdict','UNVERIFIED'), (self.rows[3],'findings',['extra']),
                                (last['after'],'test_sha256','a'*64), (last['before'],'result','PASS'),
                                (last['fixes'][0],'after','accepted'), (last['rounds'][0],'round',2)]:
            old = row[key]
            row[key] = value
            self.check()
            row[key] = old
        self.rows.insert(5, dict(self.rows[4], verdict='CHANGES'))
        last['rounds'][2]['supplementary'] = 7
        self.check()

    def workflow(self, signal='issue_comment', trusted=TARGET, **event_fields):
        event = dict(repository=self.repo, issue=dict(number=27, pull_request={'url':'test'}),
                     workflow_run=dict(event='pull_request', head_sha=HEAD))
        event.update(event_fields)
        env = dict(GITHUB_SHA=trusted, GITHUB_REPOSITORY=rb.REPO, GITHUB_RUN_ATTEMPT='1',
                   GITHUB_REF='refs/heads/main', GITHUB_RUN_ID='81', GITHUB_EVENT_NAME=signal)

        def post(sha, data):
            self.writes.append((sha, data))
            history = self.override.setdefault('/commits/' + HEAD + '/statuses', [])
            history.insert(0, dict(data, creator=dict(login='github-actions[bot]')))
        return rc.consume(self.api, post, env, event, self.policy)

    def test_one_status_and_no_candidate_authority(self):
        self.assertTrue(self.workflow())
        self.assertEqual(len(self.writes), 1)
        self.assertEqual(self.writes[0][0], HEAD)
        self.assertEqual(self.writes[0][1]['context'], 'review-bound')
        self.rows.clear()
        self.pr.update(models={'alias':'openai'}, approvals=['APPROVE'])
        self.assertFalse(self.workflow('workflow_run'))
        self.assertEqual(self.writes[-1][1]['state'], 'failure')
        self.pr['state'] = 'closed'
        self.workflow()
        self.assertEqual(len(self.writes), 2)

    def test_preflight(self):
        self.rows.clear()
        self.workflow()
        args = ['27', ASTRA+'@high', OPUS+'@high', NEON+'@xhigh']
        run = dict(id=81, workflow_id=8, path=rb.WORKFLOW, head_sha=TARGET, event='issue_comment',
                   status='completed', conclusion='failure', run_attempt=1)
        self.override['/actions/runs/81'] = run
        self.assertEqual(rc.preflight(self.api, 7, args), HEAD)
        for key, bad in [('event','push'), ('head_sha',HEAD), ('workflow_id',9),
                         ('status','queued'), ('run_attempt',2)]:
            self.override['/actions/runs/81'] = dict(run, **{key:bad})
            with self.assertRaises(ValueError):
                rc.preflight(self.api, 7, args)
        self.override['/actions/runs/81'] = run
        for changed in [args[:-1], args[:3]+[ASTRA+'@high'], args[:3]+[NEON+'-medium@high'],
                        args[:3]+[NEON+'@medium'], ['27','external',*args[2:]]]:
            with self.assertRaises(ValueError):
                rc.preflight(self.api, 7, changed)
        with self.assertRaises(ValueError):
            rc.preflight(self.api, 99, args)
        self.override['/commits/' + HEAD + '/statuses'] = []
        with self.assertRaises(ValueError):
            rc.preflight(self.api, 7, args)

    def test_ambiguous_and_moving_inputs(self):
        for path, result in [('/pulls?state=open&per_page=100&page=1', [self.pr, self.pr]),
                             ('/actions/workflows/review-bound.yml', dict(state='disabled')),
                             ('/commits/main',dict(sha=PRIOR)), ('/branches/main',dict(commit=dict(sha=BASE))),
                             ('/commits/'+MERGE, dict(parents=[dict(sha=HEAD)]))]:
            self.override[path] = result
            self.check()
            self.override.clear()
        calls = 0
        def drift(path):
            nonlocal calls
            if '/comments?' in path:
                calls += 1
                if calls > 1:
                    self.rows.append(self.row(OPUS, 'CHANGES'))
            return self.api(path)
        self.assertFalse(rc.evaluate(drift, 27, TARGET, self.policy)[0])

    def test_policy_cannot_authorize_itself(self):
        self.pr['number'] = 42
        self.override['/pulls/42'] = self.pr
        self.override['/issues/42/comments?per_page=100&page=1'] = self.comments()
        self.ordinary()
        self.override['/issues/42/comments?per_page=100&page=1'] = self.comments()
        self.assertFalse(rc.evaluate(self.api, 42, TARGET, self.policy)[0])

    def test_workflow_surface(self):
        workflow = (rb.ROOT / rb.WORKFLOW).read_text()
        for word in ('issue_comment:', 'workflow_run:', 'github.sha', 'persist-credentials: false',
                     'statuses: write', 'python3 -I tools/review_comments.py'):
            self.assertIn(word, workflow)
        for word in ('repository_dispatch', 'pull_request_target', 'download-artifact', 'head_sha'):
            self.assertNotIn(word, workflow)
        self.assertEqual(workflow.count(': write'), 1)
        self.assertIn('permissions: {}', (rb.ROOT/'.github/workflows/review-metadata.yml').read_text())

    def test_historical_candidate_rejects_external_claim_to_authorship(self):
        self.pr['user'] = dict(id=999)
        self.check()
        self.pr['user'] = OWNER
        self.pr['head']['repo']['full_name'] = 'other/fork'
        self.check()

    def test_pinned_registry_and_direct_eligibility(self):
        policy = json.loads(PATH.read_text())
        archive = policy['groupedReviews']
        self.assertEqual(rb.fingerprint(archive), 'c41b53a3c579254e65934d4376ec2ad878e60cd4a42ae7c4c916115f91167c4b')
        self.assertEqual(set(archive['pulls']), {'27','28','30','31'})
        for n, pin in archive['pulls'].items():
            rows = self.comments()
            subject = dict(pr=int(n), head=pin['candidate'], merge_base=pin['base'], base=TARGET)
            for i, row in enumerate(self.rows):
                row.update(evidence_sha256=pin['digest'], base_sha=pin['base'], head_sha=pin['candidate'])
                if i == 2:
                    row.update(pull_number=int(n))
                rows[i] = comment(i+1, row)
            result = rc.historical(lambda _: dict(merge_base_commit=dict(sha=pin['base'])),
                                   rc.records(rows, OWNER), subject, (ASTRA,'high','openai'), archive,
                                   rc.body_hash(BODY), policy['models'])
            self.assertEqual(result, 'Verified historical pair')

    def test_live_target_wins_over_cached_ancestor(self):
        self.pr['base']['sha'] = BASE
        self.check(True)
        self.override['/commits/' + MERGE] = dict(parents=[dict(sha=BASE), dict(sha=HEAD)])
        self.check()

    def test_checked_out_policy_must_match_installed_version(self):
        self.rows.clear()
        self.workflow()
        self.override['/contents/tools/review_comments.py?ref=' + TARGET] = dict(content='YWJj')
        with self.assertRaises(ValueError):
            rc.preflight(self.api, 7, ['27',ASTRA+'@high',OPUS+'@high',NEON+'@high'])

    def test_retired_dispatch_cli_cannot_succeed(self):
        import subprocess
        import sys
        result = subprocess.run([sys.executable, '-I', rb.__file__, 'check-audit', 'ignored.json'],
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)

    def test_alias_is_not_an_external_contributor(self):
        for label in (' Built-by: GPT', 'built-by: gpt-6.2-astra', 'Built-by: gemini-4-neon-medium'):
            with self.subTest(label=label), self.assertRaises(ValueError):
                rc.author(dict(user=dict(id=999),body=label), OWNER, self.policy['models'])

    def advance_main(self):
        tip = 'e' * 40
        self.pr['base']['sha'] = tip
        self.override['/branches/main'] = {'commit': {'sha': tip}}
        self.override['/commits/main'] = {'sha': tip}
        self.override[f'/compare/{tip}...{HEAD}'] = {'merge_base_commit': {'sha': BASE}}
        self.override['/commits/' + MERGE] = {'parents': [{'sha': tip}, {'sha': HEAD}]}
        return tip

    def test_main_advance_invalidates_historical_success(self):
        self.assertTrue(self.workflow())
        new = self.advance_main()
        self.workflow('push', ref='refs/heads/main', trusted=new)
        self.assertEqual([item['state'] for _, item in self.writes], ['success', 'failure'])
        self.assertEqual(self.writes[-1][0], HEAD)

    def test_stack_target_advance_invalidates_historical_success(self):
        self.pr['base']['ref'] = 'topic/parent'
        self.override['/branches/topic%2Fparent'] = {'commit': {'sha': TARGET}}
        self.assertTrue(self.workflow())
        new = self.advance_main()
        self.override['/commits/main'] = {'sha': TARGET}
        self.override['/branches/topic%2Fparent'] = self.override.pop('/branches/main')
        self.workflow('workflow_run', workflow_run=dict(event='push', head_branch='topic/parent', head_sha=new))
        self.assertEqual([v['state'] for _, v in self.writes], ['success', 'failure'])

    def test_target_triggers_stay_on_trusted_main(self):
        workflow = (rb.ROOT / rb.WORKFLOW).read_text()
        notify = (rb.ROOT / '.github/workflows/review-metadata.yml').read_text()
        self.assertRegex(workflow, r'push:\s+branches: \[main\]')
        self.assertIn("github.ref == 'refs/heads/main'", workflow)
        self.assertIn("github.event.workflow_run.event == 'push'", workflow)
        self.assertRegex(notify, r'push:\s+branches-ignore: \[main\]')
        self.assertIn('permissions: {}', notify)
        self.assertNotIn('checkout', notify)

    def objection(self):
        self.ordinary()
        self.rows.append(dict(self.rows[0], verdict='CHANGES', findings=['withdrawn']))
        return comment(3, self.rows[-1])

    def test_deleted_objection_stays_withdrawn(self):
        original = self.objection()
        self.assertFalse(self.workflow())
        self.rows.pop()
        self.workflow(action='deleted', comment=original)
        self.assertFalse(self.workflow('workflow_run'), 'deleted objection restored approval')

    def test_edit_removing_marker_stays_withdrawn(self):
        original = self.objection()
        self.rows.pop()
        edited = dict(original, body='removed', updated_at='later')
        self.override['/issues/27/comments?per_page=100&page=1'] = self.comments() + [edited]
        self.workflow(action='edited', comment=edited, changes={'body': {'from': original['body']}})
        self.assertFalse(self.workflow(), 'marker removal restored approval')

    def test_disappearing_objection_without_notification(self):
        self.objection()
        self.assertFalse(self.workflow())
        self.rows.pop()
        self.assertFalse(self.workflow(), 'observed objection was forgotten')

    def test_withdrawn_supplement_cannot_restore_historical_success(self):
        self.rows.append(self.row(ASTRA, 'FINDINGS'))
        self.assertFalse(self.workflow())
        self.rows.pop()
        self.assertFalse(self.workflow(), 'lost historical objection restored approval')

    def test_unrelated_deletion_does_not_revoke(self):
        self.ordinary()
        other = dict(comment(8, self.rows[0]), user=dict(id=99, login='other'))
        self.assertTrue(self.workflow(action='deleted', comment=other))
        self.assertTrue(self.workflow(action='deleted', comment=dict(other, user=OWNER, body='thanks')))

    def prepare_missing(self):
        self.rows.clear()
        self.assertFalse(self.workflow())
        self.override['/actions/runs/81'] = dict(id=81, workflow_id=8, path=rb.WORKFLOW,
            head_sha=TARGET, event='issue_comment', status='completed', conclusion='failure', run_attempt=1)
        return ['27', ASTRA+'@high', OPUS+'@high', NEON+'@high']

    def test_preflight_refuses_new_approvals(self):
        args = self.prepare_missing()
        self.ordinary()
        self.check(True)
        with self.assertRaises(ValueError):
            rc.preflight(self.api, OWNER['id'], args)

    def test_preflight_refuses_new_grouped_pair(self):
        rows = list(self.rows)
        args = self.prepare_missing()
        self.rows.extend(rows)
        self.check(True)
        with self.assertRaises(ValueError):
            rc.preflight(self.api, OWNER['id'], args)

    def test_preflight_refuses_changed_partial_evidence(self):
        args = self.prepare_missing()
        self.ordinary()
        self.rows.pop()
        with self.assertRaises(ValueError):
            rc.preflight(self.api, OWNER['id'], args)
