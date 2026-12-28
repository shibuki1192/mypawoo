# 長いトゥートの折りたたみと、アンケートの選択肢の上限
src=open(__import__('pathlib').Path(__file__).with_name('test_compose.py')).read().split('def handle(r)')[0];exec(src)
P=lambda n,w='長い文です。':'<p>'+(w*n)[:n]+'</p>'
KEN=dict(HANA,id='3',acct='ken@example.com',username='ken',display_name='けん')
POLL=dict(id='1',options=[dict(title='あ',votes_count=1),dict(title='い',votes_count=3)],votes_count=4,voters_count=4,multiple=False,expired=False,voted=False,expires_at=None,emojis=[])
HOME=[toot(60,P(2000)),toot(59,'<p>短い</p>'),toot(58,'<p>'+'<br>'.join('%d行目'%i for i in range(30))+'</p>'),toot(57,'<p>'+'<br>'.join('%d行目'%i for i in range(12))+'</p>'),
  toot(56,P(2000),spoiler_text='注意'),toot(55,P(800),poll=POLL,media_attachments=[IMG]),toot(54,P(1500,'hello world, this is a long post. '))]+[toot(53-i,P(900)) for i in range(8)]
held=[];polls=dict(max_options=16,max_characters_per_option=80);asks=[];state=dict(ok=True)
def handle(r):
    q=r.request;p=urlparse(q.url).path;H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=H)
    def j(d,s=200):r.fulfill(status=s,headers=H,content_type='application/json',body=json.dumps(d))
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body=SVG)
    if p=='/api/v1/instance':asks.append(1);return held.append(lambda:j(dict(configuration=dict(polls=polls)))) if state['ok']=='wait' else j(dict(configuration=dict(polls=polls))) if state['ok'] else j({},503)
    if p=='/api/v1/timelines/home':return j([] if 'since_id' in q.url else HOME)
    if p=='/api/v1/notifications':return j([dict(id='9',type='mention',created_at='2026-12-26T10:00:00Z',account=KEN,status=toot(80,P(1000),account=KEN))])
    m=re.match(r'/api/v1/statuses/(\d+)(/\w+)?$',p)
    if m:
        s=next((x for x in HOME if x['id']==m[1]),None)
        return j(dict(ancestors=[],descendants=[toot(90,P(1000))]) if m[2]=='/context' else dict(s,favourited=True) if m[2]=='/favourite' else s)
    if p=='/api/v1/statuses':sent.append(json.loads(q.post_data));return j(toot(900,'',account=A))
    return j([])
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read',max=500,vis='public',stream='wss://pawoo.net',me=dict(id='1',acct='watashi',name='わたし',avatar='https://pawoo.net/i.svg'))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP',timezone_id='Asia/Tokyo');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html.replace('function rows(','window.rows=rows;function rows(',1)))
    c.add_init_script("if(!localStorage['potsuri.session'])localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and '503' not in m.text and errs.append(m.text))
    shot=lambda n:(g.wait_for_timeout(300),g.screenshot(path=OUT/f'{n}.png'));wait=lambda n=300:g.wait_for_timeout(n);st=lambda i:f'.st[data-id="{i}"]'
    H=lambda s:g.locator(s+' .tx').first.bounding_box()['height'];has=lambda i:g.locator(st(i)+' .unfold').count()
    g.goto('https://app.test/');g.wait_for_selector(st(60));shot('l1home')
    # 15行を超えるものだけ折りたたむ。注意書きは自分で開くので、中は折りたたまない
    assert [has(i) for i in range(60,53,-1)]==[1,0,1,0,0,1,1],[has(i) for i in range(60,53,-1)]
    assert H(st(60))==210 and H(st(58))==210 and g.is_visible(st(55)+' .poll') and g.is_visible(st(55)+' .md')
    g.click(st(56)+' .cw');assert H(st(56))>1000
    assert g.evaluate("[...document.querySelectorAll('.unfold')].every(e=>e.offsetWidth>=44&&e.offsetHeight>=44)")
    # その場で開く（トゥート画面には移らず、上の位置も動かない）。お気に入りを押しても開いたまま
    g.evaluate('scrollTo(0,0)');wait();y=g.locator(st(60)).bounding_box()['y'];g.click(st(60)+' .unfold');wait();assert H(st(60))>1500 and not has(60) and not g.query_selector('.focus') and g.locator(st(60)).bounding_box()['y']==y
    g.click(st(60)+' .fav');g.wait_for_selector(st(60)+' .fav[aria-pressed=true]');assert H(st(60))>1500 and not has(60)
    g.click(st(58)+' .fav');g.wait_for_selector(st(58)+' .fav[aria-pressed=true]');assert H(st(58))==210 and has(58)
    # 本文を押すとトゥート画面。そこでは返信も含めて全部見せる
    g.click(st(58)+' .tx');g.wait_for_selector(st(90));assert not g.locator('.focus .unfold').count() and not has(90) and H(st(90))>800;g.click('#done');wait()
    # 通知でも折りたたむ
    g.click('#nav button:has-text("通知")');g.wait_for_selector('.nt .unfold');shot('l2bell');assert H('.nt')==210;g.click('#nav button:has-text("ホーム")');wait()
    # 行数の見積もりは、実際の高さと大きくずれない
    d=g.evaluate("""()=>{const out=[],s=document.querySelector('.st[data-id="59"] .tx');for(const w of ['長い文です。','hello world ','日本語とEnglishまじり '])for(let n=1;n<60;n+=7){s.innerHTML='<p>'+w.repeat(n)+'</p><p>おわり</p>';out.push([rows(s,(innerWidth-86)/14),s.offsetHeight/21])}return out}""")
    assert all(abs(x-y)<=max(1.5,y*.15) for x,y in d),d
    # アンケート: 選択肢はサーバーの上限まで増やせる。聞くのは最初の1回だけ
    n=len(asks);g.click('.toot');g.click('#pollb');wait();add=g.locator('#pollp .pill:has-text("選択肢を追加")')
    for i in range(14):assert add.is_visible(),i;add.click()
    assert g.locator('.po input').count()==16 and not add.is_visible() and g.evaluate("document.querySelector('.po input').maxLength")==80 and len(asks)==n+1,len(asks)
    g.locator('.po button').last.click();assert add.is_visible();add.click()
    g.fill('#txt','どれ？')
    for i in range(16):g.locator('.po input').nth(i).fill('案%d'%i)
    shot('l3poll');g.click('#send');g.wait_for_selector('#compose[open]',state='detached');wait();assert len(sent[-1]['poll']['options'])==16,sent[-1]
    # 上限を聞けないときは、どのサーバーでも使える4つまで
    state['ok']=False;g.reload();g.wait_for_selector(st(60));g.click('.toot');g.click('#pollb');wait()
    add.click();add.click();assert g.locator('.po input').count()==4 and not add.is_visible()
    # 打っている途中で上限が分かっても、入力欄は作り直さない
    state['ok']='wait';g.reload();g.wait_for_selector(st(60));g.click('.toot');g.click('#pollb');wait();add.click();add.click();assert not add.is_visible()
    x=g.locator('.po input').first;x.fill('あ');g.evaluate("document.activeElement.dataset.k=1");assert len(held)==1;held[0]();wait()
    assert add.is_visible() and g.evaluate("document.activeElement.dataset.k==='1'&&document.activeElement.value==='あ'")
    print('errs',errs)
