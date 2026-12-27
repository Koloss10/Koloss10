// Ярлики Okavo для Windows (windows/): файли на місці, значки справжні .ico, скрипт у UTF-8 з BOM
// (Windows PowerShell 5.1 інакше псує кирилицю), адреси Pilot і Scope правильні.
import fs from 'node:fs';
let n = 0; const fails = []; const ok = (c, m) => { n++; if (!c) fails.push(m); };
const ps = fs.readFileSync('windows/create-shortcuts.ps1');
const bat = fs.readFileSync('windows/create-shortcuts.bat', 'latin1');
const txt = ps.toString('utf8');
ok(ps[0] === 0xef && ps[1] === 0xbb && ps[2] === 0xbf, 'PowerShell script is UTF-8 with BOM');
ok(!/[^\r]\n/.test(txt.slice(3)), 'PowerShell script uses Windows line endings');
ok(/^[\x00-\x7f]*$/.test(bat) && bat.includes('\r\n'), 'launcher .bat is plain ASCII with CRLF');
ok(bat.includes('-ExecutionPolicy Bypass -File "%~dp0create-shortcuts.ps1"'), 'launcher runs the script next to it');
for (const name of ['okavo-pilot', 'okavo-scope', 'okavo-bridge']) {
  const ico = fs.readFileSync(`windows/${name}.ico`);
  ok(ico.readUInt16LE(0) === 0 && ico.readUInt16LE(2) === 1 && ico.readUInt16LE(4) >= 5, `${name}.ico is a multi-size icon`);
  ok(txt.includes(`'${name}.ico'`), `script uses ${name}.ico`);
}
ok(txt.includes("Url = 'https://koloss10.github.io/Orbix/'") && txt.includes("Url = 'https://koloss10.github.io/cryptoscreener/'"), 'Pilot and Scope addresses');
ok(txt.includes("'Okavo Pilot'") && txt.includes("'Okavo Scope'") && txt.includes("'Okavo Bridge'"), 'three shortcuts by product name');
ok(txt.includes('"--app=$($app.Url)"') && /msedge\.exe', 'chrome\.exe/.test(txt), 'web apps open in their own window via Edge or Chrome');
ok(txt.includes("Join-Path $bridgeDir 'start.bat'") && txt.includes('throw "Не знайдено start.bat'), 'Bridge shortcut starts start.bat and checks it exists');
ok(!/Invoke-WebRequest|Start-BitsTransfer|DownloadString|Set-ExecutionPolicy|HKLM:\\\\SOFTWARE\\\\Policies|Remove-Item/.test(txt), 'script downloads nothing and changes no system settings');
if (fails.length) { console.log(fails.map((f) => 'FAIL ' + f).join('\n')); process.exit(1); }
console.log(`windows shortcuts: ${n} checks PASS`);
