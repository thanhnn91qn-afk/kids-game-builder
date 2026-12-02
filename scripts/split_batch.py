"""Cắt một file giọng đọc dài (nhiều câu, ngăn bằng khoảng lặng) thành từng câu www/voice/<khoá>.mp3.
Dùng: python <skill>/scripts/split_batch.py <file.wav> khoá1 khoá2 ...
Chọn N-1 khoảng lặng dài nhất làm chỗ cắt. File gốc chép vào art/voice_batch/, mp3 cũ chép vào art/voice_old/.
In độ dài từng đoạn và cảnh báo khi khoảng lặng quá ngắn (có thể cắt sai), khi đó không ghi file nào."""
import os, shutil, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from import_tts_named import FILTER, ROOT, texts

SR = 24000
HOP = 0.01  # giây mỗi khung


def silences(x, thr_db=-42, min_len=0.25):
    """Trả về [(đầu, cuối)] các đoạn lặng (giây), bỏ đoạn lặng ở đầu và cuối file."""
    n = int(SR * HOP)
    fr = x[:len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9) - 20 * np.log10(np.abs(x).max() + 1e-9)
    quiet = db < thr_db
    # tiếng thở / tiếng lách cách rất ngắn giữa khoảng nghỉ: coi như vẫn lặng
    k = 0
    while k < len(quiet):
        if not quiet[k]:
            e = k
            while e < len(quiet) and not quiet[e]: e += 1
            if k > 0 and e < len(quiet) and (e - k) * HOP <= 0.12: quiet[k:e] = True
            k = e
        else: k += 1
    out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if i > 0 and j < len(quiet) and (j - i) * HOP >= min_len: out.append((i * HOP, j * HOP))
            i = j
        else: i += 1
    return out


def main():
    src, keys = sys.argv[1], sys.argv[2:]
    T = texts()
    for k in keys: assert k in T, 'không có khoá ' + k
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'])
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    gaps = silences(x)
    need = len(keys) - 1
    if len(gaps) < need:
        print(f'LỖI: chỉ thấy {len(gaps)} khoảng lặng, cần {need}. Không ghi file.'); sys.exit(1)
    chosen = sorted(sorted(gaps, key=lambda g: g[1] - g[0], reverse=True)[:need])
    shortest = min((b - a for a, b in chosen), default=1)
    extra = sorted((b - a for a, b in gaps), reverse=True)[need] if len(gaps) > need else 0
    cuts = [0] + [(a + b) / 2 for a, b in chosen] + [len(x) / SR]
    print(f'{len(gaps)} khoảng lặng; lặng ngắn nhất được chọn {shortest:.2f}s; lặng dài nhất bị bỏ {extra:.2f}s')
    if extra and shortest - extra < 0.15:
        print('CẢNH BÁO: khoảng lặng chọn và bỏ gần bằng nhau, có thể cắt sai chỗ. Không ghi file.'); sys.exit(1)
    os.makedirs(os.path.join(ROOT, 'art', 'voice_batch'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'art', 'voice_old'), exist_ok=True)
    shutil.copy(src, os.path.join(ROOT, 'art', 'voice_batch', os.path.basename(src)))
    # cắt sát phần có tiếng nói (bỏ tiếng thở nhỏ đầu/cuối), chừa 60 ms
    n = int(SR * HOP)
    fr = x[:len(x) // n * n].reshape(-1, n)
    loud = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9) - 20 * np.log10(np.abs(x).max() + 1e-9) > -32
    def tight(a, b):
        idx = np.where(loud[int(a / HOP):int(b / HOP)])[0]
        if not len(idx): return a, b
        return max(a, a + idx[0] * HOP - 0.06), min(b, a + (idx[-1] + 1) * HOP + 0.12)
    for k, a, b in zip(keys, cuts, cuts[1:]):
        a, b = tight(a, b)
        dst = os.path.join(ROOT, 'www', 'voice', k + '.mp3')
        old = os.path.join(ROOT, 'art', 'voice_old', k + '.mp3')
        if os.path.exists(dst) and not os.path.exists(old): shutil.copy(dst, old)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', src,
                        '-af', FILTER, '-ac', '1', '-ar', '24000', '-b:a', '56k', dst], check=True)
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst]).decode())
        flag = '' if 0.25 <= d <= 1.6 + 0.16 * len(T[k]) else '  <-- LẠ'
        print(f'{k:24s} {d:5.2f}s | {T[k]}{flag}')


if __name__ == '__main__':
    main()
