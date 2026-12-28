# 通知がすぐ届くか: 合図（WebSocket）、画面上のお知らせ、通知の一覧、つなぎ直し
src=open(__import__('pathlib').Path(__file__).with_name('test_main.py')).read().split('with sync_playwright')[0];exec(src)
notes=[dict(id=str(i),type='favourite',account=B,status=st(96,account=A)) for i in range(99,79,-1)];socks=[];asked=[]
def h3(r):
    q=r.request;u=urlparse(q.url);qs=parse_qs(u.query)
    H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
    if q.method=='GET' and u.path=='/api/v1/instance':return r.fulfill(headers=H,content_type='application/json',body='{"urls":{"streaming_api":"wss://stream.pawoo.net"}}')
    if q.method=='GET' and u.path=='/api/v1/notifications':
        asked.append(u.query);d=[n for n in notes if int(n['id'])>int(qs.get('since_id',['0'])[0])]
        if 'types[]' in qs:d=[n for n in d if n['type'] in qs['types[]']]
        return r.fulfill(headers=H,content_type='application/json',body=json.dumps(d[:int(qs['limit'][0])]))
    return handle(r)
def add(t='favourite',ring=True,text='猫の絵を描いた'):
    i=str(int(notes[0]['id'])+1);notes.insert(0,dict(id=i,type=t,account=B,status=None if t=='follow' else st(96,account=A,content='<p>'+text+'</p>')))
    if ring:socks[-1].send(json.dumps(dict(stream=['user:notification'],event='notification',payload='{}')))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP');g=c.new_page();errs=[];g.set_default_timeout(4000)
    g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append(m.text))
    c.route('https://pawoo.net/**',h3);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html));c.route_web_socket(re.compile('^wss:'),lambda w:socks.append(w))
    pop='#pop:popover-open';count=lambda:g.get_attribute('#nav [data-t=bell]','data-n');shut=lambda:(g.evaluate("document.querySelector('#pop').hidePopover()"))
    until=lambda f:next((1 for _ in range(60) if f() or g.wait_for_timeout(50)),0) or (_ for _ in ()).throw(AssertionError('届かない'))
    g.goto('https://app.test/');g.click('#lf .btn');g.wait_for_selector('.st');until(lambda:socks);g.wait_for_timeout(300)
    assert socks[0].url=='wss://stream.pawoo.net/api/v1/streaming/?stream=user:notification',socks[0].url
    # 開いた直後は、前からある通知を出さない
    assert not g.locator(pop).count() and count()=='20'
    # いいねの合図が来たら、30秒待たずに出る
    g.click('[data-t=bell]');g.wait_for_selector('.nt');assert count()=='0';g.click('[data-t=home]')
    add();g.wait_for_selector(pop);assert g.get_attribute('#pop img.pi','src')==B['avatar_static'] and 'お気に入りに登録' in g.inner_text('#pop') and '猫の絵' in g.inner_text('#pop') and count()=='1'
    g.wait_for_timeout(400);g.screenshot(path=OUT/'n1pop.png');B1=g.locator('#pop').bounding_box();assert B1['x']>=8 and B1['x']+B1['width']<=385 and B1['height']>=44,B1
    # 押すと通知が開き、前に開いた一覧にも新着が入っている
    g.click('#pop button');g.wait_for_timeout(200);assert g.get_attribute('[data-t=bell]','aria-current')=='page' and '猫の絵' in g.locator('.nt').first.inner_text() and count()=='0' and not g.locator(pop).count()
    # 「返信」を選んだままほかのタブを読んでいて、お知らせを押したときは、「すべて」の一番上が開く。読んでいたタブの位置は変わらない
    g.click('.seg [data-k=r]');g.wait_for_timeout(200);g.click('[data-t=home]');g.evaluate('scrollTo(0,600)');add(text='途中のお知らせ');g.click('#pop button');g.wait_for_timeout(300);assert g.get_attribute('.seg [data-k=a]','aria-pressed')=='true' and g.evaluate('scrollY')==0 and '途中のお知らせ' in g.locator('.nt').first.inner_text();g.click('[data-t=home]');assert g.evaluate('scrollY')==600;g.click('[data-t=bell]')
    # 通知を見ている間は、一覧の上にそのまま足される
    n=g.locator('.nt').count();add('mention');until(lambda:g.locator('.nt').count()==n+1);assert not g.locator(pop).count() and count()=='0'
    # 読んでいる途中なら動かさず、ボタンで知らせる
    g.evaluate('scrollTo(0,600)');add('follow');g.wait_for_selector('.nsec .fresh:visible');assert g.locator('.nt').count()==n+1 and count()=='1';g.evaluate("document.querySelector('.nsec .fresh').click()");until(lambda:g.locator('.nt').count()==n+2);assert count()=='0' and g.evaluate('scrollY')==0
    # 投稿画面を開いている間は待ち、閉じたら出る。まとめて届いたら件数を出す
    g.click('[data-t=home]');g.click('.toot');add();add('reblog');g.wait_for_timeout(500);assert not g.locator(pop).count();g.go_back();g.wait_for_selector(pop);assert 'ほかにも新しい通知が1件' in g.inner_text('#pop');g.wait_for_timeout(300);g.screenshot(path=OUT/'n2pop.png')
    # 上に払うと消える。放っておいても消える
    cdp=c.new_cdp_session(g)
    for t,y in(('touchStart',50),('touchMove',35),('touchMove',15),('touchMove',5),('touchEnd',None)):cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if y is None else [dict(x=200,y=y)]))
    g.wait_for_timeout(200);assert not g.locator(pop).count() and g.get_attribute('[data-t=home]','aria-current')=='page'
    add();g.wait_for_selector(pop);g.wait_for_selector(pop,state='detached',timeout=8000)
    # 切れたらつなぎ直し、その間に届いた分も出る
    k=len(socks);add(ring=False,text='切断中');socks[-1].close();g.wait_for_selector(pop,timeout=9000);assert len(socks)==k+1 and '切断中' in g.inner_text('#pop');shut()
    # 画面を離れたら切り、戻ったらつなぎ直してすぐ確認する
    hide=lambda v:g.evaluate("v=>{Object.defineProperty(document,'hidden',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}",v)
    hide(True);add(ring=False,text='留守中');q0=len(asked);g.wait_for_timeout(300);assert len(asked)==q0;hide(False);g.wait_for_selector(pop);assert '留守中' in g.inner_text('#pop');until(lambda:len(socks)==k+2)
    # ログアウトしたらつながない
    shut();k=len(socks);g.click('#menuB');g.click('#menu >> text=ログアウト');g.click('#ask .del');g.wait_for_selector('#login:visible');g.wait_for_timeout(3500);assert len(socks)==k
    print('errs',errs);b.close()
