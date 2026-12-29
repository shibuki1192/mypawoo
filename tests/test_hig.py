# Appleのデザインルールに合わせた所。文字の見やすさ、取り消し、画像の拡大、検索、共有、画面の閉じ方、見ていたタブの復元、横向き
import json,re,tempfile
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text();I='https://pawoo.net/i.svg'
SVG='<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 6 4"><rect width="6" height="4" fill="#58a"/><circle cx="3" cy="2" r="1" fill="#fd8"/></svg>'
def acc(i,n):return dict(id=str(i),acct=n,username=n,display_name=n,avatar=I,avatar_static=I,emojis=[],note='',url='https://pawoo.net/@'+n,statuses_count=1,following_count=1,followers_count=1,fields=[])
A,H_,J=acc(1,'watashi'),acc(2,'hana'),acc(3,'jun')
IMG=dict(id='p',type='image',url=I,preview_url=I,description='夕焼けの絵')
def toot(i,a=H_,**k):return dict(dict(id=str(i),account=a,content='<p>テスト%d</p>'%i,created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],visibility='public',spoiler_text='',sensitive=False,favourites_count=2,reblogs_count=1,replies_count=3,url='https://pawoo.net/@x/%d'%i),**k)
HOME=[toot(99-i,[H_,J][i%2]) for i in range(40)];HOME[1]['media_attachments']=[IMG,dict(IMG,id='q',description=None)];HOME[2].update(sensitive=True,media_attachments=[IMG]);HOME[3].update(spoiler_text='注意',media_attachments=[IMG])
log=[];empty=[]
def handle(r):
    q=r.request;u=urlparse(q.url);p=u.path;qs=parse_qs(u.query);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    j=lambda d,s=200:r.fulfill(status=s,headers=H,content_type='application/json',body=json.dumps(d))
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=H)
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body=SVG)
    log.append((q.method,p,{k:v[0] for k,v in qs.items()}))
    if p=='/api/v1/timelines/home':return j([] if empty or 'since_id' in qs or 'max_id' in qs else HOME)
    if p=='/api/v1/notifications':return j([dict(id='5',type='favourite',account=H_,status=toot(30,A))] if 'since_id' not in qs else [])
    if p=='/api/v2/search':return j(dict(accounts=[H_] if qs.get('type',['accounts'])==['accounts'] else [],hashtags=[dict(name='雨')] if qs.get('type',['hashtags'])==['hashtags'] else [],statuses=[toot(40)] if qs.get('type',['statuses'])==['statuses'] else []))
    if p=='/api/v1/custom_emojis':return j([dict(shortcode='e%d'%i,url=I,static_url=I) for i in range(200)])
    if re.search(r'/(un)?mute$',p):return j(dict(id=p.split('/')[-2],following=True,muting=p.endswith('/mute'),blocking=False,requested=False))
    if p.endswith('/context'):return j(dict(ancestors=[],descendants=[]))
    if re.match(r'/api/v1/statuses/\d+$',p):return j(next(t for t in HOME if t['id']==p.split('/')[-1]))
    if re.match(r'/api/v1/accounts/\d+$',p):return j([A,H_,J][int(p[-1])-1])
    if p.endswith('/revoke'):return j({})
    return j({} if p=='/api/v1/instance' else [])
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read write:statuses write:mutes write:reports write:filters write:accounts',max=500,vis='public',me=dict(id='1',acct='watashi',name='わたし',avatar=I))
DR=[dict(id='a%d'%i,text='下書き%d'%i,cw=None,vis='public',lang='ja',poll=None,to=None,at=1798420000000-i*1000) for i in range(3)]
# 見えている文字のうち、うしろの色との差が足りないものを探す（17pt以下は4.5倍、太字と18pt以上は3倍）。押せないボタンは除く
DIM='''()=>{const top=[...document.querySelectorAll('dialog[open]')].at(-1)||document.querySelector('#app'),bad=new Set(),P=s=>{if(s.startsWith('color('))return[40,44,55,1];const m=s.match(/[\\d.]+/g).map(Number);return[m[0],m[1],m[2],m[3]??1]},over=(f,b)=>[0,1,2].map(i=>f[i]*f[3]+b[i]*(1-f[3])),
L=c=>{const f=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]},w=document.createTreeWalker(top,4);let t,n=0;
while(t=w.nextNode()){const e=t.parentElement,r=e.getBoundingClientRect(),cs=getComputedStyle(e);if(!t.data.trim()||!r.width||r.bottom<0||r.top>innerHeight||e.closest('.vh,option,:disabled'))continue;n++;const l=[];for(let x=e;x;x=x.parentElement){l.push(P(getComputedStyle(x).backgroundColor));if(x.matches('dialog'))break}
let b=[31,35,43];for(const c of l.reverse())b=over(c,b);let A=L(over(P(cs.color),b)),B=L(b);if(A<B)[A,B]=[B,A];const c=(A+.05)/(B+.05),fs=parseFloat(cs.fontSize);if(c<(fs>=18||cs.fontWeight>=700?3:4.5)||fs<10.9)bad.add(`${c.toFixed(2)} ${fs}px ${t.data.trim().slice(0,12)}`)}return[n,[...bad]]}'''
# 画面に出す言葉は「投稿」にそろえる（説明のメモは除く。下のタブの「Toot」だけは決まった名前）
shown=re.sub(r'(?<!:)//.*','',re.sub(r'/\*[\s\S]*?\*/','',html));assert 'トゥート' not in shown and '投稿' in shown
with sync_playwright() as pw:
    b=pw.chromium.launch();errs=[]
    def start(w=393,h=793,**ls):
        c=b.new_context(viewport=dict(width=w,height=h),has_touch=True,locale='ja-JP',timezone_id='Asia/Tokyo');c.set_default_timeout(5000);c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
        c.add_init_script("navigator.share=async d=>{window.shared=d.url};if(!localStorage['potsuri.session'])for(const[k,v]of Object.entries(%s))localStorage['potsuri.'+k]=JSON.stringify(v)"%json.dumps({'session':S,'drafts:pawoo.net/1':DR,**ls}))
        g=c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.goto('https://app.test/');g.wait_for_selector('#nav [aria-current]');g.wait_for_timeout(400);return c,g
    c,g=start();cdp=c.new_cdp_session(g);row=lambda i:f'.st[data-id="{i}"]';seen=[]
    wait=lambda n=350:g.wait_for_timeout(n)
    def back():g.go_back();wait()
    def drag(x,y,dx,dy,up=True):
        P=lambda t,k=None:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if k is None else [dict(x=x+dx*k,y=y+dy*k)]))
        P('touchStart',0)
        for i in range(1,11):P('touchMove',i/10);g.wait_for_timeout(16)
        if up:P('touchEnd');wait(500)
    def clear(n):
        k,bad=g.evaluate(DIM);seen.append(k);assert k and not bad,(n,bad)
    said=lambda t:g.wait_for_selector(f'#toast:popover-open:has-text("{t}")')
    stored=lambda k:g.evaluate("k=>JSON.parse(localStorage['potsuri.'+k]||'null')",k)
    def menu(t):g.click('#menuB');g.click(f'#menu button:has-text("{t}")');wait()

    # 画面の名前は、見えなくても読み上げに使えるように置く。件数も読み上げる
    assert g.inner_text('#top h1')=='ホーム' and g.locator('#top h1').bounding_box()['width']<=1 and g.locator(row(99)+' .fav').get_attribute('aria-label')=='お気に入り、2件';clear('home')
    assert g.locator(row(97)+' .md').inner_text()=='閲覧注意の画像を表示' and g.locator(row(96)+' .md').inner_text()=='画像を表示'
    # 共有: iPhoneの共有の画面に、投稿のリンクを渡す
    g.click(row(99)+' [aria-label=その他]');clear('more');g.click('#menu .mi:text-is("共有")');wait();assert g.evaluate('shared')=='https://pawoo.net/@x/99' and not g.locator('dialog[open]').count()
    # ミュートの取り消し: 消えたトゥートが元の場所に戻り、読んでいた所も動かない
    ids=lambda:g.evaluate("[...document.querySelectorAll('main .st')].map(x=>x.dataset.id)");all_=ids()
    g.evaluate("scrollTo(0,document.querySelector('.st[data-id=\"88\"]').offsetTop-200)");wait();top=lambda i:g.locator(row(i)).bounding_box()['y'];y=top(90),top(88)
    g.click(row(87)+' [aria-label=その他]');g.click('#menu button:has-text("この人をミュート")');said('フィルターとミュート');assert len(ids())==20 and abs(top(90)-y[0])<2,(y,top(90))
    wait(3700);g.screenshot(path=OUT/'hig-mute.png');clear('toast');g.click('#toast button');said('解除しました');assert ids()==all_ and abs(top(90)-y[0])<2 and abs(top(88)-y[1])<2 and ('POST','/api/v1/accounts/2/unmute',{}) in log
    g.evaluate('scrollTo(0,0)');wait()

    # 画像: 2回続けて押すと、押した所が大きくなる。動かして見回せて、端より先には行かない。もう一度で戻る
    g.locator(row(98)+' .md button').first.click();wait(500);big=lambda:g.evaluate("new DOMMatrix(getComputedStyle(document.querySelector('#view img')).transform).a")
    def twice(x,y):g.touchscreen.tap(x,y);g.wait_for_timeout(60);g.touchscreen.tap(x,y);wait(600)
    twice(100,396);assert big()==2.5 and g.locator('#view.bare').count()==0;edge=lambda:g.evaluate("new DOMMatrix(getComputedStyle(document.querySelector('#view img')).transform).e");assert abs(edge()-144.75)<2,edge();g.screenshot(path=OUT/'hig-zoom.png')
    drag(100,400,280,0);assert big()==2.5 and abs(edge()-294.75)<2,edge();drag(300,400,-250,0);assert abs(edge()-44.75)<2 and g.inner_text('#view .num')=='1 / 2',edge()
    drag(200,300,0,250);assert g.locator('#view[open]').count()==1;twice(200,396);assert big()==1
    # 2本指: 画像だけが大きくなり、画面（後ろのタイムライン）は拡大も縮小もしない。指の間の所は指の間に残る
    val=lambda k:g.evaluate("k=>new DOMMatrix(getComputedStyle(document.querySelector('#view img')).transform)[k]",k);page_=lambda:g.evaluate("[visualViewport.scale,visualViewport.offsetTop,scrollY,document.querySelector('main').getBoundingClientRect().top]");pc=c.new_cdp_session(g);P0=page_()
    def pinch(a,b,cx=196,cy=396,mid=None,lift=False):
        P=lambda t,ds:pc.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[dict(x=cx+d,y=cy,id=i) for i,d in enumerate(ds)]))
        P('touchStart',[-a]);P('touchStart',[-a,a])
        for i in range(1,11):z=a+(b-a)*i/10;P('touchMove',[-z,z]);g.wait_for_timeout(16)
        if mid:mid()
        P('touchEnd',[-b] if lift else []);wait(20 if lift else 500)
        if lift:P('touchEnd',[]);wait(500)
    def same():assert page_()==P0,(page_(),P0)
    pinch(40,120,mid=same);assert abs(val('a')-3)<.05 and g.locator('#view .big').count()==1,val('a');same();g.screenshot(path=OUT/'hig-pinch.png')
    drag(200,400,60,0);assert abs(val('e')-60)<3,val('e');pinch(120,60,mid=lambda:same() or g.screenshot(path=OUT/'hig-pinch-out.png'));assert abs(val('a')-1.5)<.05
    def small():same();assert .69<val('a')<1
    pinch(120,30,mid=small);assert val('a')==1 and not g.locator('#view .big').count();same();pinch(20,180,lift=True);assert val('a')==5;twice(200,396);assert val('a')==1 and g.locator('#view[open]').count()==1
    pinch(40,80,cx=100);assert abs(val('a')-2)<.05 and abs(val('e')-96.5)<3,val('e');twice(200,396);assert val('a')==1
    # スクロール直後の2本指は、ページ側では止められないので、viewport の指定で止める（iPhoneだけの動きなので、指定があることだけを見る）
    assert all(x in g.locator('meta[name=viewport]').get_attribute('content') for x in('user-scalable=no','minimum-scale=1','maximum-scale=1'))
    # 写真を開いていないとき、投稿画面、メニューでも、2本指で画面は拡大・縮小しない。1本指では今までどおり動く
    g.click('#view [data-close]');wait(700);pinch(30,150,mid=same);same();pinch(150,30,mid=same);same()
    sw=lambda dy:pc.send('Input.synthesizeScrollGesture',dict(x=196,y=500,yDistance=dy,speed=1600));sw(-300);wait(300);assert g.evaluate('scrollY')>200;P0=page_();pinch(30,150,mid=same);same();g.evaluate('scrollTo(0,0)');wait()
    for q in('#nav .toot','#menuB'):g.click(q);wait(500);pinch(30,150);assert g.evaluate('visualViewport.scale')==1,q;g.go_back();wait(500)
    assert not g.locator('dialog[open]').count();g.locator(row(98)+' .md button').first.click();wait(500)
    # 1回だけ押すと、ボタンや説明が消えて画像だけになる。もう一度で戻る
    g.touchscreen.tap(200,396);wait(700);assert g.evaluate("getComputedStyle(document.querySelector('#view [data-close]')).opacity")=='0';g.touchscreen.tap(200,396);wait(700);assert g.evaluate("getComputedStyle(document.querySelector('#view [data-close]')).opacity")=='1'
    drag(300,400,-250,0);assert g.inner_text('#view .num')=='2 / 2';drag(200,300,0,250);assert not g.locator('#view[open]').count()

    # 検索: 種類で絞り込める。検索した言葉は次に開いたときに出て、消せる
    menu('検索');assert g.locator('.seg').is_hidden() and '探せます' in g.inner_text('main');g.fill('#q','雨');g.press('#q','Enter');g.wait_for_selector('.hits .acc');assert g.locator('.hits h3').count()==3;clear('search')
    g.click('.seg button:text-is("人")');g.wait_for_selector('.hits:not(:has(.tag))');assert log[-1][2]==dict(q='雨',resolve='true',limit='40',type='accounts') and not g.locator('.hits h3').count();g.screenshot(path=OUT/'hig-search.png')
    back();menu('検索');assert g.inner_text('.past .tag')=='雨';clear('past');g.click('.past .tag');g.wait_for_selector('.hits');assert g.input_value('#q')=='雨';g.click('.find .cl button');g.wait_for_selector('.past');g.click('.past .plain');assert not g.locator('.past').count() and stored('found:pawoo.net/1') is None;back()

    # 重ねた画面は、一番上にあるときに下へ引くと閉じる。途中まで読んでいるときや、少しだけのときは閉じない
    g.click('#nav .toot');wait();clear('compose');g.click('#emob');g.wait_for_selector('.emos button >> nth=150');on=lambda q:g.locator(q+'[open]').count()==1
    g.evaluate("document.querySelector('#sheet').scrollTop=300");drag(200,400,0,200);assert on('#sheet');g.evaluate("document.querySelector('#sheet').scrollTop=0");drag(200,400,0,60);assert on('#sheet') and g.evaluate("document.querySelector('#sheet').style.transform")=='';drag(200,400,0,250);assert not on('#sheet') and on('#compose')
    # 下書きを消したあとに取り消せる。重ねた画面の中でもボタンが押せる。書いている途中のものは、つながりも戻る
    g.click('#drb');g.click('.dr >> nth=1');wait();assert g.input_value('#txt')=='下書き1';g.click('#drb');wait();clear('drafts')
    B=g.locator('.dr').nth(1).bounding_box();drag(360,B['y']+20,-320,0);said('下書きを削除しました');assert g.locator('.dr').count()==2 and len(stored('drafts:pawoo.net/1'))==2;g.screenshot(path=OUT/'hig-undo.png');g.click('#toast button');said('元に戻しました')
    assert [d['id'] for d in stored('drafts:pawoo.net/1')]==['a0','a1','a2'] and g.locator('.dr').count()==3 and '編集中' in g.locator('.dr').nth(1).inner_text() and stored('draft:pawoo.net/1') is None
    # 画面を閉じても、「取り消す」は残る
    drag(360,g.locator('.dr').nth(2).bounding_box()['y']+20,-320,0);said('下書きを削除しました');back();assert not on('#sheet');g.click('#toast button');said('元に戻しました');assert len(stored('drafts:pawoo.net/1'))==3
    back();assert not on('#compose')

    # 書きかけのまま閉じようとしたら確認する。何も書いていなければ聞かない
    menu('フィルターとミュート');clear('filter');add=lambda:(g.click('.pill:has-text("言葉を追加")'),wait());add();clear('edit');drag(200,300,0,250);assert not on('#sheet');add();g.fill('#sheet .po input','ねたばれ');drag(200,60,0,250);assert on('#ask') and on('#sheet');clear('ask')
    assert g.get_attribute('#ask','aria-label')=='書きかけの内容を破棄しますか？';g.click('#ask .sh:text-is("キャンセル")');wait();assert on('#sheet') and g.input_value('#sheet .po input')=='ねたばれ';g.click('#sheet .x');wait();g.click('#ask .del');wait(500);assert not on('#sheet') and not on('#ask')
    add();g.fill('#sheet .po input','ねたばれ');g.click('#sheet .btn');said('保存しました');wait();assert not on('#sheet') and not on('#ask');back()
    g.click(row(99)+' [aria-label=その他]');g.click('#menu button:has-text("通報する")');wait();clear('report');g.fill('#sheet textarea','説明');back();assert on('#ask');g.click('#ask .del');wait(500);assert not on('#sheet')

    # 通知の画面と、プロフィール
    g.click('[data-t=bell]');g.wait_for_selector('main section:not([hidden]) .nt');clear('bell');assert g.inner_text('#top h1')=='通知'
    # 30分以内に開き直したら、見ていたタブから始まる。時間がたっていたらホームから
    g.reload();g.wait_for_selector('.nt');assert g.get_attribute('[data-t=bell]','aria-current')=='page';g.click('[data-t=home]');wait();g.click('[data-t=bell]');wait()
    c.add_init_script("if(localStorage.old){localStorage['potsuri.spot']=JSON.stringify({t:'bell',at:Date.now()-19e5});delete localStorage.old}");g.evaluate("localStorage.old=1");g.reload();g.wait_for_selector(row(99));assert g.get_attribute('[data-t=home]','aria-current')=='page'
    # 何もないホームでは、次にすることをボタンで示す
    empty.append(1);g.click('#reload');g.click('.note .pill');g.wait_for_selector('#q');back();empty.clear();c.close()

    # 横向き: 投稿画面の「投稿」まで1画面に収まる
    c,g=start(852,393);g.click('#nav .toot');g.wait_for_timeout(400);B=g.locator('#send').bounding_box();assert B['y']+B['height']<393,B;g.screenshot(path=OUT/'hig-land.png');c.close()
    # せまい画面でも、下のタブの文字が重ならない
    c,g=start(320,568);assert g.evaluate("[...document.querySelectorAll('#nav .tabs button')].every(b=>{const r=document.createRange();r.selectNodeContents(b.lastChild);return r.getBoundingClientRect().width<=b.offsetWidth+4})");c.close()
    # iPhoneの「コントラストを上げる」がオンのときは、文字をさらに明るくする
    c=b.new_context(contrast='more');g=c.new_page();g.set_content(html);assert g.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--sub')")=='#c6cee0';c.close()
    # ホーム画面から開いたとき、中身の短い画面でも、ページは画面ちょうどの高さ（下のタブが浮かず、余計にスクロールもしない）
    c=b.new_context(viewport=dict(width=393,height=852));g=c.new_page();d=c.new_cdp_session(g);d.send('Emulation.setSafeAreaInsetsOverride',dict(insets=dict(top=59,bottom=34)))
    g.set_content('<!DOCTYPE html>'+re.search('<style>.*?</style>',html,re.S)[0].replace('(display-mode:standalone)',' all')+'<p>短い</p>');H=g.evaluate("[getComputedStyle(document.documentElement).minHeight,document.documentElement.offsetHeight,document.documentElement.scrollHeight]");assert H[0]!='0px' and H[1:]==[852,852],H;c.close()
    print('errs',errs);b.close()
