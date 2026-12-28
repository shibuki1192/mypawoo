# 動画の再生。写真と同じ拡大画面で、中央に大きく出す
import json,re,tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text();I='https://pawoo.net/i.svg'
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 9"><rect width="16" height="9" fill="#58a"/><circle cx="8" cy="4" r="3" fill="#fd8"/></svg>'
A=dict(id='1',acct='w',username='w',display_name='わたし',avatar=I,emojis=[])
def toot(i,ms,**k):return dict(dict(id=str(i),account=A,content='<p>テスト%d</p>'%i,created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=ms,visibility='public',spoiler_text='',sensitive=False,favourites_count=0,reblogs_count=0,replies_count=0),**k)
def film(n,**k):return dict(dict(id=n,type='video',url=f'https://pawoo.net/{n}.webm',preview_url=I,description=None,meta=None),**k)
IMG=dict(id='p',type='image',url=I,preview_url=I,description='絵')
HOME=[toot(9,[film('wide')]),toot(8,[film('tall',meta=dict(original=dict(width=360,height=640)))]),toot(7,[IMG,film('wide'),film('wide',type='gifv')]),toot(6,[film('wide')],sensitive=True),toot(5,[film('none',preview_url=None)])]+[toot(i-90,[]) for i in range(94,80,-1)]
films={}
def handle(r):
    q=r.request;p=urlparse(q.url).path;h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=h)
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body=SVG)
    if p.endswith('.webm'):
        d=films.get(p[1:-5]);return r.fulfill(content_type='video/webm',body=d) if d else r.fulfill(status=404)
    r.fulfill(headers=h,content_type='application/json',body=json.dumps(HOME if p=='/api/v1/timelines/home' and 'max_id' not in q.url and 'since_id' not in q.url and 'min_id' not in q.url else []))
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read',max=500,vis='public',me=dict(id='1',acct='w',name='w',avatar=I))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=793),has_touch=True,locale='ja-JP');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    # 作り物の動画（横長と縦長）をブラウザーで録る
    m=c.new_page()
    for n,w,h in(('wide',640,360),('tall',360,640)):
        films[n]=bytes(m.evaluate("""async([w,h])=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),r=new MediaRecorder(c.captureStream(20),{mimeType:'video/webm;codecs=vp8'}),d=[];r.ondataavailable=e=>d.push(e.data);
          let i=0;const t=setInterval(()=>{x.fillStyle='#275';x.fillRect(0,0,w,h);x.fillStyle='#fd8';x.beginPath();x.arc(w/2,h/2,40+i++,0,7);x.fill()},40);r.start();await new Promise(k=>setTimeout(k,1500));clearInterval(t);await new Promise(k=>{r.onstop=k;r.stop()});return[...new Uint8Array(await new Blob(d).arrayBuffer())]}""",[w,h]))
    m.close()
    g=c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.goto('https://app.test/');g.wait_for_selector('.st[data-id="9"] .vd');g.wait_for_timeout(300)
    shot=lambda n:g.screenshot(path=OUT/f'play-{n}.png')
    is_open=lambda:g.locator('#view[open]').count()==1
    def tap(i,k=0):g.locator(f'.st[data-id="{i}"] .vd').nth(k).click();g.wait_for_timeout(500);assert is_open()
    playing=lambda k=0:g.evaluate("k=>{const v=document.querySelectorAll('#view video')[k];return !v.paused||v.ended}",k)
    cdp=c.new_cdp_session(g)
    def pull(dx,dy,y=300):
        P=lambda t,k=None:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if k is None else [dict(x=195-dx/2+dx*k,y=y+dy*k)]))
        P('touchStart',0)
        for i in range(1,11):P('touchMove',i/10);g.wait_for_timeout(16)
        P('touchEnd');g.wait_for_timeout(600)
    # 一覧には絵と再生の印だけ。その場では再生しない
    assert g.locator('.st video').count()==0 and g.locator('.st[data-id="9"] .vd svg').is_visible();shot('list')
    # 横長: 幅いっぱいで上下の真ん中。押したらすぐ再生する。トゥート画面には移らない
    tap(9);B=g.locator('#view video').bounding_box();assert playing() and B['x']==0 and B['width']==393 and abs(B['y']+B['height']/2-396.5)<1 and abs(B['height']-221)<2,B;assert not g.locator('.focus').count();shot('wide')
    # 閉じると止まる（音だけ残らない）
    g.evaluate("window.old=document.querySelector('#view video')");g.click('#view button');g.wait_for_timeout(300);assert not is_open() and g.evaluate("old.paused&&!old.isConnected")
    # 縦長: 閉じるボタンの下に収まり、できるだけ大きい
    tap(8);B=g.locator('#view video').bounding_box();X=g.locator('#view button').bounding_box();assert playing() and B['y']>=X['y']+X['height'] and B['y']+B['height']<=793.5 and B['width']>385 and abs(B['width']/B['height']-.5625)<.01,(B,X);shot('tall')
    # 下の端は再生位置を動かす所なので、横に動かしても閉じない。ほかの所を上下に払うと閉じる
    pull(200,0,B['y']+B['height']-30);assert is_open();pull(0,250);assert not is_open()
    # 写真と動画がまざっていても、スワイプで切り替わる。離れた動画は止まる
    tap(7);num=lambda:g.inner_text('#view .num');assert num()=='2 / 3' and playing()
    pull(-250,0);assert num()=='3 / 3' and not g.evaluate("(()=>{const v=document.querySelector('#view video');return !v.paused})()");pull(250,0);pull(250,0);assert num()=='1 / 3';g.click('#view button');g.wait_for_timeout(300)
    g.locator('.st[data-id="7"] .md button').first.click();g.wait_for_timeout(300);assert num()=='1 / 3' and g.evaluate("[...document.querySelectorAll('#view video')].every(v=>v.paused)");g.go_back();g.wait_for_timeout(300);assert not is_open()
    # 閲覧注意は、押して出してから
    assert not g.locator('.st[data-id="6"] .vd').count();g.click('.st[data-id="6"] .md button');tap(6);g.click('#view button');g.wait_for_timeout(300)
    # 絵がない動画も押せる。読めないときは知らせる。トゥート画面でも同じ
    tap(5);g.wait_for_timeout(300);assert '再生できません' in g.inner_text('#toast');g.click('#view button');g.wait_for_timeout(300)
    for i in(9,5):
        g.locator(f'.st[data-id="{i}"] .tx').click();g.wait_for_selector('.focus .vd');g.wait_for_timeout(400);assert g.locator('.focus .vd').bounding_box()['height']>150;shot(f'focus{i}');g.locator('.focus .vd').click();g.wait_for_timeout(300);assert is_open();g.click('#view button');g.wait_for_timeout(600);g.go_back();g.wait_for_timeout(700)
    print('errs',errs);b.close()
