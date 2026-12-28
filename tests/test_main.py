import json,re
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
from pathlib import Path
import tempfile
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text()
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 3"><rect width="4" height="3" fill="%s"/><circle cx="2" cy="2" r="1" fill="#fff"/></svg>'
def acc(i,n):return dict(id=str(i),acct=n,username=n,display_name=n+' :cat:',avatar='https://pawoo.net/i/%d.svg'%i,avatar_static='https://pawoo.net/i/%d.svg'%i,emojis=[dict(shortcode='cat',url='https://pawoo.net/i/9.svg',static_url='https://pawoo.net/i/9.svg')],header='https://pawoo.net/i/8.svg',header_static='https://pawoo.net/i/8.svg',note='<p>絵を描きます</p>',url='https://pawoo.net/@'+n,statuses_count=1234,following_count=10,followers_count=20,source={'privacy':'unlisted'})
A,B=acc(1,'watashi'),acc(2,'hana')
def st(i,**k):
    d=dict(id=str(i),account=B,content='<p>雨の日のスケッチ %d<img src=x onerror="window.pwn=1"><script>window.pwn=1</script> <a href="javascript:window.pwn=1">x</a> <a href="https://pawoo.net/tags/雨" class="hashtag">#<span>雨</span></a></p>'%i,created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[dict(name='雨')],media_attachments=[],poll=None,spoiler_text='',visibility='public',sensitive=False,reblog=None,replies_count=1,reblogs_count=2,favourites_count=3,favourited=False,reblogged=False,bookmarked=False,application=dict(name='Tootle for Mastodon'),url='https://pawoo.net/@hana/%d'%i);d.update(k);return d
def im(i):return dict(id=str(i),type='image',url='https://pawoo.net/i/%d.svg'%i,preview_url='https://pawoo.net/i/%d.svg'%i,description='絵')
base=[st(100-i) for i in range(20)]
base[0]=st(100,media_attachments=[im(3)]);base[1]=st(99,spoiler_text='ネタバレ');base[2]=st(98,sensitive=True,media_attachments=[im(4),im(5)])
base[3]=st(97,reblog=st(50,media_attachments=[im(5),im(6),im(7)]));base[4]=st(96,account=A,in_reply_to_id='1',visibility='private');base[6]=st(94,visibility='private');base[5]=st(95,poll=dict(id='1',options=[dict(title='あ',votes_count=1),dict(title='い',votes_count=3)],votes_count=4,voters_count=4,multiple=False,expired=False,voted=False,expires_at=None))
base[7]=st(93,content='<p><a href="https://pawoo.net/@watashi" class="mention">@watashi</a> やあ</p>',mentions=[dict(id='1',acct='watashi',username='watashi',url='https://pawoo.net/@watashi')])
base[8]=st(92,media_attachments=[im(5),dict(im(6),description='二枚目の説明'),im(7)])
posted=[];log=[];hang=[];mute=[]
def handle(r):
    q=r.request;u=urlparse(q.url);p=u.path;qs=parse_qs(u.query);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*','Access-Control-Expose-Headers':'Link'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=H)
    log.append((q.method,p,u.query))
    def j(d,s=200,**h):r.fulfill(status=s,headers={**H,**h},content_type='application/json',body=json.dumps(d))
    if p.startswith('/i/'):return r.fulfill(content_type='image/svg+xml',body=SVG%['#4348b5','#e58','#7ac','#9b6','#c96','#69c','#a7c','#cb5','#555','#f93'][int(p[3])])
    if p=='/oauth/authorize':return r.fulfill(content_type='text/html',body='<script>location.replace(%s)</script>'%json.dumps(qs['redirect_uri'][0]+'?code=abc&state='+qs['state'][0]))
    if p=='/oauth/token':return j(dict(access_token='T'))
    if p=='/api/v1/apps':return j(dict(client_id='c',client_secret='s'))
    if p.startswith('/api') and p!='/api/v1/instance':assert q.headers.get('authorization')=='Bearer T',p
    if p.endswith('verify_credentials'):return j(A)
    if p=='/api/v1/instance':return j(dict(configuration=dict(statuses=dict(max_characters=500))))
    if p=='/api/v1/timelines/home':
        if 'since_id' in qs:return j([x for x in posted if int(x['id'])>int(qs['since_id'][0])])
        if 'max_id' in qs:return j([st(70),st(69)])
        return j(posted+base,Link='<https://pawoo.net/api/v1/timelines/home?limit=20&max_id=81>; rel="next", <https://x>; rel="prev"')
    if p=='/api/v1/notifications':
        pv=dict(url='https://example.com/a',title='オートロックでも「置き配」が可能になる長い見出し',provider_name='About Example',image='https://pawoo.net/i/4.svg')
        N=[dict(id='5',type='favourite',account=B,status=st(96,account=A,visibility='private')),dict(id='6',type='mention',account=B,status=st(33,visibility='private',card=pv,favourited=True)),dict(id='4',type='follow',account=B),dict(id='3',type='reblog',account=B,status=st(34,account=A,media_attachments=[im(3)])),dict(id='2',type='poll',account=A,status=st(35,account=A))]
        return j([n for n in N if 'types[]' not in qs or n['type'] in qs['types[]']])
    if p=='/api/v1/conversations':return j([dict(id='1',accounts=[B],unread=True,last_status=st(20,visibility='direct'))])
    if p=='/api/v2/search':return j(dict(accounts=[B],hashtags=[dict(name='雨')],statuses=[st(77)]))
    if p=='/api/v2/media':return j(dict(id='m1'),202)
    if p=='/api/v1/media/m1':return j(dict(id='m1'))
    if p.endswith('/votes'):return j(dict(base[5]['poll'],voted=True,own_votes=[1]))
    if p.endswith('/context'):return j(dict(ancestors=[st(60)],descendants=[st(61)]))
    if p.endswith('ed_by'):return j([A,B])
    m=re.match(r'/api/v1/statuses/(\d+)/(\w+)',p)
    if m:
        o=next((x for x in base if x['id']==m[1]),st(int(m[1])));s=dict(o,favourites_count=4,favourited=m[2]=='favourite',reblogged=m[2]=='reblog');return j(st(999,reblog=s) if m[2]=='reblog' else s)
    if p=='/api/v1/statuses':
        b=json.loads(q.post_data);b['_k']=q.headers.get('idempotency-key');log.append(b);s=st(200+len(posted),account=A,content='<p>'+b['status']+'</p>');posted.insert(0,s);return j(s)
    if re.match(r'/api/v1/statuses/\d+$',p):return j({} if q.method=='DELETE' else st(int(p.split('/')[-1])))
    if re.match(r'/api/v1/accounts/\d+$',p):return j(B)
    if p.endswith('/revoke'):return j({})
    if 'pinned' in qs or p.endswith('/relationships'):return j([])
    if p=='/api/v1/accounts/2/statuses' and hang and ('only_media' in qs or qs['limit']==['40']):
        if 'only_media' in qs:return j({},503) if hang==['err'] else mute.append(r)  # 返事をしない
        n=int(qs.get('max_id',['1000'])[0]);has=hang[0]
        return j([st(n-1),st(n-2,reblog=st(5,media_attachments=[im(3)])),st(n-3,media_attachments=[im(3)] if n==1000 and has=='some' or has=='err' else [])],Link='<https://pawoo.net/api/v1/accounts/2/statuses?limit=40&max_id=%d>; rel="next"'%(n-3)) if n>970 else j([])
    if p=='/api/v1/accounts/2/statuses':return j([st(43,media_attachments=[im(3)])] if 'only_media' in qs else [st(40),st(39)] if 'exclude_replies' in qs else [st(41,in_reply_to_id='1'),st(40),st(39)])
    return j([st(40),st(39)])
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=390,height=844),device_scale_factor=1.5,has_touch=True,locale='ja-JP');g=c.new_page();errs=[];g.set_default_timeout(6000)
    g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append(m.text))
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    shot=lambda n:(g.wait_for_timeout(250),g.screenshot(path=OUT/f'{n}.png'))
    g.goto('https://app.test/');shot('1login');g.click('#lf .btn');g.wait_for_selector('.st')
    assert '?' not in g.url;g.wait_for_timeout(400);shot('2home')
    assert g.locator('#nav .new').count()==1
    A1=g.locator('.st').first;A1.locator('.fav').click();g.wait_for_selector('.st .fav[aria-pressed=true]')
    g.locator('.st[data-id="50"] .bt').click();g.wait_for_selector('.st[data-id="50"] .bt[aria-pressed=true]')
    g.locator('.cw').first.click();g.locator('.md.hide button').click()
    g.locator('.poll input').nth(1).check();g.locator('.poll button').click();g.wait_for_selector('.poll .r')
    g.locator('.poll').scroll_into_view_if_needed();shot('3mid')
    g.evaluate('scrollTo(0,99999)');g.wait_for_selector('.st[data-id="69"]');y=g.evaluate('scrollY')
    g.locator('.st[data-id="70"] .tm').first.click();g.wait_for_selector('.focus');g.wait_for_timeout(300);shot('4thread');assert g.evaluate("()=>{const r=document.querySelector('.focus').getBoundingClientRect();return r.top>=document.querySelector('#top').offsetHeight-1&&r.bottom<=document.querySelector('#nav').getBoundingClientRect().top+1}");g.click('.ppl button:last-child');g.wait_for_selector('.acc');assert g.locator('.acc').count()==2;shot('13ppl');g.go_back();g.wait_for_timeout(300);g.locator('.focus [aria-label=その他]').click();shot('14more');g.click('#menu button:text("ブーストした人")');g.wait_for_selector('.acc');g.go_back();g.wait_for_timeout(300);g.locator('.ppl button').last.click();g.wait_for_selector('.acc');g.click('#done');g.wait_for_timeout(400);assert g.locator('#me').is_visible()
    print('scroll',y,g.evaluate('scrollY'))
    g.evaluate('scrollTo(0,0)');g.locator('.st[data-id="100"] .who').click();g.wait_for_selector('.focus');assert not g.locator('.prof').count();g.locator('.focus .who').click();g.wait_for_timeout(200);assert not g.locator('.prof').count();g.click('#done');g.wait_for_timeout(300);g.locator('.st[data-id="99"] .at').count();g.locator('.st[data-id="93"] .at').click();g.wait_for_selector('.focus');g.wait_for_timeout(200);assert not g.locator('.prof').count();g.click('#done');g.wait_for_timeout(300);g.evaluate('scrollTo(0,0)');g.locator('.st[data-id="100"] .av').click();g.wait_for_selector('.prof h2');shot('5prof')
    # 投稿・投稿と返信・メディアの切り替え。位置は動かず、更新しても選んだまま
    ids=lambda:g.evaluate("[...document.querySelectorAll('.pbox .st')].map(e=>e.dataset.id).join()")
    g.wait_for_selector('.pbox .st');assert ids()=='40,39' and g.get_attribute('.pbox','class') and g.get_attribute('section:not([hidden])>.seg [data-k=p]','aria-pressed')=='true',ids()
    PS='section:not([hidden])>.seg ';g.evaluate('scrollTo(0,300)');y1=g.evaluate('scrollY');assert y1>100
    for k,want in(('r','41,40,39'),('m','43'),('p','40,39'),('m','43')):g.click(PS+f'[data-k={k}]');g.wait_for_function("w=>[...document.querySelectorAll('.pbox .st')].map(e=>e.dataset.id).join()===w",arg=want);assert g.evaluate('scrollY')==y1 and g.locator(PS+'[aria-pressed=true]').get_attribute('data-k')==k
    shot('25pmedia');g.evaluate('scrollTo(0,0)');g.click('#reload');g.wait_for_timeout(400);assert ids()=='43' and not g.locator('.prof .key').count()
    # メディアだけの返事が来ない・失敗するときは、ふつうの投稿から画像つきを拾う（ブーストは入れない）。見つからなければ続きを探すボタン
    hang[:]=['some'];g.click('#reload');g.wait_for_selector('.pbox .st[data-id="997"]',timeout=12000);g.wait_for_timeout(500);assert ids()=='997',ids()
    hang[:]=['err'];g.click('#back');g.wait_for_timeout(300);g.locator('.st[data-id="100"] .av').click();g.wait_for_selector('.prof h2');g.click(PS+'[data-k=m]');g.wait_for_selector('.pbox .st[data-id="985"]');assert ids().split(',')[:2]==['997','994'] and g.locator('.pbox .spinner:visible').count()==0,ids();errs[:]=[e for e in errs if '503' not in e]
    hang[:]=['none'];g.click('#reload');g.wait_for_selector('.pbox button:text("さらに前を探す")');n=len(log);g.wait_for_timeout(500);assert len(log)==n;g.click('.pbox button:text("さらに前を探す")');g.wait_for_timeout(600);g.click('.pbox button:text("さらに前を探す")');g.wait_for_selector('.pbox .note:has-text("画像つきの投稿がありません")');hang.clear()
    # 鍵アカウントには鍵マーク
    B['locked']=True;g.click('#reload');g.wait_for_selector('.prof .key');shot('26key');B['locked']=False
    # 背景画像: 横幅いっぱい、アイコンが下の端に重なる。決めていない人と読めないときは出さない
    H0,V0=g.locator('.prof .hd').bounding_box(),g.locator('.prof .av').bounding_box();assert H0['x']==0 and H0['width']==390 and abs(H0['height']-130)<1 and V0['y']<H0['y']+H0['height']<V0['y']+V0['height'],(H0,V0)
    for u in('https://pawoo.net/headers/original/missing.png','https://pawoo.net/broken.png'):
        B['header']=B['header_static']=u;g.click('#back');g.wait_for_timeout(300);g.locator('.st[data-id="100"] .av').click();g.wait_for_selector('.prof h2');g.wait_for_timeout(300);assert not g.locator('.prof .hd').count(),u
    assert not any(x[1].endswith('missing.png') for x in log if isinstance(x,tuple));B['header']=B['header_static']='https://pawoo.net/i/8.svg';g.click('#back');g.wait_for_timeout(300)
    # compose with image
    g.click('.toot');g.fill('#txt','こんにちは https://example.com/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa');print('cnt',g.inner_text('#cnt'),g.input_value('#vis'))
    g.set_input_files('#file',dict(name='a.png',mimeType='image/png',buffer=(OUT/'1login.png').read_bytes()));g.wait_for_selector('.up');shot('6comp')
    g.click('#send');g.wait_for_selector('.st[data-id="200"]');assert not g.locator('dialog[open]').count();shot('7posted')
    g.locator('.st[data-id="100"] [aria-label^=返信]').click();print('reply',g.input_value('#txt'));g.go_back();g.wait_for_timeout(200);assert not g.locator('dialog[open]').count()
    g.locator('.st[data-id="100"] .md button').click();shot('8zoom');assert not g.locator('#view .num').count();g.click('#view button');g.wait_for_timeout(200)
    # 複数画像: 押した画像から開き、横スクロールで切り替わる。閉じるボタンに枠を出さない
    g.locator('.st[data-id="92"] .md button').nth(1).click();g.wait_for_timeout(300);num=lambda:g.inner_text('#view .num');assert num()=='2 / 3',num()
    assert g.evaluate("getComputedStyle(document.querySelector('#view button')).outlineStyle")=='none' and g.evaluate("document.activeElement.className")=='strip'
    B0=g.locator('#view .strip').bounding_box();assert B0['x']==0 and B0['width']==390,B0
    cdp=c.new_cdp_session(g);T=lambda t,x=None:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if x is None else [dict(x=x,y=400)]))
    def swipe(d):
        x=195-d/2;T('touchStart',x)
        for i in range(1,11):T('touchMove',x+d*i/10);g.wait_for_timeout(16)
        T('touchEnd');g.wait_for_timeout(700)
    swipe(-250);assert num()=='3 / 3',num();shot('17swipe');swipe(250);swipe(250);assert num()=='1 / 3',num();g.keyboard.press('ArrowRight');g.wait_for_timeout(700);assert num()=='2 / 3',num()
    g.click('#view button');g.wait_for_timeout(200)
    # 上下と、隣に画像がない向きに引くと閉じる。少しだけなら閉じない。後ろは動かない
    def pull(dx,dy,ms=16,name=None):
        P=lambda t,k=None:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if k is None else [dict(x=195-dx/2+dx*k,y=400+dy*k)]))
        P('touchStart',0)
        for i in range(1,11):P('touchMove',i/10);g.wait_for_timeout(ms)
        if name:shot(name)
        P('touchEnd');g.wait_for_timeout(400)
    is_open=lambda:g.locator('#view[open]').count()==1
    def view(i,n=92):g.locator(f'.st[data-id="{n}"] .md button').nth(i).click();g.wait_for_timeout(450);return g.evaluate('scrollY')
    for i,dx,dy,name in((1,30,200,'18pull'),(1,30,-200,'19up'),(0,200,20,None),(2,-200,20,'20last'),(0,0,-200,None),(2,0,200,None)):
        y0=view(i);assert num()==f'{i+1} / 3' and y0>100;assert g.evaluate("getComputedStyle(document.querySelector('#view')).backgroundColor")=='rgba(0, 0, 0, 0.89)'
        pull(dx*.3,dy*.3,40);assert is_open() and num()==f'{i+1} / 3' and g.evaluate("document.querySelector('#view .strip').style.transform")=='',(i,dx,dy)
        pull(dx,dy,name=name);assert not is_open() and g.evaluate('scrollY')==y0 and g.locator('#me').is_visible() and not g.locator('.focus').count(),(i,dx,dy,g.evaluate('scrollY'),y0)
    y0=view(0);pull(-250,0);assert is_open() and num()=='2 / 3';pull(-250,0);assert num()=='3 / 3';pull(250,0);assert is_open() and num()=='2 / 3' and g.evaluate('scrollY')==y0;g.click('#view button');g.wait_for_timeout(200)
    for dx in(200,-200):view(0,100);pull(dx,0);assert not is_open(),dx
    assert not g.locator('dialog[open]').count()
    # 部品: 押せる範囲は44以上、メニューは画面内でボタンのそば、赤い印に件数
    g.evaluate('scrollTo(0,0)');assert g.get_attribute('#nav .new','data-n')=='5'
    small=g.evaluate("[...document.querySelectorAll('#top button,#nav button,.act button,.btn,.pill,.seg button')].filter(e=>e.offsetParent&&(e.offsetWidth<44||e.offsetHeight<(e.closest('.seg')?40:44))).map(e=>e.outerHTML.slice(0,80))");assert not small,small
    def menu(sel,i=0):
        g.locator(sel).nth(i).click();g.wait_for_timeout(250);b=g.locator('#menu').bounding_box();assert b['x']>=8 and b['x']+b['width']<=382 and b['y']>=12 and b['y']+b['height']<=832,b;shot('22menu%d'%i);g.mouse.click(385,5);g.wait_for_timeout(200);assert not g.locator('dialog[open]').count()
    menu('#menuB');menu('.st [aria-label=その他]',0);menu('.st [aria-label=その他]',3)
    # 書きかけの返信は、閉じる前に確認する。キャンセルなら残り、破棄なら閉じる
    g.locator('.st[data-id="100"] [aria-label^=返信]').click();g.type('#txt','途中');g.click('#compose .x');g.wait_for_selector('#ask .del');shot('23ask');g.click('#ask [data-close]');g.wait_for_timeout(200);assert g.locator('#compose[open]').count()==1 and '途中' in g.input_value('#txt') and not g.locator('#ask[open]').count()
    g.click('#cwb');assert g.is_visible('#cwt') and g.get_attribute('#cwb','aria-pressed')=='true';g.fill('#cwt','注意');shot('24reply');g.click('#compose .cl button');assert g.input_value('#cwt')=='' and not g.is_visible('#compose .cl button')
    g.go_back();g.click('#ask .del');g.wait_for_timeout(300);assert not g.locator('dialog[open]').count() and g.locator('#me').is_visible()
    # 投稿画面は上の部分を下に引くと閉じる
    g.click('.toot');g.wait_for_timeout(300);hy=60
    for t,y in[('touchStart',hy)]+[('touchMove',hy+i*20) for i in range(1,11)]+[('touchEnd',None)]:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if y is None else [dict(x=195,y=y)]));g.wait_for_timeout(16)
    g.wait_for_timeout(400);assert not g.locator('dialog[open]').count()
    # 検索は入力の途中でも結果が出る
    g.click('#menuB');g.click('#menu button:text("検索")');g.fill('#q','雨');g.wait_for_selector('.tag');assert 'resolve=false' in [x[2] for x in log if isinstance(x,tuple) and x[1]=='/api/v2/search'][-1];g.click('.find .cl button');assert g.locator('.tag').count()==0;g.click('#back');g.wait_for_timeout(300)
    g.locator('.st[data-id="200"] [aria-label=その他]').click();g.click('text=投稿を削除');g.click('text=削除する');g.wait_for_selector('.st[data-id="200"]',state='detached')
    g.click('#menuB');g.click('#menu button:text("検索")');g.wait_for_selector('#q');g.fill('#q','雨');g.press('#q','Enter');g.wait_for_selector('.tag');shot('9search');g.click('.tag');g.wait_for_timeout(300);assert g.inner_text('#top h1')=='#雨'
    g.click('[data-t=home]');g.wait_for_timeout(300);g.locator('.st .tm').first.click();g.wait_for_selector('.focus');g.click('[data-t=local]');g.wait_for_timeout(400);g.locator('main section:not([hidden]) .st .tm').first.click();g.wait_for_selector('.focus');g.click('#done');g.wait_for_timeout(300);assert g.locator('#me').is_visible() and g.get_attribute('[data-t=local]','aria-current')=='page'
    g.click('[data-t=bell]');g.wait_for_selector('.nh');shot('10bell');assert 'object' not in g.inner_text('.nsec') and g.locator('.nh .emo').count()==3;g.locator('.nt .bm').first.click();g.wait_for_timeout(200);assert g.locator('.nt').first.locator('.nh').count()==1;g.click('.seg [data-k=r]');g.wait_for_timeout(400);assert g.locator('.nsec .nt').count()==1;shot('15rep');g.click('.seg [data-k=a]');g.evaluate('scrollTo(0,150)');y0=g.evaluate('scrollY');g.locator('.nt .who').nth(1).click();g.wait_for_selector('.focus');assert not g.locator('.prof').count();assert g.inner_text('#back')=='通知';shot('16back');g.click('#back');g.wait_for_timeout(300);assert g.is_visible('.nsec') and g.evaluate('scrollY')==y0,(y0,g.evaluate('scrollY'));g.evaluate('scrollTo(0,0)');g.wait_for_timeout(300);g.locator('.nt .sub').first.click();g.wait_for_selector('.prof h2');g.click('#back');g.wait_for_timeout(300);assert g.locator('#nav .new').count()==0
    [(g.click(f'[data-t={k}]'),g.wait_for_selector('main section:not([hidden]) .st')) for k in ('local','media','fed','dm')];g.click('#menuB');shot('12menu');g.click('#menu button:text("お気に入り")');g.wait_for_selector('main section:not([hidden]) .st');g.click('#back');g.wait_for_timeout(200)
    g.click('[data-t=home]');n=g.locator('.st').count();posted.insert(0,st(300));g.evaluate('scrollTo(0,0)');g.click('#live');g.click('#live');g.wait_for_selector('.st[data-id="300"]')
    posted.insert(0,st(301));g.click('#live');g.click('#reload');g.wait_for_selector('.st[data-id="301"]');g.wait_for_function("!document.querySelector('#reload').disabled");g.wait_for_timeout(300)
    g.emulate_media(color_scheme='dark');shot('11dark');print('wide',g.evaluate('document.documentElement.scrollWidth'))
    g.reload();g.wait_for_selector('.st');g.click('#menuB');g.click('#menu >> text=ログアウト');g.click('#ask .del');g.wait_for_selector('#login:visible');print(g.evaluate('Object.keys(localStorage)'))
    print('pwn',g.evaluate('window.pwn'));print([l for l in log if isinstance(l,dict)],any('revoke' in str(l) for l in log));[r.abort() for r in mute];print('errs',errs);b.close()
