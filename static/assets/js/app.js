(() => {
  const $ = (s, r=document) => r.querySelector(s);
  const saved = () => { try { return JSON.parse(localStorage.getItem('rh_saved') || '[]'); } catch { return []; } };
  const writeSaved = a => localStorage.setItem('rh_saved', JSON.stringify(a));

  // Client-side search for the discovery cards on Explore.
  const search = $('[data-discovery-search]');
  if (search) search.addEventListener('input', () => {
    const q = search.value.toLowerCase().trim();
    document.querySelectorAll('.story-card').forEach(card => card.hidden = !card.innerText.toLowerCase().includes(q));
  });

  // Demo bookmarks. These are saved only in this browser, not in a database.
  document.querySelectorAll('[data-bookmark]').forEach(btn => {
    const id = btn.dataset.bookmark;
    const paint = () => { const on = saved().includes(id); btn.classList.toggle('is-saved', on); btn.textContent = on ? '★ Saved' : '☆ Save discovery'; };
    paint();
    btn.addEventListener('click', () => {
      const current = saved(); writeSaved(current.includes(id) ? current.filter(x => x !== id) : [...current, id]); paint();
    });
  });

  // Random jump to a discovery or exploration page.
  document.querySelectorAll('[data-random-discovery]').forEach(btn => btn.addEventListener('click', () => {
    const paths = ['discovery.html', 'rabbit-hole.html', 'explore.html'];
    location.href = paths[Math.floor(Math.random() * paths.length)];
  }));

  // Reading progress indicator.
  const bar = $('[data-reading-progress]');
  if (bar) addEventListener('scroll', () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = `${max > 0 ? scrollY / max * 100 : 0}%`;
  }, { passive: true });
})();
