"""Bound degraded M2-4 scheduling by recent RF evidence and per-pass consistency."""
from datetime import datetime, timedelta, timezone
import hashlib
import json

MAX_AGE = timedelta(days=10)
RECENCY = timedelta(hours=12)
FORECAST = timedelta(hours=36)
MAX_DRIFT = 15


def utc(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('missing time zone')
    return stamp.astimezone(timezone.utc)


def enabled(c):
    return (c.get('m24_evidence_enabled') is True and c['max_tle_age_days'] == 3
            and min(c['pre_margin'], c['post_margin']) >= 90)


def fingerprint(tle):
    return hashlib.sha256((tle['line1'] + '\n' + tle['line2']).encode('ascii')).hexdigest()


def observations(planner, tle, ts, now, frequency):
    response = planner.requests.get('https://network.satnogs.org/api/observations/',
                                    params={'norad_cat_id': 59051, 'status': 'good'},
                                    headers={'User-Agent': 'RF-Watchkeeper/1.0'}, timeout=(3, 6))
    response.raise_for_status()
    stations = {}
    seen = set()
    for item in response.json():
        try:
            station, oid = item['ground_station'], item['id']
            start, end = utc(item['start']), utc(item['end'])
            if (type(station) is not int or station <= 0 or type(oid) is not int or oid <= 0
                    or oid in seen or item['norad_cat_id'] != 59051 or item['status'] != 'good'
                    or item['observation_frequency'] != frequency
                    or not now-RECENCY <= start < end <= now):
                continue
            other = dict(name='M2-4', line1=item['tle1'], line2=item['tle2'])
            planner.validated_epoch(other, 59051, ts)
            # Space-Track and CelesTrak encode the zero second derivative with opposite signs.
            def canonical(line):
                return line[:68].replace(' 00000-0 ', ' 00000+0 ')
            if other['line2'] != tle['line2'] or canonical(other['line1']) != canonical(tle['line1']):
                continue
            seen.add(oid)
            stations[station] = max((end, oid), stations.get(station, (end, oid)))
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
            continue
    if len(stations) < 2:
        raise ValueError('need two recent SatNOGS stations on the same orbit and frequency')
    return sorted(stations.values(), reverse=True)[:2]


def earlier_orbit(planner, paths, ts, epoch):
    candidates = {}
    for path in sorted(paths, reverse=True)[:60]:
        try:
            tle = json.loads(path.read_text())['capture']['pass_conditions']['tle']
            when = planner.validated_epoch(tle, 59051, ts)
            if timedelta(days=1) <= epoch-when <= timedelta(days=4):
                candidates[when] = tle
        except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError):
            continue
    if not candidates:
        raise ValueError('no verified 1–4 day earlier orbit')
    previous = max(candidates)
    t = candidates[previous]
    return previous, planner.EarthSatellite(t['line1'], t['line2'], t['name'], ts)


def evidence(planner, state, c, tle, epoch, ts, observer, now):
    prior, satellite = earlier_orbit(planner, state.glob('passes/m24-*/pass.json'), ts, epoch)
    reports = observations(planner, tle, ts, now, c['frequency'])
    stop = min(epoch + MAX_AGE, reports[-1][0] + FORECAST)
    comparison = planner.predict_passes(satellite, observer, ts, now, c['hours']+1,
                                        c['horizon_deg'], c['min_peak_deg'])
    proof = dict(sha256=fingerprint(tle), prior_epoch=prior.isoformat(),
                 observations=[oid for _, oid in reports], checked_at=now.isoformat(),
                 oldest_report=reports[-1][0].isoformat(), expires=stop.isoformat())
    return stop, comparison, proof


def agreement(row, comparison):
    if not comparison:
        return None
    match = min(comparison, key=lambda x: abs(x['tca']-row['tca']))
    drift = max(abs((match[k]-row[k]).total_seconds()) for k in ('aos','tca','los'))
    angle = abs(float(match['max_elevation']-row['max_elevation']))
    if drift <= MAX_DRIFT and angle <= 1:
        return dict(seconds=drift, degrees=angle)
    return None


def supported(row, tle, c, epoch):
    """Check persisted evidence without network access from the dashboard or dispatcher."""
    try:
        p = row['tle_evidence']
        checked, report, stop = (utc(p[k]) for k in ('checked_at','oldest_report','expires'))
        return (enabled(c) and row['satellite'] == 'M2-4' and row['tle_degraded'] is True
                and p['sha256'] == fingerprint(tle) and epoch == utc(row['tle_epoch'])
                and timedelta(days=1) <= epoch-utc(p['prior_epoch']) <= timedelta(days=4)
                and len(set(p['observations'])) == 2 and checked-RECENCY <= report <= checked
                and 0 <= p['seconds'] <= MAX_DRIFT and 0 <= p['degrees'] <= 1
                and checked <= utc(row['start']) <= utc(row['stop']) <= utc(row['record_stop'])
                <= stop <= min(epoch+MAX_AGE, report+FORECAST))
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
        return False
