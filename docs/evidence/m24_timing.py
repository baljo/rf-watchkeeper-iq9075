"""Replay December 2026 M2-4 pass times from private EVK capture history."""
from datetime import timedelta
import meteor_pipeline as m
import satellite_planner as s


def main():
    ts = s.load.timescale(builtin=True)
    c = m.config(m.ROOT / 'meteor-config.json')
    observer = s.wgs84.latlon(c['latitude'], c['longitude'], elevation_m=c['observer_elevation_m'])
    sets = {}
    for path in m.STATE.glob('passes/m24-20261*/pass.json'):
        try:
            t = m.read(path)['capture']['pass_conditions']['tle']
            epoch = s.validated_epoch(t, 59051, ts)
            sets[epoch] = s.EarthSatellite(t['line1'], t['line2'], t['name'], ts)
        except (KeyError, TypeError, ValueError, OSError, AttributeError):
            continue
    print('sets', len(sets))
    for days in (7, 8, 9, 10):
        errors = []
        mismatches = 0
        for n in range(1, 24):
            start = m.dt(f'2026-12-{n:02}T00:00:00+00:00')
            target = start - timedelta(days=days-.5)
            fresh = min(sets, key=lambda e: abs(e-start))
            old = min(sets, key=lambda e: abs(e-target))
            if abs(start-fresh) > timedelta(hours=24) or abs(target-old) > timedelta(hours=12):
                continue
            a, b = [s.predict_passes(sets[e], observer, ts, start, 24, 10, 25) for e in (old, fresh)]
            if len(a) != len(b):
                mismatches += 1
                continue
            for x, y in zip(a, b):
                errors.append(max(abs((x[k]-y[k]).total_seconds()) for k in ('aos','tca','los')))
        print(days, len(errors), mismatches, max(errors, default=None))


if __name__ == '__main__':
    main()
