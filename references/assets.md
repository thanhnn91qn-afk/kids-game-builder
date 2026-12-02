# Ảnh, giọng đọc, tiếng thật

## Mẫu câu lệnh Gemini (ảnh)

**Tờ biểu tượng / sticker (12 hình):**
> Hãy tạo hình ảnh: một tờ 12 sticker kawaii hoạt hình bóng bẩy cho trẻ em, viền dày mềm, màu tươi, xếp lưới 4 cột 3 hàng, nhiều khoảng trắng giữa các hình, nền trắng tinh, không chữ. Thứ tự: 1) …, 2) …, … 12) ….

Tờ tiếp theo trong cùng cuộc trò chuyện: "Hãy tạo hình ảnh mới cùng phong cách y hệt: …" để các tờ đồng bộ.

**Nhân vật nhiều tư thế:**
> Hãy tạo hình ảnh: tờ sprite một chú mèo con hoạt hình dễ thương (cùng một nhân vật trong mọi ô), lưới 4 cột 3 hàng, nền trắng tinh, không chữ. Các tư thế: đứng yên, vui vẻ, kêu meo, nhảy múa (2 kiểu), đang ăn, đang ngủ, đang tắm, chơi bóng, cười lớn, ngạc nhiên, vẫy tay.

**Ảnh nền ngang:**
> Hãy tạo hình ảnh: phong cảnh hoạt hình dễ thương khổ ngang 16:9 làm nền trò chơi cho bé, …, không có nhân vật, không chữ.

Mẹo:
- Bị từ chối → cuộc trò chuyện mới; bỏ từ như "súng", "vũ khí", đổi sang "đũa phép", "bình tưới"…
- Ảnh tải về khoảng 2400×1792; cắt ra 200–256 px là đủ nét cho điện thoại.
- Ảnh thẻ học (con vật, đồ vật) để nền vuông trắng (`cut_sheet.py`); nhân vật/biểu tượng để nền trong suốt (`cut_sprites.py`).

## Giọng đọc

Mô tả giọng (Style) đã dùng, giọng **Leda**:
> Giọng cô giáo mầm non người Hà Nội, nữ trẻ, vui tươi, ấm áp, trìu mến, đọc chậm rãi, rõ ràng, tròn vành rõ chữ cho bé 3 tuổi nghe. Câu cảm thán đọc thật hào hứng, tiếng kêu con vật đọc vui nhộn.

Các loại câu nên có: tên trò ("Vòng quay quà"), lời khen ("Giỏi quá!"), lời nhắc ("Thử lại nhé!"), tên từng thẻ, câu hỏi đố ("Đâu là con mèo?"), tên chủ đề.

Lô câu (mỗi lô 20–25 câu, cùng loại để dễ kiểm tra): đồ vật / đồ chơi + xe / chữ cái / số + chủ đề / câu hỏi chia 25 câu một lô. Chữ cái đọc âm ("Bờ", "Cờ") cắt vẫn chuẩn vì khoảng nghỉ dài hơn hẳn âm.

Có thể dùng API (`generativelanguage.googleapis.com`, model TTS, `responseModalities: ["AUDIO"]`, `speechConfig.voiceConfig.prebuiltVoiceConfig.voiceName`) khi có khoá trả phí; khoá miễn phí rất ít lượt.

## Tiếng thật (CC0)

| Dùng cho | Nguồn gợi ý (BigSoundBank, từ khoá tìm) |
|---|---|
| Con vật | tên con vật tiếng Anh; Wikimedia cho sư tử, voi, khỉ, hổ, rắn, gấu, cá heo |
| Xe cộ, đồng hồ, điện thoại | car horn, train, helicopter, ambulance siren, clock, phone |
| Thiên nhiên | rain, thunder, wind, waves, stream, birds, crickets, fire, drops |
| Ăn mừng | applause, party horn, balloon burst, cheering |
| Hiệu ứng | snare drum, cymbal, coin in cup, chimes, whoosh, laughter of children, kiss, splash, water bubbles, fireworks, cat purr, apple crunched, snoring child, yawn, squeak toy, large spring, robot |

Tải: mở trang âm thanh để lấy số id, rồi `curl -L -A "Mozilla/5.0" -o x.mp3 https://bigsoundbank.com/UPLOAD/mp3/<id>.mp3`.
Cắt: `trim_sfx.py` lấy đoạn to nhất dài N giây, lùi về đầu tiếng, mờ cuối, chuẩn hoá −14 LUFS. Tiếng vỗ tay/reo hò nên giảm còn ~45% để không át giọng đọc.
