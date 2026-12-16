// Delete account page: email -> one-time code -> account deleted.
// The backend answers the same way whether or not the email has an account.
{
  const box = document.getElementById('delete-form');
  if (box) {
    const API = box.dataset.api.replace(/\/$/, '');
    const step = n => box.querySelector(`[data-step="${n}"]`);
    const fEmail = step('email'), fOtp = step('otp'), done = step('done'), fb = step('fallback');
    const msg = box.querySelector('.del-msg');
    const resend = box.querySelector('[data-resend]');
    let email = '', cooldown = 0, timer = null;

    const say = (text, kind = '') => { msg.textContent = text; msg.className = 'del-msg ' + kind; };
    const show = n => {
      [fEmail, fOtp, done, fb].forEach(el => { el.hidden = el !== step(n); });
      const focusEl = (n === 'done' || n === 'fallback') ? step(n) : step(n).querySelector('input');
      focusEl && focusEl.focus();
    };
    const busy = (form, on, label) => {
      const b = form.querySelector('button[type=submit]');
      if (on) { b.dataset.label = b.textContent; b.textContent = label; } else if (b.dataset.label) b.textContent = b.dataset.label;
      b.disabled = on;
    };
    const wait = s => s >= 60 ? `${Math.ceil(s / 60)} minutes` : `${s} seconds`;

    async function call(path, body) {
      const ctl = new AbortController();
      const t = setTimeout(() => ctl.abort(), 15000);
      try {
        const r = await fetch(API + path, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body), signal: ctl.signal, credentials: 'omit'
        });
        let data = {};
        try { data = await r.json(); } catch (_) {}
        return { status: r.status, retry: +(r.headers.get('Retry-After') || data.retry_after || 0), data };
      } catch (_) {
        return { status: 0, data: {} };
      } finally { clearTimeout(t); }
    }

    function startCooldown(s) {
      cooldown = s; clearInterval(timer);
      const tick = () => {
        resend.disabled = cooldown > 0;
        resend.textContent = cooldown > 0 ? `Resend code in ${cooldown}s` : 'Resend code';
        if (cooldown-- <= 0) clearInterval(timer);
      };
      tick(); timer = setInterval(tick, 1000);
    }

    // If the deletion API can't be reached (not live yet, down, blocked), fall back to email.
    function fallback() {
      clearInterval(timer); say('');
      const body = `Please delete my EmoTalker account.\n\nGmail address on my EmoTalker account: ${email || ''}\nDisplay name in the app: \n`;
      fb.querySelector('[data-mailto]').href = `mailto:info@bignext.io?subject=${encodeURIComponent('Delete my EmoTalker account')}&body=${encodeURIComponent(body)}`;
      show('fallback');
    }

    function common(res) {
      if (res.status === 0 || res.status === 404 || res.status === 405 || res.status >= 500) { fallback(); return true; }
      if (res.status === 429) { say(`Too many attempts. Please try again in ${wait(res.retry || 900)}.`, 'err'); return true; }
      return false;
    }

    async function requestCode() {
      const res = await call('/api/v1/account-deletion/request', { email });
      if (common(res)) return false;
      if (res.status === 422 || res.status === 400) { say('Please enter a valid email address.', 'err'); return false; }
      fOtp.querySelector('[data-email]').textContent = email;
      startCooldown(res.data.resend_after || 60);
      return true;
    }

    fEmail.addEventListener('submit', async e => {
      e.preventDefault();
      const input = fEmail.elements.email;
      const v = input.value.trim().toLowerCase();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) || v.length > 254) {
        input.setAttribute('aria-invalid', 'true'); say('Please enter a valid email address.', 'err'); input.focus(); return;
      }
      input.removeAttribute('aria-invalid'); email = v; say('');
      busy(fEmail, true, 'Sending…');
      const ok = await requestCode();
      busy(fEmail, false);
      if (ok) { fOtp.reset(); show('otp'); }
    });

    fOtp.addEventListener('submit', async e => {
      e.preventDefault();
      const otp = fOtp.elements.otp.value.replace(/\D/g, '');
      if (otp.length !== 6) { fOtp.elements.otp.setAttribute('aria-invalid', 'true'); say('Enter the 6-digit code from the email.', 'err'); fOtp.elements.otp.focus(); return; }
      if (!fOtp.elements.ack.checked) { say('Please tick the box to confirm.', 'err'); fOtp.elements.ack.focus(); return; }
      fOtp.elements.otp.removeAttribute('aria-invalid'); say('');
      busy(fOtp, true, 'Deleting…');
      const res = await call('/api/v1/account-deletion/confirm', { email, code: otp, otp });
      busy(fOtp, false);
      if (common(res)) return;
      if (res.status === 200 || res.status === 204) {
        const when = res.data.scheduled_deletion_at && new Date(res.data.scheduled_deletion_at);
        if (when && !isNaN(when)) done.querySelector('[data-when]').textContent = when.toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' });
        clearInterval(timer); say(''); show('done'); return;
      }
      if (res.status === 409) { say('You\'re in a call right now. End the call, then try again.', 'err'); return; }
      if (res.status === 400 || res.status === 422) {
        const left = res.data.attempts_left;
        fOtp.elements.otp.setAttribute('aria-invalid', 'true'); fOtp.elements.otp.select();
        say(left === 0 ? 'That code is no longer valid. Tap "Resend code" to get a new one.'
          : `That code is wrong or has expired.${left ? ` ${left} attempt${left === 1 ? '' : 's'} left.` : ''}`, 'err');
        return;
      }
      say('Something went wrong. Please try again, or email info@bignext.io.', 'err');
    });

    fOtp.elements.otp.addEventListener('input', e => { e.target.value = e.target.value.replace(/\D/g, '').slice(0, 6); });

    resend.addEventListener('click', async () => {
      if (cooldown > 0) return;
      resend.disabled = true; say('');
      if (await requestCode()) say('We sent a new code. Use the newest email.', 'ok'); else resend.disabled = false;
    });

    box.querySelector('[data-restart]').addEventListener('click', () => {
      clearInterval(timer); cooldown = 0; say(''); fEmail.reset(); show('email');
    });
  }
}
