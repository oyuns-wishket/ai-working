import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/screening.py'
spec = importlib.util.spec_from_file_location('adapter', SCRIPT)
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.env = patch.dict(os.environ, {'XDG_STATE_HOME': str(self.root)})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.state = {'run_id': 'abcdef123456', 'session_id': 'parent', 'status': 'running', 'steps': {}}
        self.step = {'name': 'intake', 'skill': 'fde-screening:intake'}
        self.ledger = []
        self.marked = []
        self.lib = SimpleNamespace(load_state=lambda rid: self.state,
            next_step=lambda s: self.step, next_instruction=lambda s: 'intake next',
            append_ledger=lambda rid, row: self.ledger.append(row), mark_session=self.marked.append,
            active_runs=lambda: [], fsctl_cmd=lambda: 'original engine')
        self.p = patch.object(a, 'bundle', return_value=(self.root, 'fsctl', self.lib))
        self.p.start()
        self.addCleanup(self.p.stop)
        path = self.root / 'skills/intake/SKILL.md'
        path.parent.mkdir(parents=True)
        path.write_text('Canonical instruction $ARGUMENTS\npython3 "${CLAUDE_PLUGIN_ROOT}/scripts/fsctl.py" context\n')
        self.args = ['resume', 'step', self.state['run_id'], 'intake']

    def event(self, event='PreToolUse', args=None, **extra):
        d = {'hook_event_name': event, 'session_id': 'parent', 'agent_id': 'worker',
             'tool_use_id': 'call-1', 'tool_name': 'Bash',
             'tool_input': {'command': 'python3 ' + str(SCRIPT) + ' ' + ' '.join(args or self.args)}}
        d.update(extra)
        return d

    def deliver(self):
        a.hook(self.event())
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(a.main(self.args), 0)
        return buf.getvalue()

    def test_successful_delivery_requires_native_post(self):
        output = self.deliver()
        self.assertNotIn('post', [r['ev'] for r in self.ledger])
        a.hook(self.event('PostToolUse', tool_response=output))
        self.assertEqual(['pre', 'post'], [r['ev'] for r in self.ledger])
        self.assertEqual('worker', self.ledger[-1]['agent_id'])
        self.assertIn('Canonical instruction abcdef123456', output)
        self.assertNotIn('${CLAUDE_PLUGIN_ROOT}', output)
        self.assertFalse(a.pending_path(self.args).exists())

    def test_flow_name_can_differ_from_skill_directory(self):
        self.step = {'name': 'requirements', 'skill': 'fde-screening:check-requirements'}
        path = self.root / 'skills/check-requirements/SKILL.md'
        path.parent.mkdir(parents=True)
        path.write_text('canonical requirements')
        self.args[-1] = 'requirements'
        self.assertIn('canonical requirements', self.deliver())

    def test_task_engine_command_name(self):
        self.lib.tsctl_cmd = lambda: 'task engine'
        with patch.object(a, 'bundle', return_value=(self.root, 'tsctl', self.lib)):
            with patch.object(a.subprocess, 'run', return_value=SimpleNamespace(stdout='task engine plan', returncode=0)):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    a.main(['task', 'plan', '/synthetic'])
                self.assertIn(' task plan', buf.getvalue())

    def test_step_without_native_pre_fails(self):
        with self.assertRaisesRegex(ValueError, 'Native hook receipt missing'):
            a.main(self.args)

    def test_wrong_order_and_other_session_rejected(self):
        with self.assertRaisesRegex(ValueError, 'order'):
            a.hook(self.event(args=['resume', 'step', self.state['run_id'], 'score']))
        with self.assertRaisesRegex(ValueError, 'different native session'):
            a.hook(self.event(session_id='other'))

    def test_failed_truncated_or_foreign_output_does_not_authorize(self):
        for mode in ['error', 'truncated', 'receipt-only', 'foreign-call']:
            output = self.deliver()
            response = {'error':'failed', 'truncated':output.split(a.RECEIPT)[0], 'receipt-only':a.RECEIPT+output.split(a.RECEIPT)[1], 'foreign-call':output}[mode]
            a.hook(self.event('PostToolUse', tool_response=response, tool_use_id='wrong-call' if mode == 'foreign-call' else 'call-1'))
        self.assertNotIn('post', [r['ev'] for r in self.ledger])

    def test_canonical_change_between_pre_and_delivery_rejected(self):
        a.hook(self.event())
        (self.root / 'skills/intake/SKILL.md').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'changed'):
            a.main(self.args)

    def test_expired_receipt_rejected(self):
        a.hook(self.event())
        p = a.pending(self.args)
        p['at'] = 0
        a.write_pending(self.args, p)
        with self.assertRaisesRegex(ValueError, 'expired'):
            a.main(self.args)

    def test_concurrent_start_cannot_steal_session_binding(self):
        args = ['resume', 'start', '/synthetic']
        a.hook(self.event(args=args))
        with self.assertRaisesRegex(ValueError, 'in flight'):
            a.hook(self.event(args=args, session_id='other', tool_use_id='other-call'))
        self.assertEqual('parent', a.pending(args)['session_id'])

    def test_failed_start_post_releases_only_its_binding(self):
        args = ['resume', 'start', '/synthetic']
        a.hook(self.event(args=args))
        a.hook(self.event('PostToolUse', args=args, tool_response='failure', tool_use_id='foreign'))
        self.assertTrue(a.pending_path(args).exists())
        a.hook(self.event('PostToolUse', args=args, tool_response='failure'))
        self.assertFalse(a.pending_path(args).exists())

    def test_stop_respects_session_owner_and_cap(self):
        self.lib.active_runs = lambda: [self.state]
        self.lib.run_owner = lambda rid: 'worker'
        self.lib.idle_seconds = lambda rid: 0
        self.lib.policy = lambda: {'stop_block_cap': 1}
        self.lib.save_state = lambda rid, state: None
        def one_bundle(kind):
            if kind == 'task':
                raise KeyError('unconfigured')
            return self.root, 'fsctl', self.lib
        with patch.object(a, 'bundle', side_effect=one_bundle):
            self.assertIsNone(a.stop_hook({'hook_event_name': 'Stop', 'session_id': 'parent'}))
            self.assertIsNone(a.stop_hook({'hook_event_name': 'SubagentStop', 'session_id': 'parent', 'agent_id': 'other'}))
            event = {'hook_event_name': 'SubagentStop', 'session_id': 'parent', 'agent_id': 'worker'}
            self.assertEqual('block', a.stop_hook(event)['decision'])
            self.assertIsNone(a.stop_hook(event))

    def test_parent_session_binding_for_start(self):
        args = ['resume', 'start', '/synthetic']
        a.hook(self.event(args=args))
        self.assertEqual(['parent'], self.marked)
        with patch.object(a.subprocess, 'run', return_value=SimpleNamespace(stdout='', returncode=0)) as run:
            with patch.dict(os.environ, {'CODEX_THREAD_ID': 'different-child-thread'}):
                a.main(args)
        self.assertEqual('parent', run.call_args.kwargs['env']['CLAUDE_CODE_SESSION_ID'])

    def test_unrelated_calls_and_empty_stop_are_noops(self):
        self.assertIsNone(a.hook({'hook_event_name': 'PreToolUse', 'tool_input': {'command': 'echo hello'}}))
        self.assertIsNone(a.hook({'hook_event_name': 'Stop', 'session_id': 'parent'}))

    def test_structured_response_supported(self):
        output = self.deliver()
        a.hook(self.event('PostToolUse', tool_response={'content': [{'type':'text','text':output}]}))
        self.assertEqual('post', self.ledger[-1]['ev'])

    def test_read_only_command_help_needs_no_run(self):
        self.assertIsNone(a.hook(self.event(args=['resume', 'record', '--help'])))
        with patch.object(a.subprocess, 'call', return_value=0) as run:
            self.assertEqual(0, a.main(['resume', 'record', '--help']))
        self.assertEqual(['record', '--help'], run.call_args.args[0][-2:])

    def test_hook_bypass_not_supported(self):
        with self.assertRaisesRegex(ValueError, 'bypass'):
            a.main(['resume', 'start', '/synthetic', '--no-hook-check'])


if __name__ == '__main__':
    unittest.main()
