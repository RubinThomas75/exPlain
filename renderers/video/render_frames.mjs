import { spawn } from 'node:child_process';
import { writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const [chrome, stage, frameCount, fps] = process.argv.slice(2);
const folder = dirname(stage);
const browser = spawn(chrome, [
  '--headless', '--no-first-run', '--disable-background-networking',
  '--hide-scrollbars', '--disable-gpu', '--disable-lcd-text', '--force-device-scale-factor=1', '--remote-debugging-pipe',
  `--user-data-dir=${join(folder, 'chrome')}`,
], { stdio: ['ignore', 'ignore', 'inherit', 'pipe', 'pipe'] });

const pending = new Map();
let nextId = 0;
let input = '';
let failure;
function fail(error) {
  failure = error;
  for (const { reject } of pending.values()) reject(error);
  pending.clear();
}
browser.on('error', fail);
browser.on('exit', (code, signal) => fail(new Error(`Chrome exited (${code ?? signal})`)));
browser.stdio[3].on('error', fail);
browser.stdio[4].setEncoding('utf8');
browser.stdio[4].on('data', chunk => {
  input += chunk;
  let separator;
  while ((separator = input.indexOf('\0')) !== -1) {
    const message = JSON.parse(input.slice(0, separator));
    input = input.slice(separator + 1);
    const response = pending.get(message.id);
    if (!response) continue;
    pending.delete(message.id);
    if (message.error) response.reject(new Error(message.error.message));
    else response.resolve(message.result);
  }
});

function send(method, params = {}, sessionId) {
  return new Promise((resolve, reject) => {
    if (failure) return reject(failure);
    const id = ++nextId;
    const timeout = setTimeout(() => {
      pending.delete(id);
      reject(new Error(`Chrome timed out during ${method}`));
    }, 15000);
    pending.set(id, {
      resolve: value => { clearTimeout(timeout); resolve(value); },
      reject: error => { clearTimeout(timeout); reject(error); },
    });
    browser.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + '\0');
  });
}

try {
  const { targetId } = await send('Target.createTarget', {url: 'about:blank'});
  const { sessionId } = await send('Target.attachToTarget', {targetId, flatten: true});
  const page = (method, params) => send(method, params, sessionId);
  await page('Emulation.setDeviceMetricsOverride', {
    width: 1280, height: 720, deviceScaleFactor: 1, mobile: false,
  });
  const navigation = await page('Page.navigate', {url: pathToFileURL(stage).href});
  if (navigation.errorText) throw new Error(navigation.errorText);

  async function evaluate(expression) {
    const reply = await page('Runtime.evaluate', {expression, awaitPromise: true, returnByValue: true});
    if (reply.exceptionDetails) throw new Error(reply.exceptionDetails.exception?.description ?? reply.exceptionDetails.text);
    return reply.result.value;
  }

  for (let attempt = 0; attempt < 100; attempt++) {
    if (await evaluate('typeof window.__seek === "function"')) break;
    if (attempt === 99) throw new Error('The explanation stage did not load.');
    await new Promise(resolve => setTimeout(resolve, 25));
  }
  await evaluate('document.fonts.ready.then(() => true)');

  async function capture(seconds) {
    await evaluate(`window.__seek(${seconds}); new Promise(resolve =>
      requestAnimationFrame(() => requestAnimationFrame(() => resolve(true))));`);
    const { data } = await page('Page.captureScreenshot', {format: 'png'});
    return data;
  }

  // Warm the same browser paint path used during ordinary seeks.
  await capture(1.5);
  const first = await capture(0);
  const later = await capture(1.5);
  const rewind = await capture(0);
  if (first !== rewind) throw new Error('Rewinding the scene changed the first frame.');
  let hasMotion = first !== later;

  for (let i = 0; i < Number(frameCount); i++) {
    const data = i === 0 ? first : await capture(i / Number(fps));
    hasMotion ||= data !== first;
    await writeFile(join(folder, `frame-${String(i).padStart(6, '0')}.png`), data, 'base64');
  }
  if (!hasMotion) throw new Error('Rendering the timeline did not change the scene.');
} finally {
  if (!failure) await send('Browser.close').catch(() => browser.kill());
}
