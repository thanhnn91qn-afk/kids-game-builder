"""Cắt tờ ảnh lưới (Gemini) thành từng ảnh WebP vuông.
Dùng: python <skill>/scripts/cut_sheet.py <sheet.png> <thư mục ra> <cột> <hàng> key1 key2 ...
Đường cắt được chọn tại chỗ ít nét vẽ nhất gần vị trí chia đều, nên ảnh hơi lệch lưới vẫn cắt đúng."""
import sys, os
from PIL import Image
import numpy as np

SIZE = 256


def best_cut(profile, approx, span):
    lo, hi = max(1, approx - span), min(len(profile) - 1, approx + span)
    seg = profile[lo:hi]
    m = seg.min()
    idx = np.where(seg <= m + max(1, m * 0.05))[0]  # vùng trống: lấy điểm giữa
    return lo + int(idx[len(idx) // 2])


def main():
    src, out, cols, rows, *keys = sys.argv[1:]
    cols, rows = int(cols), int(rows)
    assert len(keys) == cols * rows, f'cần {cols*rows} khoá, có {len(keys)}'
    im = Image.open(src).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    im = Image.alpha_composite(bg, im).convert('RGB')
    a = np.asarray(im).astype(int)
    ink = (a.min(axis=2) < 225)  # điểm có nét
    W, H = im.size
    xs = [0] + [best_cut(ink.sum(0), W * i // cols, W // (cols * 3)) for i in range(1, cols)] + [W]
    ys = [0] + [best_cut(ink.sum(1), H * j // rows, H // (rows * 3)) for j in range(1, rows)] + [H]
    os.makedirs(out, exist_ok=True)
    n = 0
    for j in range(rows):
        for i in range(cols):
            key = keys[n]; n += 1
            if key == '-':
                continue
            box = ink[ys[j]:ys[j + 1], xs[i]:xs[i + 1]]
            yy, xx = np.where(box)
            if len(xx) == 0:
                print('trống:', key); continue
            x0, x1 = xs[i] + xx.min(), xs[i] + xx.max()
            y0, y1 = ys[j] + yy.min(), ys[j] + yy.max()
            side = int(max(x1 - x0, y1 - y0) * 1.08)
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            crop = im.crop((x0, y0, x1 + 1, y1 + 1))
            sq = Image.new('RGB', (side, side), (255, 255, 255))
            sq.paste(crop, ((side - crop.width) // 2, (side - crop.height) // 2))
            sq.resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(out, key + '.webp'), 'WEBP', quality=82)
    print('ok', n, 'ô ->', out)


if __name__ == '__main__':
    main()
