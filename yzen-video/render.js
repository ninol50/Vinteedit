// BUILD=build/ep node render.js preview t1 t2 ...   -> $BUILD/preview_<t>.png
// BUILD=build/ep OUT=video.mp4 node render.js full
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const B = process.env.BUILD || 'build', OUTV = process.env.OUT || 'yzen-meditation.mp4';
(async () => {
  const tl = JSON.parse(fs.readFileSync(B + '/timeline.json', 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto('file://' + path.resolve('scene.html'));
  await page.evaluate(async tl => { window.setTimeline(tl); await document.fonts.load('700 40px Fredoka'); }, tl);
  const mode = process.argv[2];
  if (mode === 'preview') {
    for (const t of process.argv.slice(3)) {
      const d = await page.evaluate(t => { draw(+t); return document.getElementById('c').toDataURL('image/png'); }, t);
      fs.writeFileSync(`${B}/preview_${t}.png`, Buffer.from(d.split(',')[1], 'base64'));
    }
  } else {
    const n = Math.round(tl.total * tl.fps);
    const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(tl.fps), '-c:v', 'mjpeg', '-i', '-',
      '-i', B + '/mix.wav', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium',
      '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUTV], { stdio: ['pipe', 'ignore', 'inherit'] });
    for (let i = 0; i < n; i++) {
      const d = await page.evaluate(t => { draw(t); return document.getElementById('c').toDataURL('image/jpeg', 0.92); }, i / tl.fps);
      if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 150 === 0) console.log('frame', i, '/', n);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();
