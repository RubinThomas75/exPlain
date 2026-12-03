import { spawn } from 'node:child_process';

export function openChrome(chrome, profile) {
  const browser = spawn(chrome, [
    '--headless', '--no-first-run', '--disable-background-networking',
    '--hide-scrollbars', '--disable-gpu', '--disable-lcd-text', '--force-device-scale-factor=1', '--remote-debugging-pipe',
    `--user-data-dir=${profile}`,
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
  browser.stdio[4].on('error', fail);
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
  return {
    send,
    async close() {
      if (!failure) await send('Browser.close').catch(() => browser.kill());
    },
  };
}
