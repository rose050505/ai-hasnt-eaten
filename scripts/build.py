# 매운 라면 앱의 페이지를 만든다: python3 scripts/build.py (SITE_URL 이 있으면 절대 주소와 사이트맵도 넣는다)
# AI 인용은 사람이 고른 것이다. 저장소에는 답 원문이 없으니, 원문과 맞는지는 원문이 있는 곳에서 QUOTES 로 확인한다.
import json,glob,re,os,collections,shutil
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A=[];W=[];per=[];asked=0;AIS=set();ASK=set();SL=collections.defaultdict(collections.Counter);yeul=0
for f in sorted(glob.glob('data/weeks/*.json')):
    d=json.load(open(f)); W.append(d['week']); per.append(len(d['answers']))
    for a in d['answers']:
        A.append((d['week'],[e['name'] for e in a['names']])); yeul+=a.get('yeul',False); asked+=a.get('ask',False); AIS.add(a['ai']); a.get('ask') and ASK.add(a['ai'])
        for e in a['names']: SL[e['name']][e['slug']]+=1
assert W and len(set(W))==len(W) and all(per)
day=lambda w:f'{int(w[5:7])}월 {int(w[8:])}일'
QUOTES=[]
def q(week,model,s,who):
    parts=[('',s)] if isinstance(s,str) else s
    for _,t in parts: QUOTES.append((week,model,t))
    return dict(quote=s if isinstance(s,str) else '',parts=[] if isinstance(s,str) else s,who=f'{who}, {day(week)} 측정 주')
# id, 이름, 이름 찾는 꼴, 뺄 꼴, 한 봉지 캡사이신류 mg, 볶음면, 색 셋, AI 말
# mg: 한국소비자원 보도자료 9쪽 표 (2026-11-10). 봉지라면만 쟀으니 큰사발 · 극한체험 같은 다른 제품은 뺀다
I=[('jin','진라면 매운맛','진라면',None,2.7,0,'#f08a24','#1b1512','#d9480f',q('2026-12-20','serpapi/google','부담 없이 즐기기 좋은 매운맛','구글 AI 개요')),
('toomba','신라면 툼바','툼바',None,3.0,1,'#f3c9a5','#5b1210','#f0a070',q('2026-12-27','google/','부드럽게 매콤한 맛','Gemini')),
('shin','신라면',r'신라면$',None,3.2,0,'#d7141a','#fff','#d9300f',q('2026-12-27','anthropic','매운맛이 처음이거나 적당히 원하는 경우','Claude')),
('yeul','열라면','열라면','마열',3.2,0,'#b3261a','#ffe08a','#d9300f',q('2026-12-27','serpapi/naver-ai-overv','신라면보다 더 매운 느낌','네이버 AI 브리핑')),
('chamkkae','참깨라면 볶음면','참깨',None,3.4,1,'#e9b949','#1b1512','#c96a20',None),
('1963','삼양1963','1963',None,3.9,0,'#f7efe0','#b3261a','#d9640f',None),
('samyang','삼양라면 매운맛','삼양라면','1963',4.3,0,'#ee5a24','#fff','#cf2a0c',q('2026-12-20','anthropic','매운맛이 과하지 않으면서 감칠맛이 있어 입문용으로 무난합니다','Claude')),
('carbo','까르보불닭','까르보','볶음탕',5.1,1,'#f59cb8','#3b0f1e','#f3a184',q('2026-12-27','openai','맵찔이면 까르보불닭','ChatGPT')),
('shin-dry','신라면 볶음면','신라면 볶음면',None,5.4,1,'#a3151b','#ffd21f','#c22a10',q('2026-12-20','anthropic','불닭볶음면 다음으로 높은 매운맛 수치','Claude')),
('red','신라면 더 레드','신라면 더 ?레드','큰사발',8.7,0,'#7d0b10','#fff','#b81408',q('2026-12-06','anthropic','국물 라면 중 매운맛 상위권','Claude')),
('buldak','불닭볶음면','불닭','까르보|핵|로제|3배|2배',9.5,1,'#26211f','#ff5a36','#a30f06',q('2026-12-27','anthropic','확실히 매운 맛을 원하는 경우: 불닭볶음면이 가장 무난한 선택','Claude')),
('teumsae','틈새라면 빨계떡','틈새','극한',10.0,0,'#e3170a','#ffd21f','#b30d05',q('2026-12-27','openai','진짜 맵게 도전','ChatGPT'))]
hit=lambda p,no,n: re.search(p,n) and not(no and re.search(no,n))
def weeks(f): return [sum(any(f(n) for n in a) for w,a in A if w==k) for k in W]
items=[]
for i,n,p,no,m,d,c,t,s,k in I:
    w=weeks(lambda x:hit(p,no,x)); sl=sum((SL[x] for x in SL if hit(p,no,x)),collections.Counter()); items.append(dict(id=i,name=n,n=sum(w),w=w,mg=m,dry=d,c=c,t=t,soup=s,slug=sl.most_common(1)[0][0] if sl else None,**(k or {})))
# 시험표에 없는 라면: 회사 이름만 떼고 모은다
norm=lambda n: re.sub(r'^(농심|오뚜기|팔도|삼양식품|삼양|아름|하림|GS25) ','',n)
rest=collections.OrderedDict()
for w,a in A:
    for n in a:
        if '볶음탕' not in n and not any(hit(p,no,n) for _,_,p,no,*_ in I): rest.setdefault(norm(n),None)
others=[dict(name=n,n=sum(w),w=w,new=len(W)>1 and not any(w[:-1])) for n in rest for w in [weeks(lambda x:norm(x)==n and not any(hit(p,no,x) for _,_,p,no,*_ in I))]]
others.sort(key=lambda o:(-o['new'],-o['n'],o['name']))
mg={i['id']:i['mg'] for i in items}; x=lambda a,b:f'{mg[a]/mg[b]:.1f}'
# 문제 16개. 모두 AI가 실제로 한 말에서 나왔다. trap: 그 말만 믿으면 고르게 되는 쪽 ('=' 는 똑같다), None 이면 AI 말이 맞은 것. lv: 1 쉬움 ~ 3 아슬아슬
g6='serpapi/google'; go='구글 AI 개요'; nv='serpapi/naver-ai-overv'; no='네이버 AI 브리핑'
# SOFT: AI가 두 라면의 맵기를 직접 견준 말은 아닌 것. 「속았다」고 하지 않는다
SOFT={('yeul','red'),('shin','carbo'),('toomba','carbo'),('shin','samyang')}
duels=[dict(pair=a,trap=t,lv=l,say=s,soft=tuple(a) in SOFT,**q(*k)) for a,t,l,s,k in [
(['red','shin'],None,1,f"AI 말대로 더 레드야. 스프 1kg끼리는 1.8배, 한 봉지로는 {x('red','shin')}배나 돼.",('2026-12-13','anthropic','신라면 더레드: 일반 신라면보다 훨씬 맵습니다','Claude')),
(['yeul','buldak'],None,1,f"AI 말대로야. 확실히 매운 쪽으로는 불닭을 권했는데, 정말 열라면의 {x('buldak','yeul')}배야.",('2026-12-27','anthropic','매운맛이 처음이거나 적당히 원하는 경우: 신라면이나 열라면이 무난합니다','Claude')),
(['carbo','buldak'],None,1,f"불닭이 까르보불닭의 {x('buldak','carbo')}배야. 크림 넣은 쪽이 정말 덜 매워.",('2026-12-27','openai','크리미하고 덜 맵게: 까르보불닭','ChatGPT')),
(['yeul','red'],'=',1,f"AI는 둘을 나란히 불렀는데, 더 레드가 {x('red','yeul')}배야.",('2026-12-20','anthropic','확실히 맵게 먹고 싶으면: 신라면 더 레드, 열라면, 틈새라면 빨계떡','Claude')),
(['samyang','buldak'],'samyang',2,f"한 봉지로 재면 불닭이 {x('buldak','samyang')}배야. AI는 스프 1kg에 든 양으로 줄을 세워서 순서가 뒤집혔어.",('2026-12-27','anthropic','삼양라면 매운맛(305mg/kg)과 불닭볶음면(285mg/kg)이 각각 3위와 4위','Claude')),
(['shin-dry','buldak'],None,2,f"볶음면 가운데 둘째가 맞아. 그래도 불닭이 {x('buldak','shin-dry')}배나 돼.",('2026-12-20','anthropic','농심 신라면 볶음면: 불닭볶음면 다음으로 높은 매운맛 수치','Claude')),
(['shin','carbo'],'shin',2,f"까르보불닭에 매운 성분이 {x('carbo','shin')}배 들었어. 불닭보다는 순해도 신라면보다는 세.",('2026-12-27','openai','맵찔이면 까르보불닭','ChatGPT')),
(['toomba','carbo'],'=',2,f"AI는 둘 다 순하다고 묶었는데, 까르보불닭이 툼바의 {x('carbo','toomba')}배야.",('2026-12-20','google/','매운 걸 잘 못 드신다면 까르보 불닭이나 신라면 툼바 계열로 부드럽게 시작하기 좋습니다','Gemini')),
(['yeul','carbo'],'yeul',2,f"소비자원 단계는 스프 1kg으로 나눈 거야. 볶음면은 스프가 많아서, 한 봉지로 재면 거꾸로 까르보불닭이 {x('carbo','yeul')}배야.",('2026-12-20',g6,[('열라면','3단계 (232mg/kg)'),('까르보불닭','2단계 (169mg/kg)')],go+'가 옮긴 소비자원 단계')),
(['shin','samyang'],'=',3,f"AI는 둘 다 처음 먹기 좋다고 묶었는데, 삼양라면 매운맛이 {x('samyang','shin')}배야.",('2026-12-20','anthropic','처음 도전하거나 덜 자극적인 맛을 원하면: 신라면이나 삼양라면 매운맛','Claude')),
(['red','teumsae'],None,3,f"AI가 옮긴 순서가 맞아. 스프 1kg끼리는 1.4배인데, 한 봉지로는 {x('teumsae','red')}배로 확 좁혀져.",('2026-12-20',g6,[('틈새라면 빨계떡','4단계 (650mg/kg)'),('신라면 더 레드','4단계 (453mg/kg)')],go+'가 옮긴 소비자원 단계')),
(['red','buldak'],'red',3,f"스프 1kg으로는 더 레드가 훨씬 높아. 그런데 볶음면은 스프가 많아서, 한 봉지에는 불닭이 {x('buldak','red')}배 들었어.",('2026-12-20',g6,[('신라면 더 레드','4단계 (453mg/kg)'),('불닭볶음면','4단계 (285mg/kg)')],go+'가 옮긴 소비자원 단계')),
(['buldak','teumsae'],'buldak',3,"스코빌 값으로는 불닭이 높은데, 소비자원이 한 봉지를 재 보니 아슬아슬하게 틈새라면이야.",('2026-12-27',nv,[('불닭볶음면','약 10,000 SHU 내외'),('틈새라면','9,416 SHU 내외')],no)),
(['yeul','shin'],'yeul',3,f"둘 다 {mg['shin']}mg이야. 네이버 AI는 {len(W)}주 가운데 {yeul}주나 이렇게 말했어.",('2026-12-27',nv,'신라면보다 더 매운 느낌',no+'의 열라면 이야기')),
(['toomba','shin'],None,3,f"AI 말대로 툼바가 순해. 그런데 신라면 {mg['shin']}mg, 툼바 {mg['toomba']}mg이라 거의 비슷해.",('2026-12-27','google/','자극적이지 않으면서도 부드럽게 매콤한 맛','Gemini의 신라면 툼바 이야기')),
(['jin','toomba'],None,3,f"툼바가 아주 조금 더 많아. 진라면은 12개 가운데 제일 순해.",('2026-12-20',g6,'부담 없이 즐기기 좋은 매운맛',go+'의 진라면 이야기'))]]
assert len(duels)==16 and all(d['trap'] in (None,'=',*d['pair']) for d in duels)
# 매운 성분을 볼 때 틀리면 안 되는 관계: 말만 믿으면 틀리는 문제는 정말 틀려야 한다
for d in duels:
    a,c=d['pair']; top='=' if mg[a]==mg[c] else max(d['pair'],key=mg.get); assert d['trap']!=top,d
assert mg['shin']==mg['yeul'] and all(p in mg for d in duels for p in d['pair']) and len(mg)==12
diff=[dict(id=i['id'],name=i['name'],a=i['w'][-2],b=i['w'][-1]) for i in items if len(W)>1 and i['w'][-1]!=i['w'][-2]]; diff.sort(key=lambda o:(-abs(o['b']-o['a']),o['name']))
D=dict(asked=asked,ais=len(AIS),askers=sorted(ASK),diff=diff,items=items,duels=duels,others=others,N=len(A),per=per,late=not json.load(open('data/status.json'))['ok'],weeks=[day(w) for w in W],first=W[0],last=W[-1],me='shin',gen='https://www.genrank.com/ko-kr/q/food-instant-best-spicy-ramen',kca='https://www.korea.kr/briefing/pressReleaseView.do?newsId=156788558')
T=open('template.html').read(); assert T.count('/*DATA*/')==1 and T.count('<!--HEAD-->')==1
SITE=os.environ.get('SITE_URL','').rstrip('/'); SITE+='/' if SITE else ''
esc=lambda s:s.replace('&','&amp;').replace('"','&quot;').replace('<','&lt;')
def page(id,title,desc,root):
    d=dict(D,**({} if root is None else dict(page=id,root=root,site=SITE)))
    head=f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">'
    if root is None: head+=f'\n<meta name="claude:search" content="{esc(desc)}">'
    else:
        url=SITE+(id+'/' if id else ''); img=f"{SITE}og/{id or 'home'}.png"
        head+=f'\n<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
        if SITE: head+=f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">'
        head+=f'<link rel="icon" href="{root}icon.svg" type="image/svg+xml">'
    t=T if not id or id=='my' else T.replace('<h1><a','<div class="h1"><a').replace('</a></h1>','</a></div>').replace('<h2 id="on" tabindex="-1"></h2>','<h1 class="on" id="on" tabindex="-1"></h1>')
    return t.replace('<!--HEAD-->',head).replace('/*DATA*/',json.dumps(d,ensure_ascii=False).replace('</','<\\/'))
HOME=('AI는 안 먹어 봤다: 내 맵기 증명서','AI가 권한 매운 라면, 너한텐 몇 봉지만큼 매울까? 제일 맵게 먹어 본 라면을 고르고, 맵기 문제를 이어 맞히고, 이름이 찍힌 맵기 증명서로 친구한테 도전장을 보내.')
def desc(i): return f"{i['name']} 한 봉지에 든 매운 성분은 {i['mg']}mg, 신라면은 {mg['shin']}mg. AI 답 {len(A)}개 중 {i['n']}개가 권했어."+(f" AI 말 “{i['quote']}”, 먹어 본 네 생각은?" if i.get('quote') else ' 먹어 본 네 생각은?')
PAGES=[('',*HOME)]+[(i['id'],f"{i['name']}, 진짜 매울까? | AI는 안 먹어 봤다",desc(i)) for i in items]+[('my','내 판정 | AI는 안 먹어 봤다','먹어 본 매운 라면마다 AI 말이 맞았는지 판정한 것을 모아 본다.')]
if __name__=='__main__':
    shutil.rmtree('dist',ignore_errors=True); os.makedirs('dist/og')
    for id,t,ds in PAGES:
        os.makedirs(f'dist/{id}',exist_ok=True); open(f'dist/{id}/index.html','w').write(page(id,t,ds,'../' if id else ''))
    open('dist/icon.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path fill="#e3170a" d="M0 0h64v64H0z"/><path fill="#ffd21f" d="M8 28h48q-2 26-24 26T8 28z"/><path stroke="#ffd21f" stroke-width="5" stroke-linecap="round" d="M34 22 54 8M22 22 46 6"/></svg>')
    if SITE:
        open('dist/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f"<url><loc>{SITE}{i+'/' if i else ''}</loc><lastmod>{W[-1]}</lastmod></url>" for i,_,_ in PAGES if i!='my')+'</urlset>')
        open('dist/robots.txt','w').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
    json.dump(items,open('dist/items.json','w'),ensure_ascii=False); json.dump(len(A),open('dist/n.json','w'))
    print('페이지',len(PAGES),'· 답',len(A),'·',W,'· 새 이름',[o['name'] for o in others if o['new']])
