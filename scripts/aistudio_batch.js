// Dán vào Console (hoặc chạy bằng công cụ trình duyệt) ở trang https://aistudio.google.com/generate-speech?hl=en
// sau khi đã: Create new dialog → chọn giọng (vd. Leda) ở Speaker settings → điền Style.
// Mỗi lượt đọc nhiều câu, ngăn nhau bằng <long pause>, tải về "batch__<tên>.wav" trong thư mục Downloads.
// Sau đó cắt: python <skill>/scripts/split_batch.py ~/Downloads/batch__<tên>.wav khoá1 khoá2 ...
// Hạn mức miễn phí tính theo SỐ LƯỢT (khoảng 50 lượt/ngày), nên 20–25 câu một lượt là lợi nhất.

window.__runBatch = async function (name, lines) {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const runBtn = () => [...document.querySelectorAll('button')].find(b => /Run|Stop/.test(b.textContent));
  const busy = () => /Stop/.test(runBtn()?.textContent || '');
  const src = () => document.querySelector('audio')?.src || '';
  const quota = () => /Quota limit reached/i.test(document.body.innerText);
  const ta = document.querySelector('textarea[aria-label="Speech block text"]');
  const before = src();
  // gán giá trị qua setter gốc để khung soạn thảo (Angular) nhận thay đổi
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, lines.join('\n<long pause>\n'));
  ta.dispatchEvent(new Event('input', { bubbles: true })); ta.dispatchEvent(new Event('change', { bubbles: true }));
  await sleep(500); runBtn().click();
  const t0 = Date.now(); let last = '', since = 0;
  while (Date.now() - t0 < 240000) {
    await sleep(500);
    if (quota()) return 'quota';
    const s = src();
    if (s && s !== before && s.length > 30000 && !busy()) {
      if (s === last) { if (Date.now() - since > 2500) break; } else { last = s; since = Date.now(); }
    }
    if (Date.now() - t0 > 15000 && !busy() && src() === before) return 'no audio';
  }
  if (!last) return 'timeout';
  const a = document.createElement('a'); a.href = last; a.download = 'batch__' + name + '.wav';
  document.body.appendChild(a); a.click(); a.remove();
  return 'ok';
};

// Chạy nhiều lượt nối tiếp: B = [[tên, [câu1, câu2, ...]], ...]; dừng khi hết hạn mức.
window.__runAll = async function (B) {
  window.__bq = { log: [], running: true };
  for (const [n, lines] of B) {
    const r = await window.__runBatch(n, lines);
    window.__bq.log.push(n + ': ' + r);
    if (r === 'quota') break;
    await new Promise(r => setTimeout(r, 3000));
  }
  window.__bq.running = false;
  return window.__bq.log;
};
