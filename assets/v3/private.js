/* Private page: decrypts assets/private/*.bin in the browser.
   Nothing readable is stored on the server; the password never leaves this page. */
(() => {
  'use strict';
  const form = document.querySelector('[data-private-form]');
  if (!form) return;
  const input = form.querySelector('input[type="password"]');
  const status = document.querySelector('[data-private-status]');
  const vault = document.querySelector('[data-private-vault]');
  const base = form.dataset.base || 'assets/private/';
  let key = null;

  const bytes = url => fetch(url, { cache: 'no-store' }).then(r => (r.ok ? r.arrayBuffer() : Promise.reject(r.status)));
  async function derive(password, salt) {
    const material = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({ name: 'PBKDF2', salt, iterations: 310000, hash: 'SHA-256' }, material, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
  }
  const open = (k, iv, data) => crypto.subtle.decrypt({ name: 'AES-GCM', iv }, k, data);

  function render(index) {
    vault.querySelector('[data-vault-title]').textContent = index.title;
    vault.querySelector('[data-vault-note]').textContent = index.note;
    const list = vault.querySelector('[data-vault-list]');
    list.innerHTML = '';
    index.documents.forEach(doc => {
      const li = document.createElement('li');
      li.innerHTML = '<div><strong></strong><span></span></div><div class="actions"><button type="button" class="btn btn-primary">Open</button><button type="button" class="btn">Download</button></div>';
      li.querySelector('strong').textContent = doc.title;
      li.querySelector('span').textContent = doc.meta;
      const [openBtn, saveBtn] = li.querySelectorAll('button');
      const get = async () => {
        const buf = new Uint8Array(await bytes(base + doc.bin));
        const plain = await open(key, buf.slice(0, 12), buf.slice(12));
        return URL.createObjectURL(new Blob([plain], { type: doc.type }));
      };
      openBtn.addEventListener('click', async () => { openBtn.disabled = true; try { window.open(await get(), '_blank', 'noopener'); } finally { openBtn.disabled = false; } });
      saveBtn.addEventListener('click', async () => { saveBtn.disabled = true; try { const a = document.createElement('a'); a.href = await get(); a.download = doc.filename; a.click(); } finally { saveBtn.disabled = false; } });
      list.appendChild(li);
    });
    form.hidden = true;
    vault.hidden = false;
  }

  form.addEventListener('submit', async e => {
    e.preventDefault();
    status.textContent = 'Checking…';
    try {
      const buf = new Uint8Array(await bytes(base + 'index.bin'));
      key = await derive(input.value, buf.slice(0, 16));
      const plain = await open(key, buf.slice(16, 28), buf.slice(28));
      status.textContent = '';
      render(JSON.parse(new TextDecoder().decode(plain)));
    } catch (err) {
      key = null;
      status.textContent = typeof err === 'number' ? 'The private area is not available right now.' : 'That password is not correct.';
      input.select();
    }
  });
})();
