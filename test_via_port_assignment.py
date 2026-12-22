"""Via-port weather points for timetable sailings (via_oshidomari / via_kafuka).

Runs against both collectors, which share the same timetable helpers.
Uses the committed heartland_{year}_timetable.json files; no DB or network.
"""
import sys
import unittest

# Both collectors replace sys.stdout with a new TextIOWrapper on import. A
# replaced wrapper closes the shared buffer when garbage-collected, which breaks
# later output when several such modules load in one test run. Keep them alive.
_KEEP_STDOUT = [sys.stdout]
from actual_weather_collector import ActualWeatherCollector  # noqa: E402
_KEEP_STDOUT.append(sys.stdout)
from weather_forecast_collector import WeatherForecastCollector  # noqa: E402
_KEEP_STDOUT.append(sys.stdout)

COLLECTORS = (WeatherForecastCollector, ActualWeatherCollector)


def _ports_for(collector, date_str):
    """{(route, departure_time): [(role, port_key, window_start, window_end), ...]}"""
    out = {}
    for s in collector._scheduled_sailings_for_date(date_str):
        rows = []
        for role, port in collector._route_ports(s['route'], s['via_oshidomari'], s.get('via_port')):
            start, end = collector._role_window(
                date_str, s['route'], s['departure_time'], s['arrival_time'], role)
            rows.append((role, port, start.strftime('%H:%M'), end.strftime('%H:%M')))
        out[(s['route'], s['departure_time'])] = rows
    return out


class ViaPortAssignmentTest(unittest.TestCase):
    def setUp(self):
        # skip __init__ (it opens the production DB path)
        self.collectors = [cls.__new__(cls) for cls in COLLECTORS]

    def test_new_year_via_kafuka_gets_kafuka_stop(self):
        for c in self.collectors:
            with self.subTest(collector=type(c).__name__):
                p = _ports_for(c, '2027-01-01')
                self.assertEqual(p[('wakkanai_oshidomari', '14:10')], [
                    ('departure', 'wakkanai', '14:10', '14:10'),
                    ('via', 'kafuka', '16:05', '16:25'),
                    ('arrival', 'oshidomari', '17:05', '17:05'),
                ])
                self.assertEqual(p[('oshidomari_wakkanai', '09:10')], [
                    ('departure', 'oshidomari', '09:10', '09:10'),
                    ('via', 'kafuka', '09:50', '10:20'),
                    ('arrival', 'wakkanai', '12:15', '12:15'),
                ])

    def test_new_year_via_oshidomari_unchanged(self):
        for c in self.collectors:
            with self.subTest(collector=type(c).__name__):
                p = _ports_for(c, '2027-12-31')
                self.assertEqual([r[:2] for r in p[('wakkanai_kafuka', '06:55')]],
                                 [('departure', 'wakkanai'), ('via', 'oshidomari'), ('arrival', 'kafuka')])
                self.assertEqual([r[:2] for r in p[('kafuka_wakkanai', '16:25')]],
                                 [('departure', 'kafuka'), ('via', 'oshidomari'), ('arrival', 'wakkanai')])

    def test_direct_sailings_have_no_via(self):
        for c in self.collectors:
            with self.subTest(collector=type(c).__name__):
                for date_str in ('2026-12-21', '2027-01-03', '2027-06-15'):
                    for key, rows in _ports_for(c, date_str).items():
                        self.assertNotIn('via', [r[0] for r in rows], (date_str, key))

    def test_2026_via_oshidomari_window_unchanged(self):
        for c in self.collectors:
            with self.subTest(collector=type(c).__name__):
                p = _ports_for(c, '2026-10-15')
                self.assertEqual(p[('wakkanai_kafuka', '10:10')][1], ('via', 'oshidomari', '11:50', '12:15'))
                self.assertEqual(p[('kafuka_wakkanai', '13:25')][1], ('via', 'oshidomari', '14:10', '14:35'))

    def test_legacy_positional_call_still_works(self):
        for c in self.collectors:
            with self.subTest(collector=type(c).__name__):
                self.assertEqual(c._route_ports('wakkanai_kafuka', True),
                                 [('departure', 'wakkanai'), ('via', 'oshidomari'), ('arrival', 'kafuka')])
                self.assertEqual(c._route_ports('oshidomari_kafuka'),
                                 [('departure', 'oshidomari'), ('arrival', 'kafuka')])


if __name__ == '__main__':
    unittest.main()
