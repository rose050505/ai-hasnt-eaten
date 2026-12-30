// 크롬으로 페이지를 한 번 그려 내용이 첫 HTML 에 들어가게 하고, 페이지마다 공유 그림을 찍는다. build.py 다음에 돌린다.
import { readFile, writeFile, mkdtemp, stat, rm } from 'node:fs/promises';
import { execFile } from 'node:child_process'; import { promisify } from 'node:util';
import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { fileURLToPath } from 'node:url';
const run = promisify(execFile), dist = fileURLToPath(new URL('../dist/', import.meta.url)), tmp = await mkdtemp(join(tmpdir(), 'ramen-'));
const chrome = (k, ...a) => run(process.env.CHROME || 'google-chrome', ['--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', `--user-data-dir=${join(tmp, 'p' + k)}`, '--virtual-time-budget=6000', ...a], { timeout: 60000, maxBuffer: 1e8 });
const items = JSON.parse(await readFile(join(dist, 'items.json'), 'utf8')), shin = items.find((i) => i.id === 'shin').mg;
const bag = (r, css) => `<div class="b" style="background:${r.c};color:${r.t};${css}"><b>${r.name}</b><svg viewBox="0 0 120 74"><ellipse cx="60" cy="24" rx="56" ry="18" fill="#1b1512"/><ellipse cx="60" cy="23" rx="49" ry="14" fill="${r.soup}"/><g fill="none" stroke="#ffe08a" stroke-width="4" stroke-linecap="round"><path d="M22 24q9-9 18 0t18 0t18 0t20 0"/><path d="M30 30q8-7 16 0t16 0t16 0t14-1"/></g><path d="M4 26q4 46 40 46h32q36 0 40-46q-14 17-56 17t-56-17z" fill="#1b1512"/><path d="M74 12l34-12M80 15l36-9" stroke="#caa06a" stroke-width="4"/></svg></div>`;
const zig = [...Array(21)].map((_, i) => `${i * 5}% ${i % 2 ? 0 : 3}%`).join(',') + ',' + [...Array(21)].map((_, i) => `${100 - i * 5}% ${i % 2 ? 100 : 97}%`).join(',');
const card = (body) => `<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=IBM+Plex+Sans+KR:wght@600&display=block"><style>*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;overflow:hidden;background:#ffd21f;color:#1b1512;font:600 32px/1.4 "IBM Plex Sans KR","Noto Sans CJK KR",sans-serif;position:relative}.b{position:absolute;width:350px;height:450px;padding:42px 24px 34px;clip-path:polygon(${zig});display:flex;flex-direction:column;justify-content:space-between}.b b,h1{font:400 58px/1.1 "Black Han Sans","Noto Sans CJK KR",sans-serif;word-break:keep-all}.b svg{width:80%;align-self:center}h1{position:absolute;font-size:78px;left:490px;right:44px;top:86px}p{position:absolute;left:494px;right:44px}</style>${body}`;
const N = JSON.parse(await readFile(join(dist, 'n.json'), 'utf8'));
const by = (id) => items.find((i) => i.id === id);
const cards = Object.fromEntries(items.map((r) => [r.id, card(`${bag(r, 'left:80px;top:90px')}<h1>${r.name},<br>진짜 매울까?</h1><p style="top:336px">한 봉지 매운 성분 ${r.mg.toFixed(1)}mg<br>신라면은 ${shin.toFixed(1)}mg<br>${r.n ? `AI 답 ${N}개 중 ${r.n}개가 권했어` : 'AI는 한 번도 안 권했어'}</p><p style="top:532px;font-size:25px">AI는 안 먹어 봤다 · 출처: GenRank.com, 한국소비자원</p>`)]));
cards.home = cards.my = card(`${bag(by('shin'), 'left:50px;top:90px;transform:rotate(-5deg)')}${bag(by('carbo'), 'left:300px;top:105px;transform:rotate(5deg)')}<h1 style="left:710px;top:110px;font-size:82px">AI는<br>안 먹어<br>봤다</h1><p style="left:712px;top:412px">너한텐 몇 봉지만큼<br>매울까?</p><p style="left:712px;top:532px;font-size:25px">출처: GenRank.com</p>`);
const pages = ['', ...items.map((i) => i.id), 'my'];
const shots = Object.keys(cards);
const jobs = [
  ...pages.map((p) => async (k) => { const f = join(dist, p, 'index.html'); const { stdout } = await chrome(k, '--dump-dom', 'file://' + f); if (!/AI 답 \d+개/.test(stdout) || !stdout.includes('</html>')) throw new Error('덜 그려짐: ' + p); await writeFile(f, stdout.replace(/(<link rel="stylesheet" )media="all"/, '$1media="print"')); }),
  ...shots.map((id) => async (k) => { const h = join(tmp, id + '.html'), o = join(dist, 'og', id + '.png'); await writeFile(h, cards[id]); await chrome(k, '--window-size=1200,630', `--screenshot=${o}`, 'file://' + h); if ((await stat(o)).size < 15000) throw new Error('빈 그림: ' + id); }),
];
let n = 0; await Promise.all([0, 1, 2, 3].map(async (k) => { while (n < jobs.length) await jobs[n++](k); }));
console.log(`페이지 ${pages.length}개, 공유 그림 ${shots.length}장`);
await Promise.all(['items.json', 'n.json'].map((f) => rm(join(dist, f))));
