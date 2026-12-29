"""Read-only comparison of M2-4 modulation signatures and archived decoder results."""
from statistics import median
from compare_m23_iq import (Path, json, np, sys, load, RATE, inspect_blocks,
                            doppler, measure, datetime)


def analyze(name, ts):
    r = json.loads((Path('data/meteor-auto/passes') / name / 'pass.json').read_text())
    c = r['capture']
    assert (c['frequency_hz'], c['sample_rate_sps'], c['gain_db'], c['device_serial']) == (
        137900000, RATE, 49.6, 'V4MAIN01')
    iq = np.memmap(r['iq'], 'u1', 'r').reshape(-1, 2)
    result = inspect_blocks(iq)
    times = np.arange(5, int(len(iq)/RATE)-1, 5)
    shifts = doppler(c, times, ts)
    pairs = []
    for t, d in zip(times, shifts):
        b = iq[t*RATE:t*RATE+RATE//2].astype('f') - 127.5
        z = b[:, 0] + 1j*b[:, 1]
        carrier, score, _, _ = measure(z-z.mean())
        if score > 11:
            pairs.append((int(t), round(float(carrier-d), 1), round(float(score), 1)))
    wall = (datetime.fromisoformat(c['actual_stop'])-datetime.fromisoformat(c['actual_start'])).total_seconds()
    detected = [x for x in pairs if abs(x[1]+3367) < 25]
    print(name, result, round(wall-len(iq)/RATE, 3), c['rtl_sdr_returncode'], len(times),
          [(a['frequency_shift_hz'], a['returncode'], max(a['metrics']['channel_lines'].values()),
            a['metrics']['peak_snr']) for a in r['decode_attempts']],
          dict(hits=len(detected), residual=median(x[1] for x in detected) if detected else None,
               best=max((x[2] for x in detected), default=None),
               strong=sum(x[2]>20 for x in detected)), flush=True)


if __name__ == '__main__':
    ts = load.timescale(builtin=True)
    for name in sys.argv[1:]:
        analyze(name, ts)
