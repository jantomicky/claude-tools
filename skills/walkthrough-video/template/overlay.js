(() => {
  const css = `
    #walk-root { position: fixed; inset: 0; pointer-events: none; z-index: 2147483647; font-family: Lato, 'Segoe UI', Arial, sans-serif;
      --walk-accent: #722ed1; --walk-accent-rgb: 114, 46, 209; --walk-accent-on-dark: #d3adf7; }
    #walk-cursor { position: absolute; width: 22px; height: 22px; margin: -11px 0 0 -11px; border-radius: 50%;
      background: rgba(var(--walk-accent-rgb), .6); border: 2px solid #fff; box-shadow: 0 1px 6px rgba(0,0,0,.35); transition: transform .12s; }
    #walk-cursor.down { transform: scale(.7); }
    .walk-ripple { position: absolute; width: 44px; height: 44px; margin: -22px 0 0 -22px; border-radius: 50%;
      border: 3px solid var(--walk-accent); animation: walk-ripple .6s ease-out forwards; }
    @keyframes walk-ripple { from { transform: scale(.3); opacity: 1 } to { transform: scale(1.6); opacity: 0 } }
    #walk-hl { position: absolute; border: 3px solid var(--walk-accent); border-radius: 8px; opacity: 0;
      box-shadow: 0 0 0 4000px rgba(20, 20, 30, .28), 0 0 18px rgba(var(--walk-accent-rgb), .9);
      transition: all .35s ease; }
    #walk-cap { position: absolute; left: 50%; bottom: 72px; transform: translateX(-50%); max-width: 1180px;
      background: rgba(22, 22, 30, .92); color: #fff; border-radius: 14px; padding: 18px 28px 20px;
      box-shadow: 0 8px 30px rgba(0,0,0,.35); opacity: 0; transition: opacity .3s, top .3s, bottom .3s; }
    #walk-cap.top { bottom: auto; top: 70px; }
    #walk-cap .ch { display: inline-block; background: var(--walk-accent); color: #fff; font-weight: 700; font-size: 15px;
      letter-spacing: .04em; text-transform: uppercase; border-radius: 6px; padding: 3px 10px; margin-bottom: 8px; }
    #walk-cap .tx { font-size: 26px; line-height: 1.35; }
    #walk-cap .tx b { color: var(--walk-accent-on-dark); font-weight: 700; }
    #walk-title { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
      background: linear-gradient(135deg, #1f1f2b 0%, #2d2640 100%); color: #fff; opacity: 0; transition: opacity .5s; }
    #walk-title h1 { font-size: 64px; margin: 0 0 18px; font-weight: 800; }
    #walk-title h1 span { color: var(--walk-accent-on-dark); }
    #walk-title p { font-size: 28px; margin: 0; opacity: .85; }
  `;

  const mount = () => {
    if (document.getElementById('walk-root')) return;
    const style = document.createElement('style');
    style.textContent = css;
    document.head.appendChild(style);
    const root = document.createElement('div');
    root.id = 'walk-root';
    root.innerHTML = '<div id="walk-hl"></div><div id="walk-cap"><div class="ch"></div><div class="tx"></div></div><div id="walk-title"></div><div id="walk-cursor"></div>';
    document.body.appendChild(root);

    const cur = root.querySelector('#walk-cursor');
    const hl = root.querySelector('#walk-hl');
    const cap = root.querySelector('#walk-cap');
    const title = root.querySelector('#walk-title');
    let lastHl = null;

    addEventListener('mousemove', e => { cur.style.left = e.clientX + 'px'; cur.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', () => cur.classList.add('down'), true);
    addEventListener('mouseup', () => cur.classList.remove('down'), true);

    const placeCaption = () => {
      const r = cap.getBoundingClientRect();
      const capTop = innerHeight - 72 - Math.max(r.height, 110);
      cap.classList.toggle('top', !!lastHl && lastHl.y + lastHl.height > capTop - 10);
    };

    window.__walk = {
      caption(ch, text) {
        if (!text) { cap.style.opacity = 0; return; }
        cap.querySelector('.ch').textContent = ch;
        cap.querySelector('.ch').style.display = ch ? '' : 'none';
        cap.querySelector('.tx').innerHTML = text;
        placeCaption();
        cap.style.opacity = 1;
      },
      highlight(b, pad = 6) {
        lastHl = b;
        if (!b) { hl.style.opacity = 0; placeCaption(); return; }
        Object.assign(hl.style, {
          left: b.x - pad + 'px', top: b.y - pad + 'px',
          width: b.width + pad * 2 + 'px', height: b.height + pad * 2 + 'px', opacity: 1,
        });
        placeCaption();
      },
      ripple() {
        const r = document.createElement('div');
        r.className = 'walk-ripple';
        r.style.left = cur.style.left;
        r.style.top = cur.style.top;
        root.appendChild(r);
        setTimeout(() => r.remove(), 700);
      },
      title(h, s) {
        if (!h) { title.style.opacity = 0; return; }
        title.innerHTML = `<h1>${h}</h1><p>${s ?? ''}</p>`;
        title.style.opacity = 1;
      },
    };
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount);
  else mount();
})();
