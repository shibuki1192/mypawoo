# リンクのプレビュー: 自分のサーバーにないとき、公開の投稿だけ投稿元のサーバーに聞く
import json,re,tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text();I='https://pawoo.net/i.svg'
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 4"><rect width="4" height="4" fill="#58a"/></svg>'
def acc(i,n):return dict(id=str(i),acct=n,username=n.split('@')[0],display_name=n,avatar=I,emojis=[],header=I,note='',url='https://pawoo.net/@'+n,fields=[])
A,J=acc(1,'watashi'),acc(3,'jiro@far.test')
LINK='<p>よみもの <a href="https://example.com/a">example.com/a</a></p>'
def toot(i,**k):return dict(dict(id=str(i),account=J,content=LINK,created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],poll=None,visibility='public',spoiler_text='',sensitive=False,favourites_count=0,reblogs_count=0,replies_count=0,url=f'https://far.test/@jiro/9{i}',uri=f'https://far.test/users/jiro/statuses/9{i}',card=None),**k)
CARD=dict(url='https://example.com/a',title='投稿元のプレビュー',provider_name='Example',image='https://far.test/i.svg')
T={t['id']:t for t in [toot(10),toot(11,visibility='private'),toot(12,content='<p>リンクなし <a href="https://far.test/tags/a" class="mention hashtag" rel="tag">#a</a></p>'),toot(13,card=dict(CARD,title='自分のサーバーのプレビュー')),toot(14)]}
far=[]
def handle(r):
    q=r.request;u=urlparse(q.url);p=u.path;h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=h)
    def j(d,s=200):r.fulfill(status=s,headers=h,content_type='application/json',body=json.dumps(d))
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body=SVG)
    if u.netloc=='far.test':far.append((p,q.headers.get('authorization')));return j(dict(card=CARD)) if p.endswith('/910') else j(dict(error='x'),404)
    if p=='/api/v1/instance':return j(dict(configuration=dict(statuses=dict(max_characters=500))))
    if p.endswith('verify_credentials'):return j(A)
    if p=='/api/v1/timelines/home':return j(list(T.values()))
    if p.endswith('/context'):return j(dict(ancestors=[],descendants=[]))
    if m:=re.match(r'/api/v1/statuses/(\d+)(/favourite)?$',p):return j(dict(T[m[1]],favourited=bool(m[2])))
    return j([])
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read',max=500,vis='public',me=dict(id='1',acct='watashi',name='わたし',avatar=I))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP');errs=[]
    c.route(re.compile('^https://(pawoo.net|far.test)/'),handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto('https://app.test/');g.wait_for_selector('.st');assert not g.locator('.pv').count() and not far
    def show(i):g.locator(f'.st[data-id="{i}"] .tm').click();g.wait_for_selector('.focus');g.wait_for_timeout(500)
    def back():g.click('#back');g.wait_for_timeout(300)
    # 公開: 投稿元に聞いて出す。ログイン情報は送らない。お気に入りを押しても消えない
    show(10);assert g.inner_text('.focus .pv b')=='投稿元のプレビュー';assert far==[('/api/v1/statuses/910',None)],far;g.screenshot(path=OUT/'card.png')
    g.click('.focus .fav');g.wait_for_selector('.focus .fav[aria-pressed=true]');assert g.locator('.focus .pv').count()==1;back()
    # 限定公開、リンクなし、すでにプレビューがある: 聞かない
    far.clear();show(11);assert not g.locator('.pv').count();back();show(12);back();show(13);assert g.inner_text('.focus .pv b')=='自分のサーバーのプレビュー';back();assert not far,far
    # 投稿元にもないとき: 何も出さず、画面はそのまま
    show(14);assert len(far)==1 and not g.locator('.pv').count() and 'よみもの' in g.inner_text('.focus')
    print('errs',errs);b.close()
