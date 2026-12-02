# kids-game-builder

Skill cho Claude Code: làm app trò chơi giáo dục cho bé 2–6 tuổi (HTML/CSS/JS thuần + Capacitor → APK Android).

- Ảnh nhân vật và biểu tượng tạo bằng Gemini, cắt tờ sprite thành WebP nền trong suốt.
- Giọng đọc tiếng Việt bằng Gemini TTS trên AI Studio: đọc 20–25 câu một lượt rồi tự cắt từng câu, để vượt giới hạn số lượt miễn phí.
- Tiếng thật CC0 (BigSoundBank, Wikimedia) thay cho tiếng máy tạo.
- Quy trình kiểm tra và build APK.

## Cài đặt

```
git clone https://github.com/thanhnn91qn-afk/kids-game-builder ~/.claude/skills/kids-game-builder
```

Cần: Python 3 (numpy, Pillow), ffmpeg, Node.js; JDK 17+ và Android SDK để build APK.
Khoá Gemini API (chỉ cho `check_voice.py`): biến `GEMINI_API_KEY` hoặc file `~/.gemini_key.txt`. Không đưa khoá vào dự án.

## Nội dung

- `SKILL.md`: quy trình chính.
- `references/architecture.md`: cấu trúc app, cách thêm trò mới, âm thanh, hiệu ứng.
- `references/assets.md`: mẫu câu lệnh Gemini, mô tả giọng đọc, nguồn tiếng thật.
- `scripts/`: các công cụ, chạy từ thư mục gốc dự án game:

| Script | Việc |
|---|---|
| `cut_sprites.py` | cắt tờ ảnh 4×3 nền trắng → WebP nền trong suốt |
| `cut_sheet.py` | cắt tờ ảnh → WebP vuông nền trắng |
| `aistudio_batch.js` | chạy trong trang AI Studio: đọc nhiều câu một lượt, tải `batch__*.wav` |
| `split_batch.py` | cắt file giọng dài thành từng câu `www/voice/<khoá>.mp3` |
| `import_tts_named.py` | nhập file `tts__<khoá>.wav` lẻ từ Downloads |
| `check_voice.py` | nhờ Gemini nghe lại và so với câu gốc |
| `keep_segments.py` | bỏ phần đọc lặp ở cuối file giọng |
| `trim_sfx.py` | cắt đoạn hay nhất của tiếng thật, chuẩn hoá âm lượng |
| `serve.js` | máy chủ tĩnh để chạy thử trên trình duyệt |
