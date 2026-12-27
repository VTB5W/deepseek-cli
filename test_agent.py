import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import deepseek as ds


class Agent(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    @patch('builtins.input', return_value='да')
    def test_roundtrip(self, approve):
        path = 'тест папка/hello.txt'
        calls = [
            dict(tool='write', path=path, content='Привет\r\n'),
            dict(tool='edit', path=path, old='Привет', new='Мир'),
            dict(tool='read', path=path),
            dict(tool='list', path='.'),
            dict(tool='shell', command='echo hello'),
        ]
        messages = []
        with patch.object(ds, 'request', side_effect=list(map(json.dumps, calls)) + ['done']):
            ds.turn(self.root, messages, 'fake')
        self.assertEqual(approve.call_count, 5)
        self.assertEqual((self.root / path).read_bytes(), 'Мир\r\n'.encode())
        results = [json.loads(m['content'])['tool_result'] for m in messages[1::2]]
        self.assertEqual(results[2], 'Мир\r\n')
        self.assertIn('тест папка/', results[3])
        self.assertIn('Exit 0\nhello', results[4])

    @patch('builtins.input', return_value='')
    def test_deny(self, approve):
        for call in [dict(tool='write', path='x', content='abc'),
                     dict(tool='shell', command='echo abc > x')]:
            self.assertEqual(ds.execute(self.root, call), 'Отказ пользователя')
        self.assertFalse((self.root / 'x').exists())

    def test_paths(self):
        for name in ['../bad', str(self.root / 'x')]:
            with self.assertRaises(ValueError):
                ds.local_path(self.root, name)
        if ds.os.name != 'nt':
            (self.root / 'link').symlink_to(self.root.parent)
            with self.assertRaises(ValueError):
                ds.local_path(self.root, 'link/x')

    def test_ambiguous(self):
        (self.root / 'x').write_bytes(b'aa')
        with self.assertRaises(ValueError):
            ds.execute(self.root, dict(tool='edit', path='x', old='a', new='b'))


if __name__ == '__main__':
    unittest.main()
