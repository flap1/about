const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const vm = require('node:vm');

const source = readFileSync(join(__dirname, '../tools/analytics.js'), 'utf8');
function visit(choice, origin = 'https://shoichiseto.com', options = {}) {
  const tags = [];
  const listeners = {};
  const cookies = [];
  const window = { addEventListener(name, callback) { listeners[name] = callback; } };
  let panel;
  let reloads = 0;
  const context = {
    window,
    location: { origin, reload() { reloads++; } },
    localStorage: {
      getItem: () => choice,
      setItem(_, value) {
        if (options.blockWrites) throw new Error('Storage unavailable');
        choice = value;
      }
    },
    document: {
      currentScript: { dataset: { measurement: options.id || 'G-TEST123456' } },
      set cookie(value) { cookies.push(value); },
      documentElement: { lang: 'en' },
      referrer: 'https://example.org/?private=1',
      createElement: () => ({
        dataset: {}, setAttribute() {}, append(...items) { this.items = items; }
      }),
      querySelector(selector) {
        if (selector === '#analytics-choice') return panel;
        if (selector === '.footer-links') return { prepend() {} };
        return { href: origin + '/notes' };
      },
      head: { append: tag => tags.push(tag) },
      body: { append: element => { panel = element; } }
    }
  };
  vm.runInNewContext(source, context);
  vm.runInNewContext(source, context);
  return { tags, window, panel, cookies, reloads: () => reloads, listeners,
    setChoice(value) { choice = value; } };
}

test('no Google requests before consent, after decline, or on a preview', () => {
  const page = visit(null);
  assert.equal(page.tags.length, 0);
  page.panel.items[1].onclick();
  assert.equal(page.tags.length, 0);
  assert.equal(visit('no').tags.length, 0);
  assert.equal(visit('yes', 'http://localhost').tags.length, 0);
  assert.equal(visit('yes', 'https://preview.pages.dev').tags.length, 0);
  assert.equal(visit('yes', undefined, { id: 'G-invalid&foo' }).tags.length, 0);
  assert.equal(visit('invalid').panel.hidden, false);
});

test('opt-in configures one tag and revocation stops it', () => {
  const page = visit(null);
  page.panel.items[2].onclick();
  page.panel.items[2].onclick();
  assert.equal(page.tags.length, 1);
  const configs = page.window.dataLayer.filter(args => args[0] === 'config');
  assert.equal(configs.length, 1);
  assert.equal(configs[0][2].page_location, 'https://shoichiseto.com/notes');
  assert.equal(configs[0][2].allow_google_signals, false);
  assert.equal(configs[0][2].allow_ad_personalization_signals, false);
  assert.equal(configs[0][2].page_referrer, 'https://example.org/');
  page.panel.items[1].onclick();
  assert.equal(page.window['ga-disable-G-TEST123456'], true);
  assert.equal(page.reloads(), 1);
  assert.deepEqual(page.cookies.map(x => x.split('=')[0]), ['_ga', '_ga', '_ga_TEST123456', '_ga_TEST123456']);
  assert.ok(page.cookies.every(x => x.includes('Max-Age=0')));
  assert.equal(visit('yes').tags.length, 1);
});

test('revocation also applies in another tab and a restored page', () => {
  const page = visit('yes');
  page.setChoice('no');
  page.listeners.storage({ key: 'unrelated' });
  assert.equal(page.reloads(), 0);
  page.listeners.storage({ key: 'seto-analytics-v1' });
  assert.equal(page.reloads(), 1);
  const restored = visit('yes');
  restored.setChoice(null);
  restored.listeners.pageshow({ persisted: true });
  assert.equal(restored.reloads(), 1);
});

test('blocked storage prevents activation and cannot block withdrawal', () => {
  const fresh = visit(null, undefined, { blockWrites: true });
  fresh.panel.items[2].onclick();
  assert.equal(fresh.tags.length, 0);
  const existing = visit('yes', undefined, { blockWrites: true });
  existing.panel.items[1].onclick();
  assert.equal(existing.window['ga-disable-G-TEST123456'], true);
  assert.equal(existing.reloads(), 0);
});
