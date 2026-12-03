import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname } from 'node:path';

const CHROME_PATH = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const URL = process.argv[2] || 'http://localhost:5173';
const WAIT_MS = parseInt(process.argv[3] || '4000', 10);
const SCREENSHOT_PATH = process.argv[4] || null;

async function run() {
  const port = 9500 + Math.floor(Math.random() * 400);
  const tempDir = `C:\\Users\\SHYAM MOHAN\\AppData\\Local\\Temp\\chrome_snap_${port}`;

  const proc = spawn(CHROME_PATH, [
    '--headless=new',
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${tempDir}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--use-gl=angle',
    '--use-angle=swiftshader',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--window-size=1440,900',
    URL
  ]);

  let pageWsUrl = null;
  const start = Date.now();
  while (Date.now() - start < 10000) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const targets = await res.json();
      const page = targets.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
      if (page) {
        pageWsUrl = page.webSocketDebuggerUrl;
        break;
      }
    } catch {}
    await new Promise(r => setTimeout(r, 250));
  }

  if (!pageWsUrl) {
    console.error('Could not find Chrome page target');
    proc.kill();
    process.exit(1);
  }

  const ws = new WebSocket(pageWsUrl);
  await new Promise(r => ws.onopen = r);

  let id = 1;
  const pending = new Map();
  ws.onmessage = (e) => {
    const msg = JSON.parse(e.data);
    if (msg.method === 'Runtime.consoleAPICalled') {
      const text = msg.params.args.map(a => a.value ?? a.description ?? '').join(' ');
      console.log(`[BROWSER CONSOLE] ${msg.params.type}: ${text}`);
    } else if (msg.method === 'Runtime.exceptionThrown') {
      console.error(`[BROWSER EXCEPTION]`, msg.params.exceptionDetails?.exception?.description || msg.params.exceptionDetails?.text);
    }
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
    }
  };

  const send = (method, params = {}) => new Promise((resolve) => {
    const msgId = id++;
    pending.set(msgId, resolve);
    ws.send(JSON.stringify({ id: msgId, method, params }));
  });

  await send('Page.enable');
  await send('Runtime.enable');

  console.log(`Waiting for page to initialize...`);
  const waitForReady = async (timeoutMs = 15000) => {
    const t0 = Date.now();
    while (Date.now() - t0 < timeoutMs) {
      const res = await send('Runtime.evaluate', {
        expression: `(() => {
          const canvas = document.querySelector('canvas');
          const enter = document.querySelector('.enter--primary') || document.querySelector('.enter');
          return !!(canvas && enter);
        })()`,
        returnByValue: true
      });
      if (res.result?.result?.value) return true;
      await new Promise(r => setTimeout(r, 300));
    }
    return false;
  };

  await waitForReady();
  await new Promise(r => setTimeout(r, 1200));

  const stateMsg = await send('Runtime.evaluate', {
    expression: `(() => ({
      title: document.title,
      hasCanvas: !!document.querySelector('canvas'),
      loaderPresent: !!document.querySelector('.loader'),
      loaderClass: document.querySelector('.loader')?.className,
      introPresent: !!document.querySelector('.intro'),
      ready: window.__portfolioReady,
      chapter: window.__story?.chapter,
      progress: window.__story?.progress
    }))()`,
    returnByValue: true
  });
  console.log('[APP STATE]', JSON.stringify(stateMsg.result?.result?.value));

  if (process.argv.includes('--enter')) {
    console.log('Clicking Enter button...');
    await send('Runtime.evaluate', {
      expression: `(() => {
        const btn = document.querySelector('.enter--primary') || document.querySelector('.enter');
        if (btn) btn.click();
        if (window.__story) {
          window.__story.entered = true;
          window.__story.intro = 1;
        }
      })()`
    });
    await new Promise(r => setTimeout(r, 2000));
  }

  if (process.argv.includes('--scroll')) {
    const p = parseFloat(process.argv[process.argv.indexOf('--scroll') + 1] || '0.15');
    console.log(`Setting scroll to progress ${p}...`);
    await send('Runtime.evaluate', {
      expression: `(() => {
        const max = document.documentElement.scrollHeight - window.innerHeight;
        window.scrollTo({ top: ${p} * max, behavior: 'instant' });
        if (window.__story) {
          window.__story.target = ${p};
          window.__story.progress = ${p};
          window.__story.snapCam = true;
        }
      })()`
    });
    // Wait until story.progress is reasonably close and camera snaps
    for (let waitStep = 0; waitStep < 10; waitStep++) {
      await new Promise(r => setTimeout(r, 300));
      await send('Runtime.evaluate', {
        expression: `(() => {
          if (window.__story) {
            window.__story.target = ${p};
            window.__story.progress = ${p};
            window.__story.snapCam = true;
          }
        })()`
      });
    }
    // Turn snapCam off
    await send('Runtime.evaluate', {
      expression: `(() => {
        if (window.__story) window.__story.snapCam = false;
      })()`
    });
    const storyState = await send('Runtime.evaluate', {
      expression: `(() => ({
        progress: window.__story?.progress,
        target: window.__story?.target,
        scene: window.__story?.scene,
        seq: window.__story?.seq,
        pos: window.__story?.pos,
        camPos: window.__camera ? [window.__camera.position.x, window.__camera.position.y, window.__camera.position.z] : null
      }))()`,
      returnByValue: true
    });
    console.log('[STORY STATE AFTER SCROLL]', JSON.stringify(storyState.result?.result?.value));
  }

  if (SCREENSHOT_PATH) {
    const snap = await send('Page.captureScreenshot', { format: 'png' });
    if (snap.result?.data) {
      const buf = Buffer.from(snap.result.data, 'base64');
      mkdirSync(dirname(SCREENSHOT_PATH), { recursive: true });
      writeFileSync(SCREENSHOT_PATH, buf);
      console.log(`Saved screenshot to ${SCREENSHOT_PATH} (${buf.length} bytes)`);
    } else {
      console.error('Snapshot failed:', snap);
    }
  }

  ws.close();
  proc.kill();
  process.exit(0);
}

run().catch(e => {
  console.error(e);
  process.exit(1);
});
