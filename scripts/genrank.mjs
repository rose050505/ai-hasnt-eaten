// GenRank.com API v2 읽기. 키는 환경변수에서만 읽고 어디에도 적지 않는다.
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const SERVICE = [[/^openai\//, 'ChatGPT'], [/^anthropic\//, 'Claude'], [/^google\//, 'Gemini'], [/google-ai/, '구글 AI 개요'], [/naver-ai-(?:b|overview)/, '네이버 AI 브리핑'], [/naver-ai-(?:m|t)/, '네이버 AI탭']];
export const service = (id) => SERVICE.find(([re]) => re.test(id))?.[1] || id;

export function client({ key, base = 'https://www.genrank.com/api/v2', fetchImpl = fetch, sleep = wait } = {}) {
  if (!key) throw Object.assign(new Error('GENRANK_API_KEY 가 없습니다'), { code: 'NO_KEY' });
  return async function get(path, params = {}) {
    const url = new URL(base + path);
    for (const [k, v] of Object.entries({ language: 'ko', ...params })) url.searchParams.set(k, v);
    for (let n = 1; ; n++) {
      let res;
      try { res = await fetchImpl(url, { headers: { Authorization: `Bearer ${key}` }, signal: AbortSignal.timeout(20000) }); }
      catch { if (n >= 3) throw Object.assign(new Error('응답이 없습니다'), { code: 'NETWORK' }); await sleep(2000 * n); continue; }
      if (res.ok) return res.json();
      const err = await res.json().catch(() => ({}));
      const again = (res.status === 429 && err.code !== 'QUOTA_EXCEEDED') || res.status === 503;
      if (!again || n >= 4) throw Object.assign(new Error(err.error || `HTTP ${res.status}`), { code: err.code || String(res.status) });
      await sleep(Math.min(90, Number(res.headers.get('retry-after')) || 5 * n) * 1000);
    }
  };
}

// 먹는 사람이 평소 얼마나 맵게 먹는지 되물은 답인가
const ASK = /평소[^\n]{0,12}맵기/;
const CLAIM = '신라면보다 더 매운 느낌';
/** 답 원문은 남기지 않는다. 어느 AI가 어떤 라면 이름을 불렀는지와 열라면 문장이 있었는지만 남긴다. */
export const slim = (b) => ({
  week: b.week_start,
  answers: b.responses.filter((r) => r.response_text).map((r) => ({
    ai: service(r.model_id),
    ...(service(r.model_id) === '네이버 AI 브리핑' ? { yeul: r.response_text.replace(/[*`]/g, '').includes(CLAIM) } : {}),
    ...(ASK.test(r.response_text) ? { ask: true } : {}),
    names: (r.entities || []).filter((e) => !e.role || e.role === 'answer').map((e) => ({ name: e.name, slug: e.slug })),
  })),
});
