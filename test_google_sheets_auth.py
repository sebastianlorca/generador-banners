import unittest
from unittest.mock import MagicMock, Mock, patch
import google_sheets_auth as auth
from planilla_banners import parse_week_rows


class GoogleRowsTests(unittest.TestCase):
    def response(self, status=200):
        response = Mock(status_code=status, ok=status == 200)
        values = []
        for row in auth.ROWS:
            cells = {'2': ['Ingresado'], '3': ['Destacado'], '9': ['57024-49917'],
                     '17': ['1.000 / 2.000'], '18': ['900 / 1.800'],
                     '29': ['Productos de prueba'], '36': ['', 'Cambio en Morado'],
                     '43': ['', '12345']}.get(row, [])
            values.append({'values': [['', '', '', ''] + cells] if cells else []})
        response.json.return_value = {'valueRanges': values}
        return response

    def read(self, response):
        session = Mock()
        session.get.return_value = response
        factory = Mock()
        factory.return_value.__enter__ = Mock(return_value=session)
        factory.return_value.__exit__ = Mock(return_value=False)
        with patch.object(auth, 'libraries', return_value=(None, None, factory, None)):
            result = auth.read_rows('example', 'W45', Mock())
        return result, session

    def test_authenticated_rows_keep_columns_prices_and_campaign(self):
        values, session = self.read(self.response())
        cycles = parse_week_rows('W45', values)['cycles']
        group = cycles['9'][0]
        self.assertEqual(group['cell'], 'E9')
        self.assertEqual(group['ids'], ['57024', '49917'])
        self.assertEqual(group['campaignConcept'], 'Destacado')
        self.assertEqual((group['statusCell'], group['sheetStatus']), ('E2', 'Ingresado'))
        weekend = cycles['43'][0]
        self.assertEqual((weekend['statusCell'], weekend['sheetStatus']), ('F36', 'Cambio en Morado'))
        self.assertEqual(group['name'], 'Productos de prueba')
        self.assertEqual(group['sheetPrices'][1], {'efectivo': 1800, 'referencia': 2000})
        params = session.get.call_args.kwargs['params']
        self.assertEqual(len([p for p in params if p[0] == 'ranges']), 12)

    def test_access_denied(self):
        with self.assertRaisesRegex(ValueError, 'denegó'):
            self.read(self.response(403))

    def test_missing_ranges(self):
        response = self.response()
        response.json.return_value = {'valueRanges': []}
        with self.assertRaisesRegex(ValueError, 'todas las filas'):
            self.read(response)


class GoogleDriveTests(unittest.TestCase):
    def test_exact_png_in_master_is_downloaded(self):
        session = MagicMock()
        listing = session.get.return_value.__enter__.return_value
        listing.json.side_effect = [
            {'files': [], 'nextPageToken': 'next'},
            {'files': [{'id': 'png-file', 'name': '54314.png'}]},
        ]
        png = b'\x89PNG\r\n\x1a\n'
        listing.iter_content.return_value = [png[:4], png[4:]]
        factory = MagicMock()
        factory.return_value.__enter__.return_value = session
        with patch.object(auth, 'libraries', return_value=(None, None, factory, None)):
            self.assertEqual(auth.read_product_png('54314', Mock()), png)
        first, second, download = session.get.call_args_list
        self.assertIn(f"'{auth.DRIVE_FOLDER}' in parents", first.kwargs['params']['q'])
        self.assertIn("name = '54314.png' and mimeType = 'image/png'", first.kwargs['params']['q'])
        self.assertEqual(second.kwargs['params']['pageToken'], 'next')
        self.assertTrue(download.args[0].endswith('/png-file'))
        self.assertEqual(download.kwargs['params']['alt'], 'media')


if __name__ == '__main__':
    unittest.main()
