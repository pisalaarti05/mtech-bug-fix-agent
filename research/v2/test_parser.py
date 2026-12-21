"""Prospective pilot parser tests. Original checkpoint scoring stays pinned."""
import unittest
from pilot_cpu import corrected


class ParserTests(unittest.TestCase):
    def test_docstring(self):
        body = 'class Sample:\n    """Example\n    ```python\n    x = 1\n    ```\n    """'
        for text in [body, '```python\n'+body+'\n```']:
            self.assertEqual(corrected(text,body)[::2], (body,'structure_only'))

    def test_reject(self):
        code = 'def f(): return 1'
        block = '```python\n'+code+'\n```'
        for text in ['', block+'\n'+block, 'Explanation\n'+block, block+'\nText', '```python\n'+code]:
            self.assertEqual(corrected(text, code)[1], 'extraction')

    def test_partial(self):
        code = 'def f(): return 1'
        self.assertEqual(corrected(code,code+'\ndef g(): pass')[2],'missing_definition')
        self.assertEqual(corrected('def f(',code)[2],'needs_module')


if __name__=='__main__':
    unittest.main()
