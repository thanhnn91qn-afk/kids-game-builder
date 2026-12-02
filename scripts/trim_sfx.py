"""Cắt tiếng con vật: lấy đoạn to nhất dài tối đa N giây, mờ ra cuối, chuẩn hoá âm lượng.
Dùng: python <skill>/scripts/trim_sfx.py <vào.mp3> <ra.mp3> [giây]"""
import sys, subprocess, numpy as np
src, dst = sys.argv[1], sys.argv[2]
L = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
sr = 24000
raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'])
x = np.frombuffer(raw, np.int16).astype(np.float32)
fr = sr // 50; n = len(x) // fr
e = (x[:n * fr].reshape(n, fr) ** 2).mean(1)
w = int(L * 50)
if n > w:
    cs = np.convolve(e, np.ones(w), 'valid'); s = int(cs.argmax())
    # lùi về đầu tiếng kêu: chỗ năng lượng còn > 2% đỉnh
    thr = e.max() * 0.02
    while s > 0 and e[s - 1] > thr and s > int(cs.argmax()) - 25: s -= 1
else: s = 0
a, d = s / 50, min(L, n / 50 - s / 50)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{a:.2f}', '-t', f'{d:.2f}', '-i', src, '-af',
                f'afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.35):.2f}:d=0.35,loudnorm=I=-14:TP=-1.0',
                '-ac', '1', '-ar', '24000', '-b:a', '64k', dst], check=True)
print(dst, f'{a:.2f}+{d:.2f}s')
