import { test } from 'node:test'; import assert from 'node:assert/strict'; import { slim, client } from '../scripts/genrank.mjs';
const body = { week_start: '2027-01-03', responses: [
  { model_id: 'serpapi/naver-ai-overview', response_text: '열라면은 **신라면보다** 더 매운 느낌이에요', entities: [{ name: '열라면', slug: '열라면', role: 'answer' }, { name: '농심', slug: '농심', role: 'mention' }] },
  { model_id: 'openai/x', response_text: '', entities: [] } ] };
test('원문은 남기지 않고 추천한 이름만 남긴다', () => { const s = slim(body); assert.deepEqual(s, { week: '2027-01-03', answers: [{ ai: '네이버 AI 브리핑', yeul: true, names: [{ name: '열라면', slug: '열라면' }] }] }); });
test('키가 없으면 멈춘다', () => assert.throws(() => client({}), { code: 'NO_KEY' }));
test('하루 몫을 다 쓰면 다시 부르지 않는다', async () => { let n = 0; const get = client({ key: 'k', sleep: async () => {}, fetchImpl: async () => { n++; return new Response('{"code":"QUOTA_EXCEEDED"}', { status: 429 }); } }); await assert.rejects(get('/runs'), { code: 'QUOTA_EXCEEDED' }); assert.equal(n, 1); });
test('잠깐 막히면 다시 부른다', async () => { let n = 0; const get = client({ key: 'k', sleep: async () => {}, fetchImpl: async () => (++n < 2 ? new Response('{}', { status: 503 }) : new Response('{"ok":1}')) }); assert.deepEqual(await get('/runs'), { ok: 1 }); });
