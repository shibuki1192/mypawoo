# 投稿画面: 絵文字・予約・アンケート・公開範囲・言語・キーボードが出たときの高さ
import json,re,tempfile
from datetime import datetime,timedelta
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text()
A=dict(id='1',acct='watashi',username='watashi',display_name='わたし',avatar='https://pawoo.net/i.svg',emojis=[])
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 4"><rect width="4" height="4" fill="#e58"/><circle cx="2" cy="2" r="1" fill="#fff"/></svg>'
sent=[];gone=[];books=[];HANA=dict(id='2',acct='hana',username='hana',display_name='はな',avatar='https://pawoo.net/i.svg',emojis=[]);IMG=dict(id='5',type='image',url='https://pawoo.net/i.svg',preview_url='https://pawoo.net/i.svg',description='絵')
def toot(i,text,**k):return dict(dict(id=str(i),account=HANA,content=text,created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],visibility='public',spoiler_text='',sensitive=False,favourites_count=0,reblogs_count=0,replies_count=0),**k)
HOME=[toot(50,'<p>これ使えませんか？</p>'),toot(49,'<p>'+'長い本文です。'*60+'おわり</p>',media_attachments=[IMG,IMG]),toot(48,'<p>かくれた本文</p>',spoiler_text='ネタバレ',sensitive=True,media_attachments=[IMG])]
def handle(r):
    q=r.request;p=urlparse(q.url).path;H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=H)
    def j(d):r.fulfill(headers=H,content_type='application/json',body=json.dumps(d))
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body=SVG)
    if p=='/api/v1/custom_emojis':return j([dict(shortcode=n,url='https://pawoo.net/i.svg',static_url='https://pawoo.net/i.svg',visible_in_picker=n!='hidden') for n in ['neko','inu','hidden']+['e%d'%i for i in range(60)]])
    if p=='/api/v1/timelines/home':return j(HOME)
    if p=='/api/v2/media':return j(dict(id='m1'))
    if p=='/api/v1/statuses':
        b=json.loads(q.post_data);sent.append(b)
        if b.get('scheduled_at'):books.append(dict(id='7',scheduled_at=b['scheduled_at'],params=dict(text=b['status']),media_attachments=[]));return j(books[-1])
        return j(dict(id='900',account=A,content='',created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],visibility='public',spoiler_text='',favourites_count=0,reblogs_count=0,replies_count=0))
    if p=='/api/v1/scheduled_statuses':return j(books)
    if p.startswith('/api/v1/scheduled_statuses/'):gone.append(p);books.clear();return j({})
    return j([])
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read',max=500,vis='private',me=dict(id='1',acct='watashi',name='わたし',avatar='https://pawoo.net/i.svg'))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP',timezone_id='Asia/Tokyo');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("if(!localStorage['potsuri.session'])localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append(m.text))
    shot=lambda n:(g.wait_for_timeout(300),g.screenshot(path=OUT/f'{n}.png'));wait=lambda:g.wait_for_timeout(250)
    g.goto('https://app.test/');g.click('.toot');shot('c1new')
    # 配置: 入力欄、その下に帯、その右下に投稿ボタン。押せる範囲は44以上
    box=lambda s:g.locator(s).bounding_box();X,T,N=box('#compose .box'),box('#compose .tools'),box('#send')
    assert T['y']+T['height']<=X['y']+X['height']+1<=N['y'] and abs(N['x']+N['width']-X['x']-X['width'])<2
    small=lambda:g.evaluate("[...document.querySelectorAll('#compose :is(button,.tb,select,.field),#sheet[open] button')].filter(e=>e.offsetParent&&(e.offsetWidth<44||e.offsetHeight<44)).map(e=>e.outerHTML.slice(0,90))")
    assert not small(),small();assert g.input_value('#vis')=='private' and g.is_disabled('#send') and g.inner_text('#send')=='投稿'
    assert g.get_attribute('#as a','href')=='https://pawoo.net/settings/profile'
    # 絵文字: 文字とくっつかないように空白をはさんで入る
    g.fill('#txt','ねむい');g.click('#emob');g.wait_for_selector('.emos button');assert g.locator('.emos button').count()==62;shot('c2emoji');assert not small(),small()
    g.fill('#sheet input','NEK');assert g.locator('.emos button').count()==1;g.click('.emos button');wait();assert g.input_value('#txt')=='ねむい :neko: ' and g.locator('#compose[open]').count() and not g.locator('#sheet[open]').count()
    # アンケート: 画像とは同時に付けられない。2つ以上ないと送らない。改行キーで投稿されない
    g.click('#pollb');assert g.is_disabled('#file');g.locator('.po input').nth(0).fill('ねこ');g.locator('.po input').nth(0).press('Enter');g.click('#send');wait();assert not sent and '2つ以上' in g.inner_text('#toast')
    g.click('text=選択肢を追加');g.locator('.po input').nth(1).fill('いぬ');g.locator('.po input').nth(2).fill('とり');assert not small(),small();g.click('.po button >> nth=2');assert g.locator('.po').count()==2
    g.select_option('#pollp select','3600');g.locator('#pollp .sw').check();g.select_option('#vis','unlisted');g.select_option('#lang','en');assert g.inner_text('#langi')=='EN';shot('c3poll')
    g.click('#compose .x');g.wait_for_selector('#ask .del');g.click('#ask [data-close]');wait()
    g.click('#send');wait();x=sent.pop();assert x['poll']==dict(options=['ねこ','いぬ'],expires_in=3600,multiple=True) and x['language']=='en' and x['visibility']=='unlisted' and 'scheduled_at' not in x,x;assert not g.locator('dialog[open]').count()
    # 予約: 近すぎる日時は送らない。送った日時は日本時間から直される
    g.click('.toot');assert not g.is_visible('#pollp') and not g.is_visible('#atp') and g.input_value('#lang')=='ja';g.fill('#txt','あけまして');g.click('#atb');assert g.inner_text('#send')=='予約';now=g.evaluate('Date.now()')
    local=lambda ms:g.evaluate("t=>{const d=new Date(t);return new Date(d-d.getTimezoneOffset()*6e4).toISOString().slice(0,16)}",ms)
    g.fill('#at',local(now+120000));g.click('#send');wait();assert not sent and '5分' in g.inner_text('#toast')
    g.fill('#at','2027-01-01T00:00' if now<1798700000000 else local(now+864e5));v=g.input_value('#at');shot('c4at');g.click('#send');wait();x=sent.pop();assert datetime.strptime(x['scheduled_at'][:16],'%Y-%m-%dT%H:%M')+timedelta(hours=9)==datetime.strptime(v,'%Y-%m-%dT%H:%M'),(x,v);assert '予約しました' in g.inner_text('#toast')
    # 予約した投稿を見て、取り消す
    g.click('.toot');assert g.input_value('#txt')=='';g.click('#as button');shot('c5menu');g.click('#menu >> text=予約した投稿');g.wait_for_selector('.res');shot('c6booked');g.click('.res button');g.click('#ask .del');g.wait_for_selector('text=予約した投稿はありません');assert gone==['/api/v1/scheduled_statuses/7'];g.click('#sheet .x');wait()
    # 本文を消す
    g.fill('#txt','けす');g.click('#as button');g.click('#menu >> text=本文を消す');g.click('#ask .del');wait();assert g.input_value('#txt')=='' and g.locator('#compose[open]').count()
    # 画像を付けるとアンケートは押せない
    g.set_input_files('#file',dict(name='a.png',mimeType='image/png',buffer=(OUT/'c1new.png').read_bytes()));g.wait_for_selector('.up');assert g.is_disabled('#pollb') and g.is_visible('#sensl');shot('c7img');g.click('.up button');assert not g.is_disabled('#pollb')
    # キーボードが出て高さが減っても、長い文のまま投稿ボタンが見える
    g.evaluate("Object.defineProperty(visualViewport,'height',{value:510,configurable:true});visualViewport.dispatchEvent(new Event('resize'))");g.fill('#txt','長い文\n'*40);wait();N=box('#send');assert N['y']+N['height']<=510,N;shot('c8kb')
    N=box('#toast');assert not N or N['y']+N['height']<=510,N
    # 返信: 元のトゥートが入力欄の上に見える。キーボードが出ていても、元のトゥートから投稿ボタンまで見える
    g.click('#compose .x');g.click('#ask .del');wait();KB=lambda v:(g.evaluate("v=>{Object.defineProperty(visualViewport,'height',{value:v,configurable:true});visualViewport.dispatchEvent(new Event('resize'))}",v),wait())
    def reply(i):KB(852);g.locator(f'.st[data-id="{i}"] [aria-label^=返信]').click();wait();return g.inner_text('#compose .to')
    x=reply(50);assert 'これ使えませんか？' in x and 'はな' in x and g.input_value('#txt')=='@hana ',x;Q,X=box('#compose .to'),box('#compose .box');assert Q['y']+Q['height']<=X['y'];shot('c9reply')
    def fits(vv):
        KB(vv);H,Q,X,N=box('#compose header'),box('#compose .to'),box('#compose .box'),box('#send');assert H['y']+H['height']<=Q['y']+1 and Q['y']+Q['height']<=X['y'] and X['y']+X['height']<=vv and N['y']>=box('#txt')['y']+box('#txt')['height'] and N['x']+N['width']<=X['x']+X['width'] and box('#txt')['height']>=100,(vv,H,Q,X,N)
    fits(510);g.fill('#txt','@hana '+'長い文\n'*40);fits(510);g.fill('#txt','@hana はい');g.click('#send');wait();assert sent.pop()['in_reply_to_id']=='50'
    reply(49);assert g.locator('#compose .to .im img').count()==2;shot('c10long');fits(510);shot('c11longkb');assert g.evaluate("(()=>{const q=document.querySelector('#compose .to');q.scrollTop=9999;return q.scrollTop>0})()");g.click('#compose .x');wait()
    x=reply(48);assert 'かくれた' not in x and 'ネタバレ' in x and not g.locator('#compose .to .im').count();KB(510);shot('c12cw');N=box('#send');assert N['y']+N['height']<=510,N;g.click('#compose .to .cw');assert 'かくれた本文' in g.inner_text('#compose .to') and '閲覧注意' in g.inner_text('#compose .to');g.click('#compose .x');wait()
    # 利用者のiPhoneと同じ大きさ（全体793、見える高さ367）。元のトゥート4行と投稿ボタンが全部見える
    KB(793);g.set_viewport_size(dict(width=393,height=793));HOME[0]['content']='<p>ZonePane – Mastodon/Bluesky対応アプリ - App Store<br>apps.apple.com/jp/app/zonepane…<br>@watashi ↑これ使えませんか？</p>';g.reload();g.wait_for_selector('.st')
    def reply(i):KB(793);g.locator(f'.st[data-id="{i}"] [aria-label^=返信]').click()
    # 前回の高さを覚えていて、キーボードが出る前から合わせておく。出なければ元に戻る
    g.evaluate("localStorage['potsuri.kb']='426'");reply(50);assert g.evaluate("document.documentElement.classList.contains('kb')");X=box('#txt');g.wait_for_timeout(350);X=box('#txt');assert X['y']+X['height']<367,X
    g.wait_for_timeout(1200);assert not g.evaluate("document.documentElement.classList.contains('kb')") and g.locator('#compose .b #send').count()
    fits(367);shot('c13real');assert g.evaluate("(()=>{const q=document.querySelector('#compose .to'),c=document.querySelector('#compose');return q.scrollHeight<=q.clientHeight&&c.scrollHeight<=c.clientHeight})()");assert not small(),small()
    # iPhoneが画面をずらしても（offsetTop）、見えている範囲に付いていく。戻れば戻る
    PAN=lambda v:(g.evaluate("v=>{Object.defineProperty(visualViewport,'offsetTop',{value:v,configurable:true});visualViewport.dispatchEvent(new Event('scroll'))}",v),wait())
    n0=box('#cnt');assert n0['y']>box('#emob')['y']+40 and n0['y']+n0['height']<=box('#compose .tools')['y'],n0
    PAN(226);H=box('#compose header');N=box('#send');assert 226<=H['y']<=240 and N['y']+N['height']<=226+367,(H,N);PAN(0);assert box('#compose header')['y']<20
    KB(793);N=box('#send');X=box('#compose .box');assert N['y']>=X['y']+X['height'] and g.is_visible('#as');g.click('#compose .x');wait()
    # 新しい投稿でも、長い文のまま投稿ボタンが見える
    g.click('.toot');g.fill('#txt','長い文\n'*40);KB(367);N,X=box('#send'),box('#compose .box');assert N['y']+N['height']<=367 and X['y']+X['height']<=367 and g.is_visible('#as'),(N,X);shot('c14newkb');g.evaluate("(b=>{b.dataset.t=b.innerHTML;b.innerHTML='<span class=spinner></span><span class=busy>投稿中…</span>'})(document.querySelector('#send'))");assert box('#send')['x']+box('#send')['width']<=X['x']+X['width'] and g.evaluate("(t=>t.scrollWidth<=t.clientWidth)(document.querySelector('#compose .tools'))");shot('c18busy');g.evaluate("(b=>{b.innerHTML=b.dataset.t})(document.querySelector('#send'))");g.fill('#txt','');g.click('#compose .x');wait()
    reply(49);fits(367);assert box('#compose .to')['height']>=120,box('#compose .to')
    # 名前と本文は同じ行から始まり、一度に6行以上見える
    k=g.evaluate("(()=>{const q=document.querySelector('#compose .to'),b=q.querySelector('b').getClientRects()[0],R=document.createRange();R.selectNodeContents(q.querySelector('.tx p'));const l=[...new Set([...R.getClientRects()].map(r=>Math.round(r.bottom)))],e=q.getBoundingClientRect().bottom;return[Math.abs(b.bottom-l[0])<3,l.filter(y=>y<=e).length,getComputedStyle(q).fontSize]})()");assert k[0] and k[1]>=6 and k[2]=='14px',k;shot('c15long')
    # 元のトゥートは指で動かせて、最後まで読める。どこを動かしても後ろは動かない（動かせる所がなければ指の動きを止める）
    cdp=c.new_cdp_session(g);g.evaluate("window.mv=[];addEventListener('touchmove',e=>mv.push(e.defaultPrevented))")
    def drag(sel,d,ms=16):
        b=box(sel);x,y=b['x']+b['width']/2,b['y']+b['height']/2;P=lambda t,k=None:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if k is None else [dict(x=x,y=y+d*k)]))
        g.evaluate('mv.length=0');P('touchStart',0)
        for i in range(1,11):P('touchMove',i/10);g.wait_for_timeout(ms)
        g.wait_for_timeout(120 if ms>16 else 0);P('touchEnd');g.wait_for_timeout(60);return g.evaluate('mv')
    top=lambda:g.evaluate("document.querySelector('#compose .to').scrollTop");more=lambda:g.evaluate("document.querySelector('#compose .to').classList.contains('cont')");y0=g.evaluate('scrollY')
    assert top()==0 and more();m=drag('#compose .to',-50,30);assert 40<=top()<=60 and m and all(m),(top(),m)
    t=top();drag('#compose .to',-60);g.wait_for_timeout(1500);assert top()>t+65,(t,top());
    for _ in range(8):drag('#compose .to',-120)
    g.wait_for_timeout(1500);assert g.evaluate("(q=>q.scrollTop+q.clientHeight>=q.scrollHeight-1)(document.querySelector('#compose .to'))") and not more();shot('c17end')
    for sel in('#compose .to','#compose .tools','#compose header','#txt'):
        for d in(-60,40):m=drag(sel,d,30);assert m and all(m),(sel,d,m)
    g.wait_for_timeout(300);assert g.locator('#compose[open]').count() and g.evaluate('scrollY')==y0
    # 長い文を書いたときは、入力欄の中は今までどおり動かせる
    g.fill('#txt','長い文\n'*40);g.evaluate("document.querySelector('#txt').scrollTop=200");m=drag('#txt',-40);assert not any(m),m;g.fill('#txt','@hana ');g.click('#compose .x');wait();reply(48);KB(367);X=box('#compose .box');assert X['y']+X['height']<=367,X;shot('c16cw');g.click('#compose .x');wait()
    KB(793);g.click('.toot');wait();assert not g.is_visible('#compose .to') and g.evaluate("document.querySelector('#compose').style.getPropertyValue('--to')")=='0px'
    assert g.evaluate('document.documentElement.scrollWidth')==393
    print('errs',errs);b.close()
