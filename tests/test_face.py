# 欠けたアイコン: 読み込めないときだけ、その人のサーバーに聞いて入れ替える。取れなければ人の形の絵
import json,re,tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text();H='https://home.test'
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 4"><rect width="4" height="4" fill="%s"/></svg>'
def acc(i,n,av,**k):
    u,_,d=n.partition('@');return dict(dict(id=str(i),acct=n,username=u,display_name=u,avatar=av,avatar_static=av,emojis=[],header='',note='',url=f'https://{d or "home.test"}/@{u}',fields=[]),**k)
A=acc(1,'watashi',H+'/ok.svg')
P=[acc(2,'broken@far.test',H+'/gone/2.png'),acc(3,'fine@far.test',H+'/ok.svg'),acc(4,'missing@far.test',H+'/avatars/original/missing.png'),acc(5,'noface@far.test',H+'/gone/5.png'),
   acc(6,'dead@far.test',H+'/gone/6.png'),acc(7,'local',H+'/gone/7.png'),acc(8,'stale@far.test',H+'/gone/8.png'),acc(2,'broken@far.test',H+'/gone/2.png')]
def toot(i,a):return dict(id=str(i),account=a,content='<p>本文</p>',created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],poll=None,visibility='private',spoiler_text='',sensitive=False,favourites_count=0,reblogs_count=0,replies_count=0,url=a['url']+'/1',uri=a['url']+'/1',card=None,reblog=None)
T=[toot(50-i,a) for i,a in enumerate(P)]
FAR=dict(broken='https://far.test/new.svg',missing='https://far.test/new.svg',noface='https://far.test/avatars/original/missing.png',stale='https://far.test/gone.png')
asked=[]
def handle(r):
    q=r.request;u=urlparse(q.url);p=u.path;h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=h)
    def j(d,s=200):r.fulfill(status=s,headers=h,content_type='application/json',body=json.dumps(d))
    if p in('/ok.svg','/new.svg') or p.endswith('missing.png'):return r.fulfill(content_type='image/svg+xml',body=SVG%('#5a8' if p=='/new.svg' else '#58a'))
    if 'gone' in p:return r.fulfill(status=404,body='')
    if u.netloc=='far.test':
        n=u.query.partition('=')[2];asked.append((p,n,q.headers.get('authorization')));return j(dict(avatar=FAR[n],avatar_static=FAR[n])) if n in FAR else j(dict(error='x'),502)
    if p=='/api/v1/instance':return j(dict(configuration=dict(statuses=dict(max_characters=500))))
    if p.endswith('verify_credentials'):return j(A)
    if p=='/api/v1/timelines/home':return j(T if 'since_id' not in u.query and 'min_id' not in u.query and 'max_id' not in u.query else [])
    if p.endswith('/context'):return j(dict(ancestors=[],descendants=[]))
    if m:=re.match(r'/api/v1/statuses/(\d+)$',p):return j(next(t for t in T if t['id']==m[1]))
    return j([])
S=dict(host='home.test',token='T',id='c',secret='s',scope='read',max=500,vis='public',me=dict(id='1',acct='watashi',name='わたし',avatar=H+'/ok.svg'))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=1000),device_scale_factor=2,has_touch=True,locale='ja-JP');errs=[]
    c.route(re.compile('^https://(home|far).test/'),handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto('https://app.test/');g.wait_for_selector('.st');g.wait_for_timeout(1200)
    src=lambda i:g.get_attribute(f'.st[data-id="{i}"] img.av','src')
    # 壊れている、画像なし: 相手のサーバーのアイコンになる。正常なものはそのまま
    assert src(50)==src(48)==src(43)=='https://far.test/new.svg' and src(49)==H+'/ok.svg',[src(i) for i in range(43,51)]
    # 相手にもない、返事がない、自分のサーバーの人、聞いた先も壊れている: 人の形の絵
    assert all(src(i).startswith('data:image/svg') for i in(47,46,45,44)),[src(i) for i in range(43,51)]
    assert g.evaluate("[...document.querySelectorAll('.st img.av')].every(x=>x.complete&&x.naturalWidth>0)")
    # 聞くのは1人1回だけ。ログイン情報は送らない
    assert sorted(x[1] for x in asked)==['broken','dead','missing','noface','stale'] and all(x[0]=='/api/v1/accounts/lookup' and x[2] is None for x in asked),asked
    g.screenshot(path=OUT/'face.png')
    # ほかの画面でも、覚えたアイコンをすぐ使う
    g.locator('.st[data-id="50"] .tm').click();g.wait_for_selector('.focus');assert g.get_attribute('.focus img.av','src')=='https://far.test/new.svg' and len(asked)==5
    print('errs',errs);b.close()
