---
name: kids-game-builder
description: Làm app trò chơi giáo dục cho bé 2–6 tuổi (HTML/CSS/JS thuần + Capacitor → APK Android). Gồm ảnh nhân vật/biểu tượng tạo bằng Gemini (cắt tờ sprite nền trắng thành WebP trong suốt), giọng đọc tiếng Việt bằng Gemini TTS trên AI Studio (đọc nhiều câu một lượt rồi tự cắt), tiếng thật CC0 (BigSoundBank, Wikimedia) và quy trình build/kiểm tra. Dùng khi người dùng muốn làm game cho trẻ em, thêm trò mới vào app kiểu "Bé Vui Học", tạo ảnh sprite bằng Gemini, tạo/cắt giọng đọc, thay tiếng máy bằng tiếng thật, hoặc build APK từ web game. Use for kids / toddler educational game apps, Gemini sprite sheets, Vietnamese TTS batching, CC0 sound effects, Capacitor APK.
---

# Làm game cho bé

Quy trình đã dùng thực tế để làm app "Bé Vui Học" (11 trò: piano, nhận biết, con gì kêu, bắn bóng, lật thẻ, vẽ tranh, pháo hoa, vòng quay quà, đập chuột chũi, mèo nhảy múa, âm thanh vui). Các script nằm trong `scripts/` của skill này; **chạy từ thư mục gốc dự án game** (nơi có `www/`).

Đọc thêm khi cần:
- `references/architecture.md` — cấu trúc dự án, màn hình, âm thanh, cách thêm một trò mới.
- `references/assets.md` — mẫu câu lệnh Gemini tạo ảnh, quy trình giọng đọc, nguồn tiếng thật.

## 1. Nguyên tắc thiết kế cho bé

- Màn hình ngang, nút to (≥ 64 px), chạm là có phản hồi ngay: tiếng + chuyển động + rung nhẹ.
- Không có "thua": sai thì nhắc nhẹ và cho làm lại; đúng thì khen bằng giọng đọc.
- Hết lượt chơi luôn có màn chúc mừng: sao, bóng bay, pháo hoa, tiếng vỗ tay.
- Nút quay lại và nút xoá **luôn hiện ở góc trên**, tách khỏi thanh công cụ (bé hay bấm nhầm thanh dưới).
- Mọi chữ trên màn hình đều có giọng đọc (bé chưa biết đọc). Thay emoji bằng ảnh vẽ cùng một phong cách.
- Hiệu ứng phải sinh động: nảy, lắc, toé sao, nhân vật đổi tư thế; nhưng không nháy chớp gắt.

## 2. Dựng dự án

```
www/index.html        mỗi màn là <section id="scr-<tên>" class="screen">
www/css/style.css     khung chung;  www/css/games.css  từng trò
www/js/audio.js       Sound: tiếng máy tạo (Web Audio) + phát file + tiếng thật
www/js/app.js         show(), SCREEN_HOOKS, celebrateScreen(), cài đặt
www/js/hub.js         danh sách GAMES ở màn chính (thêm trò = thêm 1 dòng)
www/js/<trò>.js       mỗi trò một module IIFE trả về { open/start }
www/img, www/sfx, www/voice
```

Capacitor: `npm i @capacitor/core @capacitor/android @capacitor/cli`, `npx cap init`, `npx cap add android`, `webDir: "www"`.
Build APK (cần JDK 17+ và Android SDK):
```
npx cap sync android && cd android && ./gradlew assembleDebug
# file ra: android/app/build/outputs/apk/debug/app-debug.apk
```
Chạy thử trên trình duyệt: `node <skill>/scripts/serve.js www 5178`, xem ở khung 873×393 (điện thoại nằm ngang).

## 3. Ảnh bằng Gemini (ứng dụng gemini.google.com)

1. Xin **một tờ 12 hình, lưới 4 cột × 3 hàng, nền trắng tinh, nhiều khoảng trắng giữa các hình, không chữ, không khung**, cùng một phong cách (mẫu ở `references/assets.md`). Viết câu lệnh **bằng tiếng Việt**; câu lệnh tiếng Anh đôi khi bị từ chối.
2. Nếu Gemini trả lời kiểu "tôi chỉ là mô hình ngôn ngữ" → mở **cuộc trò chuyện mới** và gửi lại; tránh từ nhạy cảm (súng, vũ khí…).
3. Tải ảnh gốc (nút tải ở góc phải trên ảnh), lưu vào `art/sheets/<tên>.png`.
4. Cắt thành WebP nền trong suốt:
   ```
   python <skill>/scripts/cut_sprites.py art/sheets/x.png www/img/<thư mục> 4 3 256 khoá1 ... khoá12   # '-' = bỏ ô
   ```
   Ảnh cần nền vuông trắng (thẻ học) thì dùng `cut_sheet.py` (cùng tham số, không có cạnh px).
5. Ghép ảnh xem trước (PIL) để kiểm tra trước khi đưa vào game.

Nhân vật có nhiều tư thế (mèo: đứng, nhảy, ăn, ngủ…; chuột chũi: thường, bị đập, cười trêu…) → một tờ 12 tư thế của **cùng một nhân vật**, đổi `src` ảnh theo hành động + hiệu ứng CSS.

## 4. Giọng đọc (Gemini TTS trên AI Studio)

- Gói Gemini Pro **không** áp dụng cho AI Studio; bản miễn phí giới hạn **theo số lượt (~50 lượt/ngày)**, làm mới khoảng 0h giờ Thái Bình Dương (~15h giờ Việt Nam). Độ dài mỗi lượt thì thoải mái.
- Vì vậy **đọc 20–25 câu trong một lượt**, ngăn bằng `<long pause>`, rồi cắt:
  1. Mở `https://aistudio.google.com/generate-speech?hl=en` (thêm `?hl=en` để giao diện tiếng Anh) → Create new dialog → Speaker settings: chọn giọng (vd. **Leda**) → Style: dán mô tả giọng (mẫu trong `references/assets.md`).
  2. Dán `scripts/aistudio_batch.js` vào Console, gọi `__runAll([[tên, [câu...]], ...])`. File về `~/Downloads/batch__<tên>.wav`.
  3. Cắt: `python <skill>/scripts/split_batch.py ~/Downloads/batch__<tên>.wav khoá1 khoá2 ...`
     Script chọn N−1 khoảng lặng dài nhất, gộp tiếng thở ngắn giữa khoảng nghỉ, cắt sát phần có tiếng nói, chuẩn hoá âm lượng, ghi `www/voice/<khoá>.mp3`. Nếu khoảng lặng không phân biệt rõ thì dừng, không ghi gì.
  4. Kiểm tra: `python <skill>/scripts/check_voice.py <tiền tố khoá>` (Gemini nghe lại và so câu gốc; cần `GEMINI_API_KEY` hoặc file `~/.gemini_key.txt`). Công cụ nghe **đôi khi tự bịa thêm chữ** → xem độ dài file trước khi kết luận sai; "Xờ/Sờ", "I dài/Y dài" là đúng.
- Danh sách câu nằm trong một file JS có `learnVoiceList()` trả về `[[khoá, câu], ...]` và `module.exports` (mặc định `www/js/learn_data.js`, đổi bằng `VOICE_LIST_JS`).
- Câu đọc kiểu "Con chó" nên **chỉ đọc tên**, tiếng thật phát ngay sau — không bắt TTS giả tiếng kêu.
- Giọng cũ đọc lặp chữ: `keep_segments.py <N> khoá...` giữ N đoạn đầu.

## 5. Tiếng thật thay tiếng máy tạo

- Nguồn CC0/miễn phí: **BigSoundBank** (`https://bigsoundbank.com/UPLOAD/mp3/<id>.mp3`, tìm qua trang `/search?q=`), **Wikimedia Commons** (CC0/PD, thử lại với User-Agent nếu nhận trang lỗi ~3 KB).
- Tải về `art/sound_raw/`, cắt đoạn hay nhất: `python <skill>/scripts/trim_sfx.py vào.mp3 www/sfx/<nhóm>/<tên>.mp3 <giây>`.
- Trong `audio.js` để bảng `REAL_FX = { tên: ['fx/tệp', ...] }`: `fx(name)` ưu tiên phát file thật (tải sẵn khi khởi động âm thanh), chưa có thì dùng tiếng máy tạo. Tiếng hoạt hình không có ngoài đời (laser, trượt lên/xuống, "oops") giữ tiếng máy.
- Ghi nguồn và giấy phép vào tài liệu dự án.

## 6. Kiểm tra trước khi giao

- Mở từng màn trên trình duyệt ở 873×393, bấm thử, đọc lỗi Console.
- `node -e "new Function(require('fs').readFileSync('www/js/x.js','utf8'))"` để bắt lỗi cú pháp nhanh.
- Build APK, ghi lại hướng dẫn (trò mới, nguồn ảnh/âm thanh, lệnh build) vào `HUONG_DAN.md` của dự án.
- **Không** để khoá API trong dự án hay APK.
