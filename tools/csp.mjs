// Content-Security-Policy of the main page.
//   node tools/csp.mjs          — check that the CSP in the HTML is current (exit 1 if not)
//   node tools/csp.mjs --write  — rewrite the CSP after editing the inline script
// The inline application script is allowed by its SHA-256 hash, so any edit to it
// requires --write. Only the listed exchange hosts may be contacted.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
export const HTML_FILE = path.join(ROOT, 'crypto_screener_v59_GLOBAL_ARBITRAGE_ENGINE.html');

export const CONNECT_HOSTS = [
  'https://api.binance.com', 'https://fapi.binance.com', 'wss://stream.binance.com:9443', 'wss://fstream.binance.com',
  'https://api.bybit.com', 'wss://stream.bybit.com',
  'https://www.okx.com', 'wss://ws.okx.com:8443',
  'https://api.bitget.com', 'wss://ws.bitget.com',
  'https://api.gateio.ws', 'https://fx-api.gateio.ws', 'https://api.gateeu.com', 'wss://api.gateio.ws', 'wss://fx-ws.gateio.ws',
  'https://api.telegram.org', 'https://discord.com', 'https://discordapp.com',
  'https://krmnaypaitruhqgaxkfw.supabase.co', // вхід в акаунт Okavo
  'http://127.0.0.1:*', 'http://localhost:*',
];

const META_RE = /<meta http-equiv="Content-Security-Policy" content="[^"]*">\n?/;

export function inlineScripts(html) {
  return [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
}

export function buildPolicy(html) {
  const hashes = inlineScripts(html).map((js) => `'sha256-${crypto.createHash('sha256').update(js, 'utf8').digest('base64')}'`);
  return [
    "default-src 'none'",
    `script-src 'self' ${hashes.join(' ')}`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob:",
    "manifest-src 'self'",
    "font-src 'self' data:",
    "media-src 'self' data: blob:",
    `connect-src 'self' ${CONNECT_HOSTS.join(' ')}`,
    "base-uri 'none'",
    "form-action 'none'",
    "object-src 'none'",
  ].join('; ');
}

export function withPolicy(html) {
  const tag = `<meta http-equiv="Content-Security-Policy" content="${buildPolicy(html)}">\n`;
  if (META_RE.test(html)) return html.replace(META_RE, tag);
  const anchor = '<meta charset="UTF-8">\n';
  if (!html.includes(anchor)) throw new Error('charset meta not found');
  return html.replace(anchor, anchor + tag);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  const html = fs.readFileSync(HTML_FILE, 'utf8');
  const next = withPolicy(html);
  if (process.argv.includes('--write')) {
    fs.writeFileSync(HTML_FILE, next);
    console.log('CSP updated');
  } else if (next !== html) {
    console.error('CSP is out of date: run node tools/csp.mjs --write');
    process.exit(1);
  } else {
    console.log('CSP is current');
  }
}
