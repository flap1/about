import assert from 'node:assert/strict';
import test from 'node:test';
import redirect from './redirect.mjs';

for (const host of ['flap1.com', 'www.flap1.com', 'www.shoichiseto.com']) {
  test(host + ' preserves paths and repeated query parameters', () => {
    for (const tail of ['/', '/work?a=1&a=2&utm_source=foo%20bar', '//example.org/a%2Fb']) {
      const res = redirect.fetch(new Request('https://' + host + tail));
      assert.equal(res.status, 301);
      assert.equal(res.headers.get('Location'), 'https://shoichiseto.com' + tail);
    }
  });
}

test('the canonical site and unrelated hosts cannot redirect', () => {
  for (const host of ['shoichiseto.com', 'other.flap1.com', 'flap1.com.example.org']) {
    assert.equal(redirect.fetch(new Request('https://' + host)).status, 404);
  }
});
