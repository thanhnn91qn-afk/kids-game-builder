"""Cắt tờ ảnh lưới Gemini (nền trắng) thành từng hình nền trong suốt (WebP), dùng cho nhân vật trong trò chơi.
Dùng: python <skill>/scripts/cut_sprites.py <sheet.png> <thư mục ra> <cột> <hàng> <cạnh dài px> key1 key2 ...  ('-' = bỏ ô)
Nền trắng nối với mép ô được xoá (loang từ mép), nên phần trắng bên trong hình (mắt, bụng) vẫn giữ."""
import sys, os
from collections import deque
from PIL import Image, ImageFilter
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_sheet import best_cut


def clear_bg(rgb, tol=235):
    """Trả về mặt nạ alpha: 0 cho điểm nền trắng loang được từ mép."""
    h, w, _ = rgb.shape
    light = rgb.min(axis=2) >= tol
    bg = np.zeros((h, w), bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if light[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if light[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and light[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; q.append((ny, nx))
    return bg


def main():
    src, out, cols, rows, size, *keys = sys.argv[1:]
    cols, rows, size = int(cols), int(rows), int(size)
    assert len(keys) == cols * rows, f'cần {cols*rows} khoá, có {len(keys)}'
    im = Image.open(src).convert('RGB')
    a = np.asarray(im).astype(int)
    ink = a.min(axis=2) < 225
    W, H = im.size
    xs = [0] + [best_cut(ink.sum(0), W * i // cols, W // (cols * 3)) for i in range(1, cols)] + [W]
    ys = [0] + [best_cut(ink.sum(1), H * j // rows, H // (rows * 3)) for j in range(1, rows)] + [H]
    os.makedirs(out, exist_ok=True)
    n = 0
    for j in range(rows):
        for i in range(cols):
            key = keys[n]; n += 1
            if key == '-': continue
            cell = a[ys[j]:ys[j + 1], xs[i]:xs[i + 1]]
            bg = clear_bg(cell)
            alpha = Image.fromarray(np.where(bg, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
            yy, xx = np.where(~bg)
            if len(xx) == 0: print('trống:', key); continue
            box = (xx.min(), yy.min(), xx.max() + 1, yy.max() + 1)
            rgba = Image.fromarray(cell.astype(np.uint8)).convert('RGBA'); rgba.putalpha(alpha)
            spr = rgba.crop(box)
            k = size / max(spr.size)
            spr = spr.resize((max(1, round(spr.width * k)), max(1, round(spr.height * k))), Image.LANCZOS)
            spr.save(os.path.join(out, key + '.webp'), 'WEBP', quality=86)
            print(f'{key}: {spr.width}x{spr.height}')
    print('ok ->', out)


if __name__ == '__main__':
    main()
