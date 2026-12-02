"""Giữ N đoạn nói đầu tiên của file giọng (cắt ở khoảng lặng), bỏ phần đọc lặp phía sau.
Dùng: python <skill>/scripts/keep_segments.py <N> khoá1 khoá2 ...   (file www/voice/<khoá>.mp3, ghi đè)"""
import os, subprocess, sys
import numpy as np

ROOT = os.getcwd()  # chạy từ thư mục gốc dự án game
SR = 24000


def load(path):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'])
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)


def gaps(x, thr_db=-40, step=0.01, min_gap=0.07):
    fr = int(SR * step); n = len(x) // fr
    db = 20 * np.log10(np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(1)) / 32768 + 1e-9)
    sil = db < thr_db
    out, i = [], 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            if i > 0 and j < n and (j - i) * step >= min_gap: out.append((i * step, j * step))
            i = j
        else: i += 1
    return out


def main():
    keep, keys = int(sys.argv[1]), sys.argv[2:]
    for k in keys:
        p = os.path.join(ROOT, 'www', 'voice', k + '.mp3')
        x = load(p); g = gaps(x)
        if len(g) < keep:
            print(f'giữ nguyên {k}: chỉ có {len(g) + 1} đoạn', [f'{a:.2f}-{b:.2f}' for a, b in g]); continue
        end = g[keep - 1][0] + 0.06
        tmp = p + '.tmp.mp3'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-t', f'{end:.3f}', '-af', 'afade=t=out:st=%.3f:d=0.05' % max(0, end - 0.05),
                        '-ac', '1', '-ar', '24000', '-b:a', '56k', tmp], check=True)
        os.replace(tmp, p)
        print(f'cắt {k}: {len(x)/SR:.2f}s -> {end:.2f}s', [f'{a:.2f}-{b:.2f}' for a, b in g])


if __name__ == '__main__':
    main()
