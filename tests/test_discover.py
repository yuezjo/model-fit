"""Synthetic picker protocol and subprocess tests. No login or network."""
import asyncio
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/model-fit/scripts'))
import discover


def model(name, *efforts, **extra):
    return dict(model=name, supportedReasoningEfforts=[dict(reasoningEffort=x) for x in efforts], **extra)


def page(*models, cursor=None):
    return dict(data=list(models), nextCursor=cursor)


class MetadataTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.thread = dict(id='this', modelProvider='account-provider', model='Example Now',
                           reasoningEffort='medium', preview='PRIVATE', turns=['PRIVATE'])
        self.calls = []

    async def run_pages(self, *pages):
        it = iter(pages)
        async def call(method, args):
            self.calls.append((method, args))
            if method == 'thread/read':
                self.assertEqual(args, dict(threadId='this', includeTurns=False))
                return dict(thread=self.thread)
            if method == 'model/list':
                self.assertEqual(args['modelProvider'], 'account-provider')
                self.assertIs(args['includeHidden'], False)
                value = next(it)
                if isinstance(value, Exception):
                    raise value
                return value
            self.assertIn(method, ['initialize', 'initialized'])
            return {}
        return await discover.inspect(call, 'this')

    async def test_pagination_hidden_default_and_no_leak(self):
        out = await self.run_pages(
            page(model('A', 'low', isDefault=True, defaultReasoningEffort='high'),
                 model('Hidden', 'max', hidden=True), cursor='more'),
            page(model('B', 'high'), model('A', 'low', 'medium')))
        self.assertEqual([v[0] for v in self.calls], ['initialize', 'initialized', 'thread/read', 'model/list', 'model/list'])
        self.assertEqual(self.calls[-1][1]['cursor'], 'more')
        self.assertEqual(out, dict(current=dict(model='Example Now', effort='medium'), coverage='complete',
                                   models=[dict(model='A', efforts=['low','medium']), dict(model='B', efforts=['high'])]))
        self.assertNotIn('PRIVATE', json.dumps(out))

    async def test_thread_choice_and_selectable_pairs_are_independent(self):
        # A thread can retain a pair that is absent from the current picker.
        out = await self.run_pages(page(model('Example Now', 'low'), model('Other', 'high')))
        self.assertEqual(out['current'], {'model': 'Example Now', 'effort': 'medium'})
        self.assertEqual(out['models'], [
            {'model': 'Example Now', 'efforts': ['low']},
            {'model': 'Other', 'efforts': ['high']},
        ])
        self.assertEqual(out['coverage'], 'complete')

    async def test_changing_current_preserves_the_same_picker(self):
        choices = page(model('One', 'light'), model('Two', 'medium'), model('Three', 'high'))
        cases = [('One', 'light'), ('Two', 'medium'), ('Three', 'high')]
        for name, effort in reversed(cases):
            with self.subTest(name=name):
                self.thread.update(model=name, reasoningEffort=effort)
                out = await self.run_pages(choices)
                self.assertEqual(out['current'], {'model': name, 'effort': effort})
                self.assertEqual(out['models'], [
                    {'model': m, 'efforts': [e]} for m, e in cases
                ])

    async def test_interrupted_discovery_keeps_observed_current_separate(self):
        out = await self.run_pages(page(model('First', 'low'), cursor='pending'), OSError())
        self.assertEqual(out['current'], {'model': 'Example Now', 'effort': 'medium'})
        self.assertEqual(out['models'], [{'model': 'First', 'efforts': ['low']}])
        self.assertEqual(out['coverage'], 'partial')

    async def test_wrong_thread_never_falls_back_to_another_account(self):
        self.thread['id'] = 'other'
        self.assertEqual(await self.run_pages(), discover.empty())

    async def test_missing_provider_keeps_selection_only(self):
        del self.thread['modelProvider']
        out = await self.run_pages()
        self.assertEqual(out['models'], [])
        self.assertEqual(out['current']['model'], 'Example Now')
        self.assertEqual(out['coverage'], 'unknown')

    async def test_no_defaults_when_current_is_missing(self):
        del self.thread['model']
        out = await self.run_pages(page(model('A', 'max', isDefault=True)))
        self.assertIsNone(out['current'])

    async def test_unknown_effort_and_invalid_label(self):
        self.thread['reasoningEffort'] = None
        out = await self.run_pages(page(model('A'),model('B\nnot metadata','high')))
        self.assertEqual(out['models'], [dict(model='A', efforts=[])])
        self.assertEqual(out['coverage'], 'partial')
        self.assertIsNone(out['current']['effort'])

    async def test_refused_or_missing_catalog(self):
        for result in (OSError('PRIVATE'), {}, {'data':None}, asyncio.TimeoutError()):
            out = await self.run_pages(result)
            self.assertEqual(out['coverage'], 'unknown')
            self.assertNotIn('PRIVATE',json.dumps(out))

    async def test_partial_page_timeout(self):
        out = await self.run_pages(page(model('A','high'),cursor='x'), asyncio.TimeoutError())
        self.assertEqual(out['models'],[dict(model='A',efforts=['high'])])
        self.assertEqual(out['coverage'],'partial')

    async def test_repeated_cursor_stops(self):
        out = await self.run_pages(page(cursor='x'),page(cursor='x'))
        self.assertEqual(out['coverage'],'partial')
        self.assertEqual(len(self.calls),5)

    async def test_bounded_pagination_and_unsupported_page(self):
        with mock.patch.object(discover,'PAGE_LIMIT',1):
            for response in (page(cursor='x'),dict(data=[model('A','high')]),page(cursor=123)):
                out = await self.run_pages(response)
                self.assertEqual(out['coverage'],'partial')

    async def test_stdin_transport_filters_notifications(self):
        proc = mock.Mock()
        proc.wait = mock.AsyncMock(return_value=0)
        proc.stdin.drain = mock.AsyncMock()
        events = [dict(method='notice',params='PRIVATE'), dict(id=1,result={}),
                  dict(id=2,result=dict(thread=self.thread)),dict(id=3,result=page(model('A','high')))]
        proc.stdout.readline = mock.AsyncMock(side_effect=[json.dumps(i).encode()+b'\n' for i in events])
        with mock.patch.object(discover.asyncio,'create_subprocess_exec', return_value=proc) as spawn:
            out = await discover.run('codex','this')
        self.assertEqual(spawn.call_args.args,('codex','app-server','--stdio'))
        self.assertEqual([json.loads(i.args[0])['method'] for i in proc.stdin.write.call_args_list],
                         ['initialize','initialized','thread/read','model/list'])
        self.assertEqual(out['coverage'],'complete')
        proc.stdin.close.assert_called_once()
        self.assertNotIn('PRIVATE',json.dumps(out))

    async def test_server_input_request_aborts_without_response(self):
        proc = mock.Mock()
        proc.wait = mock.AsyncMock(return_value=0)
        proc.stdin.drain = mock.AsyncMock()
        proc.stdout.readline = mock.AsyncMock(return_value=b'{"method":"approval","id":22}\n')
        with mock.patch.object(discover.asyncio,'create_subprocess_exec',return_value=proc):
            self.assertEqual(await discover.run('codex','this'), discover.empty())
        self.assertEqual(proc.stdin.write.call_count, 1)
        proc.stdin.close.assert_called_once()

    def test_no_untrusted_fallback(self):
        with mock.patch.object(discover,'run') as launch:
            for env in ({}, {'CODEX_THREAD_ID':'a','CODEX_APP_RUNTIME_CLI_PATH':'codex'},
                        {'CODEX_THREAD_ID':'a','CODEX_APP_RUNTIME_CLI_PATH':sys.executable},
                        {'CODEX_THREAD_ID':'../other','CODEX_APP_RUNTIME_CLI_PATH':'/bin/codex'}):
                self.assertEqual(discover.discover(env),discover.empty())
            launch.assert_not_called()


if __name__ == '__main__':
    unittest.main()
