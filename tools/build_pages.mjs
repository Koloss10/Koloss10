// Збирає онлайн-версію Okavo Bridge для GitHub Pages у теку _site: лише сторінку та її файли.
// Сервер (server.mjs), .env, стан бота й тести сюди не потрапляють.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { buildPolicy, HTML_FILE } from './csp.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const PAGE_FILES = Object.freeze([
  'manifest.webmanifest', 'icon.svg', 'icon-192.png', 'icon-512.png', 'app/okavo-auth.js', 'app/okavo-carry.js', 'app/okavo-fonts.js', 'app/okavo-look.js',
  'vendor/react.production.min.js', 'vendor/react-dom.production.min.js', 'vendor/chart.umd.js', 'vendor/supabase.js',
  'vendor/LICENSE-react.txt', 'vendor/LICENSE-react-dom.txt', 'vendor/LICENSE-chart.js.md', 'vendor/LICENSE-supabase-js.txt', 'vendor/LICENSE-fonts.txt',
]);

export function buildPages(out = path.join(ROOT, '_site')) {
  const html = fs.readFileSync(HTML_FILE, 'utf8');
  if (!html.includes(`content="${buildPolicy(html)}"`)) throw new Error('CSP is out of date: run node tools/csp.mjs --write');
  fs.rmSync(out, { recursive: true, force: true });
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, 'index.html'), html);
  for (const f of PAGE_FILES) {
    fs.mkdirSync(path.dirname(path.join(out, f)), { recursive: true });
    fs.copyFileSync(path.join(ROOT, f), path.join(out, f));
  }
  fs.writeFileSync(path.join(out, '.nojekyll'), '');
  return out;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) console.log('built ' + buildPages(process.argv[2]));
