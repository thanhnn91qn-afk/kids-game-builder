"""Kiểm tra giọng đọc: nhờ Gemini nghe lại từng file và so với câu gốc (tìm file đọc lặp/sai).
Dùng: python <skill>/scripts/check_voice.py <tiền tố khoá...>   vd: python <skill>/scripts/check_voice.py animals_ s_ q_animals_
Key đọc như make_voice_gemini.py. In các file có lời nghe được khác câu gốc."""
import base64, json, os, subprocess, sys, urllib.request

ROOT = os.getcwd()  # chạy từ thư mục gốc dự án game
KEY = os.environ.get('GEMINI_API_KEY') or open(os.path.expanduser(os.environ.get('GEMINI_KEY_FILE', '~/.gemini_key.txt'))).read().strip()
MODEL = os.environ.get('CHECK_MODEL', 'gemini-3-flash-preview')


def texts():
    js = "const m=require('./' + (process.env.VOICE_LIST_JS || 'www/js/learn_data.js'));process.stdout.write(JSON.stringify(m.learnVoiceList()))"
    return json.loads(subprocess.check_output(['node', '-e', js], cwd=ROOT).decode('utf-8'))


def transcribe(keys):
    parts = [{'text': 'Nghe từng đoạn âm thanh tiếng Việt dưới đây và chép lại CHÍNH XÁC những gì được đọc, '
                      'kể cả từ bị lặp lại hay tiếng thừa. Trả về JSON {"<nhãn>": "<lời nghe được>"}.'}]
    for k in keys:
        parts.append({'text': f'Nhãn: {k}'})
        parts.append({'inlineData': {'mimeType': 'audio/mp3', 'data': base64.b64encode(open(os.path.join(ROOT, 'www', 'voice', k + '.mp3'), 'rb').read()).decode()}})
    body = {'contents': [{'role': 'user', 'parts': parts}], 'generationConfig': {'responseMimeType': 'application/json', 'temperature': 0}}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
                                 data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    r = json.load(urllib.request.urlopen(req, timeout=300))
    d = json.loads(r['candidates'][0]['content']['parts'][0]['text'])
    if isinstance(d, list): d = {k: v for x in d for k, v in (x.items() if isinstance(x, dict) else [])}
    return d


def norm(s):
    return ''.join(c for c in s.lower() if c.isalnum() or c == ' ').split()


def main():
    pre = sys.argv[1:]
    items = [(k, t) for k, t in texts() if any(k.startswith(p) for p in pre)]
    for i in range(0, len(items), 20):
        chunk = items[i:i + 20]
        for attempt in range(4):
            try: heard = transcribe([k for k, _ in chunk]); break
            except Exception as e: print('  thử lại:', e, flush=True); __import__('time').sleep(15)
        else: print('  BỎ QUA lô', chunk[0][0]); continue
        for k, t in chunk:
            h = heard.get(k, '?')
            flag = 'ok ' if norm(h) == norm(t) else 'KHÁC'
            print(f'{flag} {k:24s} | gốc: {t} | nghe: {h}', flush=True)


if __name__ == '__main__':
    main()
