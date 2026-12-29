// 새 측정 주가 끝났으면 매운 라면 질문 하나를 읽어 data/weeks/<주>.json 에 남긴다. 호출은 많아야 두 번이다.
import { writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { client, slim } from './genrank.mjs';
const at = (p) => new URL(`../data/${p}`, import.meta.url);
const note = (o) => writeFile(at('status.json'), JSON.stringify(o) + '\n');
try {
  const get = client({ key: process.env.GENRANK_API_KEY });
  const { runs } = await get('/runs', { scope: 'national', weeks: 2 });
  const busy = new Set(runs.filter((r) => r.status === 'running').map((r) => r.week_start));
  const week = runs.filter((r) => r.status === 'completed' && r.scope === 'national' && (!r.language || r.language === 'ko') && !busy.has(r.week_start)).map((r) => r.week_start).sort().at(-1);
  if (!week) throw Object.assign(new Error('끝난 측정 주가 없습니다'), { code: 'NO_WEEK' });
  if (!existsSync(at(`weeks/${week}.json`))) {
    const s = slim(await get('/questions/food-instant-best-spicy-ramen/results', { week }));
    if (s.week !== week || s.answers.length < 4) throw Object.assign(new Error(`${week} 답이 ${s.answers.length}개뿐입니다`), { code: 'PARTIAL' });
    await writeFile(at(`weeks/${week}.json`), JSON.stringify(s, null, 1) + '\n');
  }
  await note({ ok: true });
  console.log('끝:', week);
} catch (e) { await note({ ok: false }); console.error('자료를 받지 못했습니다:', e.code || '', e.message); process.exitCode = 1; }
