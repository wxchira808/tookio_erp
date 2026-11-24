"""Offline tests for demo-only authorization and bounded file reads."""
import ast
import base64
import io
from pathlib import Path
import re
import types
import unittest
from unittest.mock import Mock

SOURCE = Path(__file__).resolve().parents[1] / 'tookio_erp/epra_stamper/api.py'


class Denied(Exception):
    pass


class StamperSecurityTests(unittest.TestCase):
    def setUp(self):
        self.frappe = types.SimpleNamespace(
            local=types.SimpleNamespace(site='demo.tookio.co.ke'),
            request=types.SimpleNamespace(files={}), form_dict={}, only_for=Mock())
        self.stamp = Mock(return_value=(b'%PDF-stamped', {}))
        self.ns = dict(frappe=self.frappe, base64=base64, re=re,
            MAX_SINGLE_PDF_BYTES=64, DATE_FORMAT='%d/%m/%Y',
            stamp_pdf_bytes=self.stamp, now_datetime=Mock())
        tree = ast.parse(SOURCE.read_text())
        functions = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
        for n in functions:
            n.decorator_list = []
        exec(compile(ast.Module(body=functions, type_ignores=[]), str(SOURCE), 'exec'), self.ns)

    def upload(self, content):
        file = types.SimpleNamespace(filename='document.pdf', read=Mock(wraps=io.BytesIO(content).read))
        self.frappe.request.files['file'] = file
        return file

    def test_demo_guest_is_blocked_before_file_processing(self):
        file = self.upload(b'%PDF-contents')
        self.frappe.only_for.side_effect = Denied
        with self.assertRaises(Denied):
            self.ns['stamp_pdf']()
        self.frappe.only_for.assert_called_once_with('System Manager')
        file.read.assert_not_called()
        self.stamp.assert_not_called()

    def test_demo_manager_can_process_valid_pdf(self):
        self.upload(b'%PDF-contents')
        self.frappe.form_dict['date_str'] = '24/11/2026'
        result = self.ns['stamp_pdf']()
        self.assertEqual(result['status'], 'ok')
        self.frappe.only_for.assert_called_once_with('System Manager')
        self.stamp.assert_called_once()

    def test_other_site_authorization_is_unchanged(self):
        self.frappe.local.site = 'erp.tookio.co.ke'
        self.assertEqual(self.ns['stamp_pdf']()['status'], 'error')
        self.frappe.only_for.assert_not_called()

    def test_oversized_file_is_read_with_a_bound_and_rejected(self):
        file = self.upload(b'%PDF-' + b'x' * 100)
        result = self.ns['stamp_pdf']()
        self.assertEqual(result['status'], 'error')
        file.read.assert_called_once_with(65)
        self.stamp.assert_not_called()


if __name__ == '__main__':
    unittest.main()
