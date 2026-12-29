# 一番上で下に引っ張ると更新されるか
src=open(__import__('pathlib').Path(__file__).with_name('test_main.py')).read().split('with sync_playwright')[0];exec(src)
down=[False];late=[0]
def h4(r):
    if urlparse(r.request.url).path=='/api/v1/timelines/home' and 'since_id' not in r.request.url:
        if down[0]:return r.fulfill(status=503,headers={'Access-Control-Allow-Origin':'*'},content_type='application/json',body='{}')
        if late[0]:g.wait_for_timeout(late[0])
    return handle(r)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP');g=c.new_page();errs=[];g.set_default_timeout(4000)
    g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and '503' not in m.text and errs.append(m.text))
    c.route('https://pawoo.net/**',h4);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    g.goto('https://app.test/');g.click('#lf .btn');g.wait_for_selector('.st');g.wait_for_timeout(400);cdp=c.new_cdp_session(g)
    def drag(dx,dy,name=None,y0=300):
        P=lambda t,k=None:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if k is None else [dict(x=150+dx*k,y=y0+dy*k)]))
        P('touchStart',0)
        for i in range(1,11):P('touchMove',i/10);g.wait_for_timeout(16)
        if name:g.screenshot(path=OUT/f'{name}.png')
        P('touchEnd')
    H=lambda:g.evaluate("document.querySelector('#ptr').offsetHeight");shown=lambda i:g.locator(f'.st[data-id="{i}"]').count()
    asked=lambda p='/api/v1/timelines/home':sum(1 for x in log if isinstance(x,tuple) and x[1]==p and 'since_id' not in x[2] and 'max_id' not in x[2])
    idle=lambda:next((1 for _ in range(80) if H()==0 or g.wait_for_timeout(50)),0) or (_ for _ in ()).throw(AssertionError('印が消えない'))
    # 上のバーは画面に固定し、一覧はそのすぐ下から始まる。途中まで進んでも、引っ張っている間も動かない
    top=lambda:g.evaluate("(()=>{const r=document.querySelector('#top').getBoundingClientRect();return[r.top,r.left,r.width,r.bottom]})()")
    t0=top();assert t0[:3]==[0,0,393] and g.evaluate("getComputedStyle(document.querySelector('#top')).position")=='fixed' and g.evaluate("document.querySelector('#main').getBoundingClientRect().top")==t0[3],t0
    g.evaluate('scrollTo(0,600)');g.wait_for_timeout(100);assert top()==t0;g.evaluate('scrollTo(0,0)');g.wait_for_timeout(100)
    g.evaluate("window.tops=[];document.addEventListener('touchmove',()=>tops.push(document.querySelector('#top').getBoundingClientRect().top))");drag(0,60);g.wait_for_timeout(300);assert g.evaluate('tops.length>5&&tops.every(x=>x===0)') and top()==t0
    # 引っ張って離すと更新され、待つ間も今の一覧は残る。トゥートは開かない
    n=asked();posted.insert(0,st(300));late[0]=600;drag(0,150,'p1pull');g.wait_for_timeout(250);assert H()==50 and shown(100)==1 and shown(300)==0;g.screenshot(path=OUT/'p2load.png')
    g.wait_for_selector('.st[data-id="300"]');idle();late[0]=0;assert asked()==n+1 and shown(100)==1 and not g.locator('.focus').count() and g.evaluate('scrollY')==0
    # 入れ替えたあとも続きを読み込める
    g.evaluate('scrollTo(0,99999)');g.wait_for_selector('.st[data-id="69"]')
    # 途中から引いたとき、少しだけのとき、横や上のときは更新しない
    n=asked();g.evaluate('scrollTo(0,600)');drag(0,150);g.wait_for_timeout(500);assert asked()==n and H()==0
    g.evaluate('scrollTo(0,0)');g.wait_for_timeout(200)
    for dx,dy in((0,60),(200,60),(0,-150)):
        g.evaluate('scrollTo(0,0)');g.wait_for_timeout(100);drag(dx,dy);g.wait_for_timeout(500);assert asked()==n and H()==0,(dx,dy)
    # 失敗したら一覧はそのままで、理由を出す
    g.evaluate('scrollTo(0,0)');g.wait_for_timeout(300);k=g.locator('.st').count();down[0]=True;drag(0,150);g.wait_for_selector('#toast:popover-open');idle();assert g.locator('.st').count()==k;down[0]=False
    # 待つ間に読み進めたら、位置を動かさずボタンで知らせる
    posted.insert(0,st(301));late[0]=700;drag(0,150);g.wait_for_timeout(100);g.evaluate('scrollTo(0,900)');g.wait_for_selector('.fresh:not([hidden])',state='attached');idle();late[0]=0;assert shown(301)==0 and g.evaluate('scrollY')>800
    # 更新中にほかのタブへ移ったら印を消す
    g.evaluate('scrollTo(0,0)');g.wait_for_timeout(200);late[0]=700;drag(0,150);g.click('[data-t=local]');g.wait_for_timeout(400);assert H()==0;g.wait_for_timeout(600);late[0]=0
    # ほかのタブとプロフィールでも使える。トゥート画面では使わない
    for t,p in(('local','/api/v1/timelines/public'),('bell','/api/v1/notifications'),('dm','/api/v1/conversations')):
        g.click(f'[data-t={t}]');g.wait_for_selector('main section:not([hidden]) .st');g.wait_for_timeout(300);n=asked(p);drag(0,150,'p3'+t);g.wait_for_timeout(200);idle();assert asked(p)>n,t;assert g.locator('main section:not([hidden]) .st').count()
    g.click('[data-t=home]');g.wait_for_timeout(300);g.evaluate('scrollTo(0,0)');g.locator('.st .av').first.click();g.wait_for_selector('.prof h2');g.wait_for_timeout(300);p='/api/v1/accounts/2/statuses';n=asked(p);drag(0,150);g.wait_for_timeout(200);idle();assert asked(p)==n+2 and g.locator('.prof h2').count()==1
    g.click('#back');g.wait_for_timeout(300);g.locator('.st .tm').first.click();g.wait_for_selector('.focus');g.wait_for_timeout(300);g.evaluate('scrollTo(0,0)');drag(0,150);g.wait_for_timeout(100);assert H()==0
    print('errs',errs);b.close()
