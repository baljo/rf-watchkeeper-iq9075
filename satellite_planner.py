# Predict and filter METEOR-M N2-3/N2-4 passes using separate recording-horizon and peak-elevation thresholds; 2026-09-28 20:25 EEST, Thomas Vikström.
import argparse
import sys
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import requests
from skyfield.api import EarthSatellite, load, wgs84


SATELLITES = {
    "M2-3": {
        "name": "METEOR-M N2-3",
        "norad": 57166,
    },
    "M2-4": {
        "name": "METEOR-M N2-4",
        "norad": 59051,
    },
}

TLE_URL = "https://celestrak.org/NORAD/elements/gp.php?CATNR={norad}&FORMAT=TLE"
CACHE_FILE = Path(__file__).resolve().parent / "data" / "meteor_tles.json"
LOCAL_TZ = ZoneInfo("Europe/Helsinki")


def fetch_tle(name, norad):
    response = requests.get(
        TLE_URL.format(norad=norad),
        timeout=(4, 8),
        headers={"User-Agent": "RF-Watchkeeper/1.0"},
    )
    response.raise_for_status()

    lines = [line.strip() for line in response.text.splitlines() if line.strip()]

    if len(lines) < 3:
        raise RuntimeError(f"Unexpected TLE response for {name}")

    if not lines[1].startswith("1 ") or not lines[2].startswith("2 "):
        raise RuntimeError(f"Invalid TLE received for {name}")

    return {
        "name": lines[0],
        "provider": "CelesTrak",
        "norad": norad,
        "line1": lines[1],
        "line2": lines[2],
        "fetched_utc": datetime.now(timezone.utc).isoformat(),
    }


def fetch_satnogs(name, norad):
    response = requests.get("https://db.satnogs.org/api/tle/",
                            params={"norad_cat_id": norad}, timeout=(4, 8),
                            headers={"User-Agent": "RF-Watchkeeper/1.0"})
    response.raise_for_status()
    row, = response.json()
    if row["norad_cat_id"] != norad:
        raise ValueError("SatNOGS catalog mismatch")
    return dict(name=name, norad=norad, line1=row["tle1"], line2=row["tle2"],
                provider="SatNOGS", upstream=row.get("tle_source"),
                fetched_utc=datetime.now(timezone.utc).isoformat())


def validated_epoch(tle, norad, ts):
    if tle.get('norad', norad) != norad:
        raise ValueError('catalog mismatch')
    for number, line in enumerate((tle['line1'], tle['line2']), 1):
        if len(line) != 69 or not line.startswith(f'{number} {norad}'):
            raise ValueError('wrong NORAD ID or TLE length')
        checksum = sum(int(ch) if ch.isdigit() else int(ch == '-') for ch in line[:68])
        if checksum % 10 != int(line[68]):
            raise ValueError('invalid TLE checksum')
    sat = EarthSatellite(tle['line1'], tle['line2'], tle['name'], ts)
    epoch = sat.epoch.utc_datetime()
    if sat.model.satnum != norad or sat.at(ts.from_datetime(epoch)).message:
        raise ValueError('invalid orbit')
    return epoch


def load_satellites(warnings=None, *, coverage_end=None, max_age=timedelta(days=3)):
    """Keep the newest verified elements per object, even on HTTP success."""
    import tempfile
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        cache = json.loads(CACHE_FILE.read_text())
        if not isinstance(cache, dict):
            cache = {}
    except (OSError, ValueError):
        cache = {}
    updated = dict(cache)
    results = []
    ts = load.timescale(builtin=True)
    for short, info in SATELLITES.items():
        candidates = []
        for source, fetch in (('CelesTrak', fetch_tle), ('CACHE', None), ('SatNOGS', fetch_satnogs)):
            if source == 'SatNOGS' and any(
                origin == 'CelesTrak' and epoch + max_age >= (coverage_end or datetime.now(timezone.utc))
                for epoch, _, origin in candidates
            ):
                break
            try:
                tle = fetch(info['name'], info['norad']) if fetch else cache[short]
                epoch = validated_epoch(tle, info['norad'], ts)
                if epoch > datetime.now(timezone.utc) + timedelta(days=1):
                    raise ValueError('implausible TLE epoch')
                candidates.append((epoch, tle, source))
                if fetch:
                    print(f"{short}: {source} epoch {epoch.isoformat()}", file=sys.stderr)
            except Exception as exc:
                if fetch:
                    print(f"{short}: {source} retrieval/validation failed ({type(exc).__name__})", file=sys.stderr)
        if not candidates:
            if warnings is None:
                raise RuntimeError(short + ': no verified orbital elements')
            warnings.append(short + ': no verified orbital elements')
            continue
        _, tle, source = max(candidates, key=lambda x: x[0])
        if source == 'CACHE' and warnings is not None:
            warnings.append(short + ': using verified cached elements')
        updated[short] = tle
        results.append((short, tle, source))
    if results and updated != cache:
        with tempfile.NamedTemporaryFile(mode='w', dir=CACHE_FILE.parent, delete=False) as tmp:
            json.dump(updated, tmp, indent=2)
        Path(tmp.name).replace(CACHE_FILE)
    return results


def direction(azimuth):
    directions = [
        "N", "NNE", "NE", "ENE",
        "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW",
        "W", "WNW", "NW", "NNW",
    ]
    return directions[int((azimuth + 11.25) // 22.5) % 16]


def local_string(dt):
    return dt.astimezone(LOCAL_TZ).strftime("%Y-%m-%d %H:%M:%S %Z")


def angle_at(satellite, observer, t):
    topocentric = (satellite - observer).at(t)
    altitude, azimuth, _ = topocentric.altaz()
    return altitude.degrees, azimuth.degrees


def predict_passes(
    satellite,
    observer,
    ts,
    start_dt,
    hours,
    horizon_elevation,
    min_peak_elevation,
):
    end_dt = start_dt + timedelta(hours=hours)

    times, events = satellite.find_events(
        observer,
        ts.from_datetime(start_dt),
        ts.from_datetime(end_dt),
        altitude_degrees=horizon_elevation,
    )

    passes = []
    current = None

    for t, event in zip(times, events):
        dt = t.utc_datetime().replace(tzinfo=timezone.utc)
        altitude, azimuth = angle_at(satellite, observer, t)

        if event == 0:
            current = {
                "aos": dt,
                "aos_az": azimuth,
            }

        elif event == 1 and current is not None:
            current["tca"] = dt
            current["max_elevation"] = altitude
            current["tca_az"] = azimuth

        elif event == 2 and current is not None:
            current["los"] = dt
            current["los_az"] = azimuth

            if (
                "tca" in current
                and current["max_elevation"] >= min_peak_elevation
            ):
                passes.append(current)

            current = None

    return passes


def main():
    parser = argparse.ArgumentParser(
        description="Predict upcoming RF Watchkeeper METEOR satellite passes."
    )

    parser.add_argument("--latitude", type=float, required=True)
    parser.add_argument("--longitude", type=float, required=True)

    parser.add_argument(
        "--elevation",
        type=float,
        default=10.0,
        help="Observer elevation above sea level in metres",
    )

    parser.add_argument("--hours", type=float, default=24.0)

    parser.add_argument(
        "--horizon-elevation",
        type=float,
        default=10.0,
        help="Elevation where recording would start/stop",
    )

    parser.add_argument(
        "--min-peak-elevation",
        type=float,
        default=20.0,
        help="Minimum maximum elevation required to keep a pass",
    )

    args = parser.parse_args()

    ts = load.timescale()

    observer = wgs84.latlon(
        latitude_degrees=args.latitude,
        longitude_degrees=args.longitude,
        elevation_m=args.elevation,
    )

    start_dt = datetime.now(timezone.utc)

    print()
    print("RF Watchkeeper - METEOR pass planner")
    print("=" * 72)
    print(
        f"Observer: {args.latitude:.6f}, {args.longitude:.6f}  "
        f"elevation {args.elevation:.0f} m"
    )
    print(
        f"Window:   {local_string(start_dt)} -> "
        f"{local_string(start_dt + timedelta(hours=args.hours))}"
    )
    print(f"Recording horizon:    {args.horizon_elevation:.1f} deg")
    print(f"Minimum peak elevation: {args.min_peak_elevation:.1f} deg")
    print()

    all_passes = []

    for short_name, tle, source in load_satellites():
        satellite = EarthSatellite(
            tle["line1"],
            tle["line2"],
            tle["name"],
            ts,
        )

        passes = predict_passes(
            satellite=satellite,
            observer=observer,
            ts=ts,
            start_dt=start_dt,
            hours=args.hours,
            horizon_elevation=args.horizon_elevation,
            min_peak_elevation=args.min_peak_elevation,
        )

        print(
            f"{short_name}: {tle['name']} "
            f"(NORAD {tle['norad']}, TLE source: {source})"
        )

        if not passes:
            print("  No qualifying passes.")
            print()
            continue

        for p in passes:
            duration = (p["los"] - p["aos"]).total_seconds() / 60.0

            print(
                f"  START {local_string(p['aos'])}   "
                f"{p['aos_az']:6.1f} deg {direction(p['aos_az'])}"
            )
            print(
                f"  PEAK  {local_string(p['tca'])}   "
                f"{p['max_elevation']:5.1f} deg elevation   "
                f"{p['tca_az']:6.1f} deg {direction(p['tca_az'])}"
            )
            print(
                f"  STOP  {local_string(p['los'])}   "
                f"{p['los_az']:6.1f} deg {direction(p['los_az'])}"
            )
            print(f"  Recording window: {duration:.1f} min")
            print()

            all_passes.append(
                (
                    p["aos"],
                    short_name,
                    p["max_elevation"],
                    p["los"],
                )
            )

    if all_passes:
        print("Chronological recording schedule")
        print("-" * 72)

        for aos, short_name, max_elevation, los in sorted(all_passes):
            duration = (los - aos).total_seconds() / 60.0

            print(
                f"{local_string(aos)}  "
                f"{short_name:4s}  "
                f"max {max_elevation:5.1f} deg  "
                f"{duration:4.1f} min"
            )

    print()


if __name__ == "__main__":
    main()
