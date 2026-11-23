import unittest
from unittest.mock import patch
from app import app, check_text

class FakeChecker:
    def spell(self, word):
        return word != 'virhe'
    def suggest(self, word):
        return ['virheet']

class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_check_text(self):
        self.assertEqual(check_text('Tämä virhe.', FakeChecker()), [
            {
                'type': 'spelling',
                'word': 'virhe',
                'start': 5,
                'end': 10,
                'suggestions': ['virheet']
            }
        ])

    def test_invalid_request(self):
        self.assertEqual(self.client.post('/api/check', json={'text': 1}).status_code, 400)

    def test_empty_text(self):
        self.assertEqual(self.client.post('/api/check', json={'text': ''}).json, {'issues': []})

    def test_oversized_text(self):
        self.assertEqual(self.client.post('/api/check', json={'text': 'a' * 20001}).status_code, 400)

    @patch('app.get_voikko')
    def test_api(self, get_voikko):
        checker = get_voikko.return_value
        checker.spell.side_effect = lambda word: word != 'virhe'
        checker.suggest.return_value = ['virheet']
        response = self.client.post('/api/check', json={'text': 'Tämä virhe.'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['issues'][0]['word'], 'virhe')
        checker.terminate.assert_called_once()

if __name__ == '__main__':
    unittest.main()
