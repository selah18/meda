# Website source-code visibility and security

This project is a static website intended for GitHub Pages / static hosting. Browsers must download the HTML, CSS, JavaScript, and public JSON data to render the app. Consequently, anyone can inspect the source, use Developer Tools, or retrieve the deployed assets. **There is no reliable way to make client-side code invisible on a static website.**

This update preserves the static deployment architecture. It does not add obfuscation that would falsely imply the code is secret. If source-code confidentiality is a requirement:

1. Move private business logic and sensitive data to a server-side API / Cloudflare Worker.
2. Keep API secrets in server-side environment variables (never in `index.html`, JavaScript, or public JSON).
3. Return only the data the user is authorized to see.
4. Apply authentication, authorization, rate limits, and server-side validation.
5. Minify production JavaScript/CSS if desired to reduce readability, but understand that minification is not security and the code remains recoverable.

The existing `worker.js` is only an API shim/starter and is not a complete protected backend. The current static app should contain no private credentials.
