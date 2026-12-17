// node profile.js -> photo-profil-yzen.png (1080x1080, safe for circle crop)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const tl = JSON.parse(fs.readFileSync('build/timeline.json', 'utf8'));
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.resolve('scene.html'));
  const d = await p.evaluate(async tl => {
    setTimeline(tl); await document.fonts.load('700 40px Fredoka');
    cv.width = 1080; cv.height = 1080; const t = 1.0;
    zenNight(t, { x: -20, y: -75, s: 1.5 });
    // big full moon, upper right
    const g = ctx.createRadialGradient(790, 300, 120, 790, 300, 520);
    g.addColorStop(0, 'rgba(255,236,170,0.7)'); g.addColorStop(1, 'rgba(255,220,140,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1080);
    ell(790, 300, 230, 230); fillOut('#f7e6a6', 9);
    ctx.fillStyle = 'rgba(200,170,100,0.4)';
    for (const [x, y, r] of [[730, 240, 40], [860, 360, 50], [840, 220, 24], [700, 380, 28]]) { ell(x, y, r, r * 0.8); ctx.fill(); }
    ctx.save(); ctx.translate(520, 520); ctx.scale(1.38, 1.38); yzen(t); ctx.restore();
    return cv.toDataURL('image/png');
  }, tl);
  fs.writeFileSync('photo-profil-yzen.png', Buffer.from(d.split(',')[1], 'base64'));
  await b.close();
})();
