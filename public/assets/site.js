{
  const nav = document.querySelector('.nav');
  const btn = document.querySelector('.menu-btn');
  if (nav && btn) {
    btn.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', String(open));
    });
    nav.querySelectorAll('.nav-links a').forEach(a => a.addEventListener('click', () => {
      nav.classList.remove('open');
      btn.setAttribute('aria-expanded', 'false');
    }));
  }

  // Store buttons are placeholders until the app listings are live
  document.querySelectorAll('[data-store]').forEach(a => a.addEventListener('click', e => {
    if (a.getAttribute('href') === '#download') return;
    if (!a.getAttribute('href') || a.getAttribute('href') === '#') e.preventDefault();
  }));

  // Legal pages: highlight the section being read in the side contents
  const toc = document.querySelector('.toc');
  if (toc && 'IntersectionObserver' in window) {
    const links = new Map([...toc.querySelectorAll('a')].map(a => [a.getAttribute('href').slice(1), a]));
    const tocObserver = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting) {
          links.forEach(l => l.classList.remove('active'));
          const l = links.get(en.target.id);
          if (l) l.classList.add('active');
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    document.querySelectorAll('.doc section[id]').forEach(s => tocObserver.observe(s));
  }

  // Live call timer on the hero card
  const timer = document.querySelector('.timer');
  if (timer && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    let t = 252;
    setInterval(() => {
      t++;
      timer.textContent = String(Math.floor(t / 60)).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0');
    }, 1000);
  }
}
