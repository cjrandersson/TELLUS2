import pathlib
import sys
import unittest
from unittest.mock import Mock
from urllib.error import URLError
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'poc'))
from inference import FIXTURES, HOSTED_MODEL, MistralBackend, OllamaBackend, messages_for, run_preview


class Backends(unittest.TestCase):
    def setUp(self):
        self.post = Mock(return_value={'choices': [{'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': 'Summary'}}], 'usage': {'prompt_tokens': 44, 'completion_tokens': 2}})
        self.backend = MistralBackend(HOSTED_MODEL, 'test-key', self.post)

    def test_same_fixture_contract_and_hosted_limits(self):
        text = FIXTURES['summary-001']
        result = run_preview(self.backend, text)
        body, key = self.post.call_args.args
        self.assertEqual(key, 'test-key')
        self.assertEqual(body['messages'], messages_for(text))
        self.assertEqual(body['temperature'], 0)
        self.assertEqual(body['max_tokens'], 256)
        self.assertNotIn('tools', body)
        self.assertEqual(result['runtime_profile'], 'HOSTED_TRANSITIONAL')
        self.assertTrue(result['provider_sent'])
        self.assertFalse(result['world_exported'])
        self.assertEqual(result['metrics']['prompt_tokens'], 44)
        local = Mock(return_value={'done': True, 'message': {'role': 'assistant', 'content': 'Summary'}, 'prompt_eval_count': 44})
        result = run_preview(OllamaBackend('local', 11434, local), text)
        self.assertEqual(local.call_args.args[2]['messages'], body['messages'])
        self.assertEqual(result['metrics']['prompt_tokens'], 44)
        self.assertFalse(result['provider_sent'])

    def test_hosted_rejects_nonfixture_before_network(self):
        with self.assertRaises(ValueError):
            run_preview(self.backend, 'Private world event')
        self.post.assert_not_called()

    def test_hosted_ambiguous_failure_not_retried(self):
        self.post.side_effect = URLError('test timeout')
        with self.assertRaises(URLError):
            run_preview(self.backend, FIXTURES['summary-001'])
        with self.assertRaises(ValueError):
            run_preview(self.backend, FIXTURES['summary-001'])
        self.post.assert_called_once()

    def test_hosted_model_and_key_required(self):
        for model, key in [('ministral-8b-latest', 'test-key'), (HOSTED_MODEL, '')]:
            with self.assertRaises(ValueError):
                MistralBackend(model, key, self.post)
        self.post.assert_not_called()

    def test_hosted_tool_calls_rejected(self):
        self.post.return_value['choices'][0]['message']['tool_calls'] = [{'function': {}}]
        with self.assertRaises(ValueError):
            run_preview(self.backend, FIXTURES['summary-001'])


if __name__ == '__main__':
    unittest.main()
