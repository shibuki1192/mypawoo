src=open(__import__('pathlib').Path(__file__).with_name('test_main.py')).read().split('with sync_playwright')[0];exec(src)
A2=acc(7,'betsu');bad=set();seenreq=[]
def h2(r):
    q=r.request;u=urlparse(q.url);tok=q.headers.get('authorization','');seenreq.append((u.netloc,u.path,tok,u.query))
    H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=H)
    if u.netloc in bad and u.path.startswith('/api') :return r.fulfill(status=401,headers=H,body='{}')
    if u.netloc!='pawoo.net':
        if u.path=='/oauth/token':return r.fulfill(headers=H,content_type='application/json',body='{"access_token":"T2"}')
        if u.path.startswith('/api') and u.path not in('/api/v1/instance','/api/v1/apps'):assert tok=='Bearer T2',(u.path,tok)
        if u.path.endswith('verify_credentials'):return r.fulfill(headers=H,content_type='application/json',body=json.dumps(A2))
        if u.path=='/api/v1/timelines/home':return r.fulfill(headers=H,content_type='application/json',body=json.dumps([st(555,account=A2)]))
        if tok:q.headers['authorization']='Bearer T';
        class Q:
            method=q.method;url=q.url;headers={**q.headers,'authorization':'Bearer T'};post_data=q.post_data if q.method=='POST' and 'json' in q.headers.get('content-type','') else None
        class R:
            request=Q;fulfill=r.fulfill
        return handle(R)
    return handle(r)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=760),device_scale_factor=1.5,locale='ja-JP');g=c.new_page();g.set_default_timeout(6000);errs=[];g.on('pageerror',lambda e:errs.append(str(e)))
    for h in('pawoo.net','mstdn.example'):c.route(f'https://{h}/**',h2)
    c.route_web_socket(re.compile('^wss:'),lambda w:None)
    cur=[html]
    c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=cur[0]))
    g.goto('https://app.test/');g.click('#lf .btn');g.wait_for_selector('.st');g.click('.toot');g.fill('#txt','下書きA');g.go_back()
    cur[0]=html;g.reload();g.wait_for_selector('.st');print('migrated',g.evaluate("Object.keys(localStorage).sort()"))
    g.click('#me');g.click('text=アカウントを追加');g.wait_for_timeout(300);g.screenshot(path=OUT/'a1.png');g.click('#cancel');g.wait_for_selector('.st')
    g.click('#me');g.click('text=アカウントを追加');g.fill('#host','mstdn.example');g.click('#lf .btn');g.wait_for_selector('.st[data-id="555"]');assert 'mstdn.example' in g.inner_text('#me')
    g.click('#me');g.wait_for_timeout(200);g.screenshot(path=OUT/'a2.png');assert g.evaluate("[...document.querySelectorAll('button,input,textarea,a,[tabindex]')].every(e=>{e.focus({focusVisible:true});return getComputedStyle(e).outlineStyle=='none'})");assert g.locator('#accs .ac').count()==3 and g.get_attribute('#me','aria-expanded')=='true';g.mouse.click(200,30);g.wait_for_timeout(200);assert not g.locator('dialog[open]').count() and g.get_attribute('#me','aria-expanded')=='false';g.click('#me');g.click('#accs [aria-label=自分のプロフィール]');g.wait_for_selector('.prof h2');g.click('#back');g.wait_for_timeout(200);g.click('#me');g.click('#accs [aria-label=このアカウントの設定]');g.wait_for_selector('#menu >> text=サーバーの設定');g.mouse.click(200,600);g.wait_for_timeout(200)
    g.click('.toot');assert g.input_value('#txt')=='';g.fill('#txt','B');g.screenshot(path=OUT/'a3.png');g.click('#send');g.wait_for_timeout(500);print([x[:3] for x in seenreq if x[1]=='/api/v1/statuses'])
    g.click('#me');g.locator('#accs .go').first.click();g.wait_for_selector('.st[data-id="100"]');assert 'pawoo.net' in g.inner_text('#me');g.click('.toot');assert g.input_value('#txt')=='下書きA';g.go_back()
    g.reload();g.wait_for_selector('.st[data-id="100"]')
    g.click('#me');g.click('text=アカウントを追加');g.fill('#host','pawoo.net');g.click('#lf .btn');g.wait_for_selector('.st[data-id="100"]');print('force',any('force_login' in x[3] for x in seenreq),'n',g.evaluate("JSON.parse(localStorage['potsuri.accounts']).length"))
    bad.add('pawoo.net');g.click('#reload');g.wait_for_selector('.st[data-id="555"]');print(g.inner_text('#toast'));print(g.evaluate("JSON.parse(localStorage['potsuri.accounts']).length"))
    g.click('#menuB');g.click('#menu >> text=ログアウト');g.click('#ask .del');g.wait_for_selector('#login:visible');print(g.is_visible('#cancel'),g.evaluate("localStorage['potsuri.accounts']"),errs)
