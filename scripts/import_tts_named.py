"""Nhận file "tts__<khoá>.wav" (tải từ trang AI Studio) trong ~/Downloads, chuyển thành www/voice/<khoá>.mp3.
File gốc được chuyển vào art/voice_ui/. Báo file trùng nội dung (lượt tạo lỗi) hoặc độ dài bất thường.
Dùng: python <skill>/scripts/import_tts_named.py"""
import glob, hashlib, json, os, re, shutil, subprocess

ROOT = os.getcwd()  # chạy từ thư mục gốc dự án game
DL = os.path.expanduser('~/Downloads')
RAW = os.path.join(ROOT, 'art', 'voice_ui')
FILTER = ('silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,'
          'acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-1.0,afade=t=in:d=0.01')


def texts():
    js = "const m=require('./' + (process.env.VOICE_LIST_JS || 'www/js/learn_data.js'));process.stdout.write(JSON.stringify(m.learnVoiceList()))"
    return dict(json.loads(subprocess.check_output(['node', '-e', js], cwd=ROOT).decode('utf-8')))


def main():
    os.makedirs(RAW, exist_ok=True)
    for f in glob.glob(os.path.join(DL, 'tts__*.wav')):
        k = re.sub(r' \(\d+\)$', '', os.path.basename(f)[5:-4])
        shutil.move(f, os.path.join(RAW, k + '.wav'))
    T = texts()
    seen, bad = {}, []
    for f in sorted(glob.glob(os.path.join(RAW, '*.wav'))):
        k = os.path.basename(f)[:-4]
        if k not in T: continue
        h = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if h in seen: print('TRÙNG', k, '=', seen[h]); bad.append(k); continue
        seen[h] = k
        dst = os.path.join(ROOT, 'www', 'voice', k + '.mp3')
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(f):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-af', FILTER, '-ac', '1', '-ar', '24000', '-b:a', '56k', dst], check=True)
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst]).decode())
        if not (0.25 <= d <= 1.6 + 0.16 * len(T[k])): print(f'LẠ {k} {d:.2f}s | {T[k]}'); bad.append(k)
    missing = [k for k in T if not os.path.exists(os.path.join(ROOT, 'www', 'voice', k + '.mp3'))]
    print(f'có {len(T) - len(missing)}/{len(T)} câu; thiếu {len(missing)}; cần xem lại: {" ".join(bad) or "không"}')
    if missing: print('thiếu:', ' '.join(missing))


if __name__ == '__main__':
    main()
