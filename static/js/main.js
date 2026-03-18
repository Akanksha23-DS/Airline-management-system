// ── Live Clock ─────────────────────────────────────────────
function updateClock() {
  const el = document.getElementById('liveTime');
  if (!el) return;
  const now = new Date();
  const h = String(now.getHours()).padStart(2,'0');
  const m = String(now.getMinutes()).padStart(2,'0');
  const s = String(now.getSeconds()).padStart(2,'0');
  const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  el.textContent = `${months[now.getMonth()]} ${now.getDate()} · ${h}:${m}:${s}`;
}
updateClock();
setInterval(updateClock, 1000);

// ── Sidebar Toggle ─────────────────────────────────────────
function toggleSidebar() {
  document.getElementById('sidebar').classList.toggle('open');
}

// Click outside to close on mobile
document.addEventListener('click', function(e) {
  const sidebar = document.getElementById('sidebar');
  const toggle  = document.getElementById('sidebarToggle');
  if (window.innerWidth <= 900
      && sidebar && !sidebar.contains(e.target)
      && toggle  && !toggle.contains(e.target)) {
    sidebar.classList.remove('open');
  }
});

// ── Auto-dismiss alerts ────────────────────────────────────
document.querySelectorAll('.alert').forEach(function(a) {
  setTimeout(function() {
    a.style.opacity = '0';
    a.style.transform = 'translateY(-8px)';
    a.style.transition = '0.4s';
    setTimeout(function() { a.remove(); }, 400);
  }, 5000);
});

// ── Confirm dialogs ─────────────────────────────────────────
document.querySelectorAll('[data-confirm]').forEach(function(el) {
  el.addEventListener('click', function(e) {
    if (!confirm(el.dataset.confirm)) e.preventDefault();
  });
});

// ── Generate fake barcode lines for boarding pass ───────────
function generateBarcode(containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;
  const widths = [1,2,3,1,4,1,2,3,1,2,1,3,2,1,4,2,1,2,3,1,2,1,3,4,1,2,1,2,3,2,1,4,1,2,3];
  widths.forEach(function(w) {
    const line = document.createElement('div');
    line.className = 'barcode-line';
    line.style.width = w + 'px';
    container.appendChild(line);
  });
}

generateBarcode('barcodeContainer');
