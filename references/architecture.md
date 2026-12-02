# Cấu trúc app và cách thêm trò mới

## Màn hình

```html
<section id="scr-wheel" class="screen full">
  <button class="icon-btn back float" data-back aria-label="Quay lại">⬅</button>
  ...
</section>
```

```js
const SCREEN_HOOKS = {};               // { tên: { leave() { dừng timer, rAF, âm thanh } } }
function show(name, push = true) {
  if (push && current !== name) navStack.push(current);
  if (current !== name && SCREEN_HOOKS[current]?.leave) SCREEN_HOOKS[current].leave();
  Sound.stopVoice();
  document.querySelectorAll('.screen').forEach(s => s.classList.toggle('active', s.id === 'scr-' + name));
  current = name; document.body.dataset.screen = name;
}
// nút [data-back] → quay về màn trước trong navStack; nút Back của Android cũng vậy (@capacitor/app)
```

Màn chính là lưới thẻ sinh từ một mảng:

```js
const GAMES = [
  { id: 'wheel', title: 'Vòng quay quà', img: 'img/icons/wheel.webp', bg: 'linear-gradient(160deg,#ffd86b,#ff8a3d)',
    voice: 'g_wheel', open: () => Wheel.open() },
  ...
];
```

## Khuôn một trò

```js
const Wheel = (() => {
  let raf = 0, timers = [];
  function open() { show('wheel'); /* dựng lại trạng thái */ }
  function finish(score) {
    celebrateScreen({ title: 'Bé giỏi quá! 🎉', stars: 3, detail: `Bé được ${score} điểm`,
      again: () => open(), more: () => open(1), moreLabel: '⚡ Nhanh hơn' });
  }
  SCREEN_HOOKS.wheel = { leave() { cancelAnimationFrame(raf); timers.forEach(clearTimeout); Voice.cancel(); } };
  return { open };
})();
```

- Gắn sự kiện ngay khi nạp module (`$('wheel-go').onclick = ...`) nên thẻ `<script>` của trò phải đứng **sau** HTML và **trước** `hub.js`.
- Dùng `pointerdown` (không dùng `click`) cho thao tác chơi để phản hồi tức thì trên điện thoại.
- Một "token" cho mọi `setTimeout` của ván chơi (`later(fn, ms)` kiểm tra token) để rời màn là dừng sạch.
- Giới hạn số vật xuất hiện cùng lúc (vd. tối đa 3 chuột chũi) — quá nhiều làm bé rối.

## Âm thanh (`Sound`)

| Hàm | Dùng cho |
|---|---|
| `Sound.fx(name, delay)` | hiệu ứng ngắn; tiếng thật nếu có trong `REAL_FX`, không thì tiếng máy tạo |
| `Sound.playFile(url)` | phát một file (không cắt giọng đọc đang phát); gọi lại cùng url thì phát lại từ đầu |
| `Sound.playVoice(url)` / `Voice.say(key)` / `Voice.seq([keys], gap)` | giọng đọc, cắt câu trước |
| `Sound.noteTone(midi, delay, dur, type, vol)` | nốt nhạc (piano, tiếng tích khi vòng quay chạy) |
| `Sound.celebrate()` | nhạc chúc mừng |
| `Sound.loadBuf(url)` | tải trước file |

Khoá giọng: `'sfx:<nhóm>/<tên>'` → `sfx/<nhóm>/<tên>.mp3`, khoá khác → `voice/<khoá>.mp3`.
Toàn bộ âm thanh đi qua bộ nén + limiter để to rõ trên loa điện thoại mà không rè.

## Hiệu ứng hay dùng

- Bóng bay + pháo hoa trên `<canvas>` phủ màn hình; chạm bóng → nổ (tiếng nổ bóng thật).
- Sao/tia sáng: các `<span>` emoji/ảnh bay ra theo `--tx/--ty` bằng CSS animation rồi tự xoá.
- Rung màn (`.shake`), chớp sáng (`.flash`), số điểm bay lên (`+3`), chuỗi liên tiếp (`🔥 x5`).
- Nhân vật bằng ảnh: đổi tư thế = đổi `src`; thêm lớp CSS `jump / wiggle / dance1..3 / sleep`.
- Vòng quay: SVG, xoay `<g>` bằng rAF với easing `1-(1-k)^4`, ảnh trong ô xoay ngược để luôn đứng thẳng.

## Lưu trữ

`localStorage` (bọc try/catch) cho sao đã đạt, quà đã nhận, cài đặt (âm lượng, rung, nhạc nền).
