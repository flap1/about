// Attach only to the three legacy hostnames after DNS migration.
const aliases = new Set(['flap1.com', 'www.flap1.com', 'www.shoichiseto.com']);

export default {
  fetch(request) {
    const url = new URL(request.url);
    if (!aliases.has(url.hostname)) return new Response('Not found', { status: 404 });
    url.protocol = 'https:';
    url.hostname = 'shoichiseto.com';
    url.port = '';
    return new Response(null, {
      status: 301,
      headers: {
        Location: url.href,
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains; preload',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'X-Content-Type-Options': 'nosniff'
      }
    });
  }
};
