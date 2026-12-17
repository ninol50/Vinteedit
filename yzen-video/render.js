// node render.js preview t1 t2 ...   -> build/preview_<t>.png
// node render.js full                -> yzen-meditation.mp4
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
(async () => {
  const tl = JSON.parse(fs.readFileSync('build/timeline.json', 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve('scene.html'));
  await page.evaluate(async tl => { window.setTimeline(tl); await document.fonts.load('800 40px Inter'); await document.fonts.load('600 40px Inter'); }, tl);
  const mode = process.argv[2];
  if (mode === 'preview') {
    for (const t of process.argv.slice(3)) {
      const d = await page.evaluate(t => { draw(+t); return document.getElementById('c').toDataURL('image/png'); }, t);
      fs.writeFileSync(`build/preview_${t}.png`, Buffer.from(d.split(',')[1], 'base64'));
    }
  } else {
    const n = Math.round(tl.total * tl.fps);
    const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(tl.fps), '-c:v', 'mjpeg', '-i', '-',
      '-i', 'build/mix.wav', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium',
      '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', 'yzen-meditation.mp4'], { stdio: ['pipe', 'ignore', 'inherit'] });
    for (let i = 0; i < n; i++) {
      const d = await page.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', 0.92); }, i / tl.fps);
      if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 150 === 0) console.log('frame', i, '/', n);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
