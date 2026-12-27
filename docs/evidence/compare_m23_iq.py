"""Compare retained M2-3 IQ using the corresponding archived orbital elements.

Run from the EVK project with the satellite venv and pass IDs as arguments.
No network, SDR access, database writes or recording changes.
"""
from datetime import datetime
import json
from pathlib import Path
import sys
import zlib

import numpy as np
from skyfield.api import EarthSatellite, load, wgs84

RATE = 256000
RF = 137900000
# Empirical offset from the image-producing December passes, not a radio calibration.
OFFSET = -2530


def inspect_blocks(iq):
    checksums = set()
    deviations = []
    rails = 0
    for j in range(0, len(iq), 131072):
        block = iq[j:j + 131072]
        checksums.add(zlib.crc32(block))
        deviations.append(block.astype('f').std())
        rails += int(np.sum((block == 0) | (block == 255)))
    return dict(blocks=len(deviations), distinct_crc=len(checksums), rails=rails,
                sd_range=np.round([min(deviations), max(deviations)], 2).tolist())


def doppler(capture, times, ts):
    pc = capture['pass_conditions']
    tle, obs = pc['tle'], pc['observer']
    sat = EarthSatellite(tle['line1'], tle['line2'], tle['name'], ts)
    station = wgs84.latlon(obs['latitude'], obs['longitude'], obs['observer_elevation_m'])
    start = ts.from_datetime(datetime.fromisoformat(capture['actual_start']))
    # Approximate half-second startup plus midpoint of each 0.5 s sample.
    pos = (sat - station).at(start + (times + 0.75) / 86400)
    speed = np.sum(pos.position.km * pos.velocity.km_per_s, axis=0) / pos.distance().km
    return -speed * RF / 299792.458


def measure(z):
    # Squaring doubles the carrier offset. In a 0.5 s FFT each bin is 2 Hz,
    # so the displacement in bins directly estimates the original offset in Hz.
    power = np.abs(np.fft.fft(z * z)) ** 2
    offsets = np.arange(-12000, 12001)
    lower = power[offsets - 36000]
    upper = power[offsets + 36000]
    lower /= np.median(lower)
    upper /= np.median(upper)
    padded = np.pad(upper, 2)
    nearby = np.maximum.reduce([padded[j:j + len(upper)] for j in range(5)])
    score = np.minimum(lower, nearby)
    k = score.argmax()
    # Independent check for a narrow peak in the original (unsquared) IQ.
    spectrum = np.mean(abs(np.fft.fft(z.reshape(-1, 512), axis=1)) ** 2, axis=0)
    freq = np.fft.fftfreq(512, 1 / RATE)
    mask = (abs(freq) > 1000) & (abs(freq) < 45000)
    peak = freq[mask][spectrum[mask].argmax()]
    contrast = 10 * np.log10(spectrum[mask].max() / np.median(spectrum[mask]))
    return offsets[k], 10 * np.log10(score[k]), peak, contrast


def compare(pass_id, ts):
    record = json.loads((Path('data/meteor-auto/passes') / pass_id / 'pass.json').read_text())
    c = record['capture']
    if (c['frequency_hz'], c['sample_rate_sps'], c['gain_db'], c['device_serial']) != (
            RF, RATE, 49.6, 'V4MAIN01'):
        raise ValueError('Receiver settings differ')
    iq = np.memmap(record['iq'], 'u1', 'r').reshape(-1, 2)
    result = inspect_blocks(iq)
    times = np.arange(5, int(len(iq) / RATE) - 1, 5)
    shifts = doppler(c, times, ts)
    pairs, peaks = [], []
    for t, d in zip(times, shifts):
        b = iq[t * RATE:t * RATE + RATE // 2].astype('f') - 127.5
        z = b[:, 0] + 1j * b[:, 1]
        carrier, score, peak, contrast = measure(z - z.mean())
        if score > 11 and abs(carrier - d - OFFSET) < 20:
            pairs.append((int(t), float(carrier - d), float(score)))
        if contrast > 10:
            peaks.append((int(t), float(peak - d - OFFSET)))
    lines = record['decode_attempts'][0]['metrics']['channel_lines']
    result.update(pass_id=pass_id, windows=len(times), hits=len(pairs),
                  best_db=round(max((p[2] for p in pairs), default=0), 1),
                  residual_hz=round(float(np.median([p[1] for p in pairs])), 1) if pairs else None,
                  hit_seconds=[p[0] for p in pairs], strong_peaks=len(peaks),
                  aligned_peaks=sum(abs(p[1]) <= 500 for p in peaks),
                  longest_channel=max(lines.values()), iq_bytes=iq.nbytes)
    return result


if __name__ == '__main__':
    timescale = load.timescale(builtin=True)
    for name in sys.argv[1:]:
        print(json.dumps(compare(name, timescale)), flush=True)
