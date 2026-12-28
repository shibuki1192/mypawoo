# 書いたものと読んでいる所を失わないか: 重ねた画面、送信中、新着が足されたとき。押しやすさと、無駄な読み込みをしないことも見る
src=open(__import__('pathlib').Path(__file__).with_name('test_main.py')).read().split('with sync_playwright')[0];exec(src)
TAG='とても長いハッシュタグの名前テスト';mine=dict(A);send=dict(wait=0,bad=False,talk=0);socks=[];many=[];chat=[[],[]]
NSFW=st(98,sensitive=True,media_attachments=[im(4),im(5)])
def put(**k):posted.insert(0,st(400+len(posted),**k));return posted[0]
def h7(r):
    q=r.request;u=urlparse(q.url);qs=parse_qs(u.query);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
    j=lambda d,s=200:r.fulfill(status=s,headers=H,content_type='application/json',body=json.dumps(d))
    if q.method=='POST' and u.path=='/api/v1/statuses':
        if send['wait']:g.wait_for_timeout(send['wait'])
        if send['bad']:return j(dict(error='送れませんでした'),500)
        b=json.loads(q.post_data);return j(put(account={k:v for k,v in mine.items() if k!='source'},content='<p>'+b['status']+'</p>',in_reply_to_id=b.get('in_reply_to_id')))
    if u.path=='/api/v1/statuses/98':return j(NSFW)
    if u.path.endswith('/context') and send['talk']:g.wait_for_timeout(send['talk'])
    if u.path=='/api/v1/statuses/92/context' and any(chat):return j(dict(ancestors=chat[0],descendants=chat[1]))
    if u.path in('/api/v1/instance','/api/v1/accounts/verify_credentials'):log.append((q.method,u.path,u.query))
    if u.path=='/api/v1/instance':return j(dict(urls=dict(streaming_api='wss://stream.pawoo.net'),configuration=dict(statuses=dict(max_characters=500))))
    if u.path.endswith('verify_credentials'):return j(mine)
    if u.path=='/api/v1/notifications':log.append((q.method,u.path,u.query));return j([])
    if u.path=='/api/v2/search':return j(dict(accounts=[],hashtags=[dict(name=TAG)],statuses=[]))
    if many and u.path=='/api/v1/timelines/home' and 'since_id' not in qs:log.append((q.method,u.path,u.query));return j(many.pop())
    return handle(r)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP');g=c.new_page();errs=[];g.set_default_timeout(5000)
    g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and not re.search('500|127.0.0.1',m.text) and errs.append(m.text))
    c.route('https://pawoo.net/**',h7);c.route_web_socket(re.compile('^wss://stream'),lambda w:socks.append(w.url));c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    main='main section:not([hidden])';row=lambda i:f'{main} .st[data-id="{i}"]';top=lambda i:g.locator(row(i)).bounding_box()['y'];read=lambda i:(g.locator(row(i)).evaluate('e=>scrollBy(0,e.getBoundingClientRect().top-300)'),g.wait_for_timeout(100),top(i))[-1];ls=lambda k:g.evaluate("k=>JSON.parse(localStorage['potsuri.'+k]||'null')",k)
    until=lambda f:next((1 for _ in range(80) if f() or g.wait_for_timeout(50)),0) or (_ for _ in ()).throw(AssertionError('終わらない'))
    asked=lambda p:sum(x[0]=='GET' and x[1]==p for x in log if isinstance(x,tuple));look=lambda:g.evaluate("dispatchEvent(new Event('online'))");said=lambda t:g.wait_for_selector(f'#toast:popover-open:text("{t}")')
    g.goto('https://app.test/');g.click('#lf .btn');g.wait_for_selector('.st');until(lambda:socks);g.wait_for_timeout(200)
    # 2回目からは、つなぐ先を聞かずに起動する。覚えた所につながらなかったら聞き直す
    log.clear();socks.clear();g.reload();g.wait_for_selector('.st');until(lambda:socks);g.wait_for_timeout(300);n=[x[1] for x in log if x[1].startswith('/api')];assert sorted(n)==['/api/v1/conversations','/api/v1/notifications','/api/v1/timelines/home'] and socks==['wss://stream.pawoo.net/api/v1/streaming/?stream=user:notification'],(n,socks)
    socks.clear();g.evaluate("()=>{const k='potsuri.session',s=JSON.parse(localStorage[k]);s.stream='wss://127.0.0.1:9';localStorage[k]=JSON.stringify(s)}");g.reload();g.wait_for_selector('.st');until(lambda:socks);assert asked('/api/v1/instance')==1 and [s.get('stream') for s in ls('accounts')]==['wss://stream.pawoo.net']
    # 重ねた画面は、中の空いた所を押しても閉じない（書きかけの入力が消えるため）。外側を押すと閉じる
    g.click('.toot');g.fill('#txt','本文');g.click('#tagb');g.fill('#sheet .form input','書きかけのタグ');g.wait_for_timeout(400);B1=g.locator('#sheet').bounding_box();g.mouse.click(200,B1['y']+B1['height']-12);g.wait_for_timeout(200);assert g.input_value('#sheet .form input')=='書きかけのタグ' and g.locator('#sheet[open]').count()==1
    g.mouse.click(200,max(4,B1['y']-20));g.wait_for_timeout(200);assert not g.locator('#sheet[open]').count() and g.input_value('#txt')=='本文',B1;g.fill('#txt','');g.click('#compose .x');g.wait_for_selector('#compose',state='hidden')
    # 一覧から返信しても、その一覧は読み直さない。後ろのホームには足され、戻ると読んでいた所のまま
    y=read(92);g.click('#menuB');g.click('#menu >> text=お気に入り');g.wait_for_selector(row(39));g.click(row(39)+' .act [aria-label^=返信]');g.type('#txt','お返事');k=asked('/api/v1/favourites');g.click('#send');said('投稿しました');g.wait_for_timeout(300);assert asked('/api/v1/favourites')==k and g.locator(main+' .st').count()==2;g.go_back();g.wait_for_selector(row(400));assert abs(top(92)-y)<1.5 and not g.locator(main+' .fresh:visible').count(),(y,top(92))
    # 送っている途中で投稿画面を閉じても、失敗したら書いたものを持って開き直す。送り終わるまで、次の投稿は書き始められない
    send.update(wait=600,bad=True);g.click(row(98)+' .act [aria-label^=返信]');g.type('#txt','大切な返信');g.click('#send');g.click('#compose .x');g.wait_for_selector('#compose',state='hidden');g.click('.toot');said('前の投稿を送っています');assert not g.locator('dialog[open]').count()
    g.wait_for_selector('#compose[open]');said('サーバーで問題が起きています');assert g.input_value('#txt')=='@hana 大切な返信' and g.inner_text('#compose h2')=='返信' and g.is_enabled('#send')
    # そのときほかの画面を開いていたら、下書きに入れる
    g.click('#send');g.click('#compose .x');g.wait_for_selector('#compose',state='hidden');g.click('#menuB');said('書いたものは下書きに保存しました');assert [d['text'] for d in ls('drafts:pawoo.net/1')]==['@hana 大切な返信'] and g.locator('#menu[open]').count()==1;g.go_back();g.wait_for_selector('#menu',state='hidden')
    # うまく送れたときは、閉じたまま。次の投稿は空から始まる
    send.update(bad=False);g.click('.toot');assert g.input_value('#txt')=='';g.type('#txt','ゆっくり送る');g.click('#send');g.click('#compose .x');said('投稿しました');g.wait_for_selector(row(401));assert not g.locator('dialog[open]').count();send.update(wait=0);g.click('.toot');assert g.input_value('#txt')=='';g.go_back();g.wait_for_selector('#compose',state='hidden')
    # 読んでいる途中で新着のボタンが出ても、自分の投稿が上に足されても、読んでいる所はずれない
    y=read(92);put();look();g.wait_for_selector(main+' .fresh:visible');assert abs(top(92)-y)<1.5 and '1件' in g.inner_text(main+' .fresh'),(y,top(92))
    g.click('.toot');g.type('#txt','途中で投稿');g.click('#send');said('投稿しました');g.wait_for_selector(row(403));assert abs(top(92)-y)<1.5 and not g.locator(main+' .fresh:visible').count(),(y,top(92))
    put();look();g.wait_for_selector(main+' .fresh:visible');g.click(main+' .fresh');assert g.evaluate('scrollY')==0 and g.locator(main+' .st').first.get_attribute('data-id')=='404'
    # 重ねた画面を開いている間に足されても、iPhoneがキーボードのために後ろの画面をずらしても、閉じたら読んでいた所のまま
    y=read(92);g.click('#menuB');put();look();g.wait_for_selector(main+' .fresh',state='attached');until(lambda:g.locator(main+' .fresh').is_visible());g.evaluate('scrollBy(0,250)');g.go_back();g.wait_for_selector('#menu',state='hidden');g.wait_for_timeout(200);assert abs(top(92)-y)<1.5,(y,top(92))
    # 動かしている間は待ち、止まってからボタンを出す（途中で位置を合わせると、動きがそこで止まるため）
    g.click(main+' .fresh');assert g.evaluate('scrollY')==0;y=read(92);put();g.evaluate("()=>{window.T=[];const b=document.querySelector('main section:not([hidden]) .fresh');new MutationObserver(()=>T.push(['button',performance.now()])).observe(b,{attributes:true});const t=performance.now(),go=()=>{scrollBy(0,2);if(performance.now()-t<900)setTimeout(go,30);else T.push(['stop',performance.now()])};go()}");look();g.wait_for_selector(main+' .fresh:visible');t=g.evaluate('T');assert [x[0] for x in t][:2]==['stop','button'] and t[1][1]-t[0][1]>100,t;y=read(92)
    # 会話を読み込む前に返信を開いて閉じても、押したトゥートの所にいる
    send.update(talk=500);y=top(92);g.click(row(92)+' .tm');g.click('.focus [aria-label^=返信]');g.wait_for_selector(row(60),state='attached');g.click('#compose .x');g.wait_for_selector('#compose',state='hidden');g.wait_for_timeout(200);assert g.evaluate("()=>{const r=document.querySelector('.focus').getBoundingClientRect();return r.top>=document.querySelector('#top').offsetHeight-1&&r.bottom<=document.querySelector('#nav').getBoundingClientRect().top+1}");send.update(talk=0);g.go_back();g.wait_for_selector(row(92));assert abs(top(92)-y)<1.5,(y,top(92))
    # 会話は新しい順。枝分かれした返信も時刻で並べる。最新を押したときは一番上から、古いものを押したときは押した投稿の全体が見える所から。返信や更新のあとは一番上から
    at=lambda i,t:st(i,created_at=f'2026-12-{t}:00:00Z');ids=lambda:g.locator(main+' .st').evaluate_all('l=>l.map(e=>e.dataset.id)');seen="()=>{const r=document.querySelector('main section:not([hidden]) .focus').getBoundingClientRect();return r.top>=document.querySelector('#top').offsetHeight-1&&r.bottom<=document.querySelector('#nav').getBoundingClientRect().top+1}"
    chat[:]=[at(20,'25T01'),at(21,'25T02')],[];g.click(row(92)+' .tm');g.wait_for_selector(row(20));assert ids()==['92','21','20'] and g.evaluate('scrollY')==0 and g.evaluate(seen);g.go_back();g.wait_for_selector(row(93))
    chat[:]=[at(20,'25T01')],[at(30,'27T01'),at(31,'27T09'),at(32,'27T05')]+[at(33+i,f'28T0{i}') for i in range(8)];g.click(row(92)+' .tm');g.wait_for_selector(row(20));assert ids()==[str(40-i) for i in range(8)]+['31','32','30','92','20'] and g.evaluate('scrollY')>300 and g.evaluate(seen);g.screenshot(path=OUT/'k-old.png')
    chat[1].append(at(50,'28T09'));g.click('.focus [aria-label^=返信]');g.type('#txt','会話の返事');g.click('#send');g.wait_for_selector(row(50));g.wait_for_timeout(300);assert ids()[0]=='50' and g.evaluate('scrollY')==0;g.screenshot(path=OUT/'k-top.png');chat[:]=[],[];g.go_back();g.wait_for_selector(row(93))
    # 続けて押しても、余分に戻らない。リンクを写し終わるのが遅くても、そのときに開いている画面は閉じない
    tap=lambda *q:g.evaluate("q=>q.forEach(s=>[...document.querySelectorAll(s[0])].find(b=>!s[1]||b.textContent===s[1]).click())",[[x,''] if isinstance(x,str) else x for x in q]);copy=('#menu .mi','リンクをコピー')
    g.evaluate("()=>{navigator.clipboard.writeText=()=>new Promise(f=>setTimeout(f,400))}");g.click(row(92)+' .tm')
    for q in((copy,copy),('#menu [data-close]','#menu [data-close]'),(copy,'#menu [data-close]')):
        g.wait_for_selector('.focus');g.click('.focus [aria-label=その他]');g.wait_for_selector('#menu[open]');tap(*q);g.wait_for_selector('#menu',state='hidden');g.wait_for_timeout(600);assert g.locator('.focus:visible').count()==1 and not g.locator('dialog[open]').count(),q
    said('リンクをコピーしました');tap('#nav [data-t=bell]','#nav [data-t=bell]');g.wait_for_timeout(300);assert g.get_attribute('[data-t=bell]','aria-current')=='page' and g.is_visible('#menuB');g.click('[data-t=home]')
    # Escキーを続けて押すと、ブラウザーが勝手に閉じることがある。それでも、確認と書きかけはそのまま残る
    g.click('.toot');g.type('#txt','書きかけ')
    for _ in range(3):g.keyboard.press('Escape')
    g.wait_for_timeout(500);[g.click('#ask [data-close]') for _ in range(g.locator('#ask[open]').count())];g.wait_for_selector('#ask',state='hidden');assert g.locator('#compose[open]').count()==1 and g.input_value('#txt')=='書きかけ';g.click('#compose .x');g.click('#ask .del');g.wait_for_selector('#compose',state='hidden');assert not g.locator('dialog[open]').count()
    # 一番上を見ているときに一覧が長くなりすぎていたら、新しい分だけに戻す
    many[:]=[posted[:3]+[st(300-i) for i in range(17)],[st(399-i) for i in range(301)]];g.click('#nav [data-t=home]');g.wait_for_timeout(700);g.click('#nav [data-t=home]');g.wait_for_selector(row(99));assert g.locator(main+' .st').count()==301;put();look();until(lambda:g.locator(main+' .st').count()==20);assert g.evaluate('scrollY')==0
    # 自分のアイコン、名前、いつもの公開範囲をサーバーで変えたら、アプリにも入る
    mine.update(avatar='https://pawoo.net/i/7.svg',display_name='新しい名前',source=dict(privacy='private'));g.click('#menuB');g.click('#menu >> text=自分のプロフィール');until(lambda:'新しい名前' in g.locator('#me').text_content());assert g.get_attribute('#me img','src')=='https://pawoo.net/i/7.svg' and [x['me']['name'] for x in ls('accounts')]==['新しい名前'] and ls('session')['vis']=='private';g.go_back()
    g.click('.toot');assert g.input_value('#vis')=='private' and g.get_attribute('#as img','src')=='https://pawoo.net/i/7.svg';mine.update(display_name='もっと新しい名前');g.type('#txt','名前');g.click('#send');until(lambda:'もっと新しい名前' in g.inner_text('#me'));assert ls('session')['vis']=='private'
    # 閲覧注意の画像を出すボタンは、トゥート画面でも押せる大きさ。長い名前の戻るボタンは題名に重ならない
    g.click('#menuB');g.click('#menu >> text=検索');g.fill('#q','とても');g.click(main+' .tag');g.wait_for_selector(row(40));g.click(row(40)+' .tm');g.wait_for_selector('.focus');B1,h1=g.locator('#back').bounding_box(),g.evaluate("()=>{const r=document.createRange();r.selectNodeContents(document.querySelector('#top h1'));return r.getBoundingClientRect().left}");assert TAG[:4] in g.inner_text('#back') and B1['height']>=44 and B1['x']+B1['width']<=h1,(B1,h1);g.click('#done');g.wait_for_selector('#me')
    g.evaluate('scrollTo(0,0)');many[:]=[[NSFW]];g.click('#reload');g.wait_for_function("document.querySelectorAll('main section:not([hidden]) .st').length<5");g.click(row(98)+' .tm');n=g.wait_for_function("document.querySelector('.focus .md.hide button')?.offsetHeight").json_value();assert n>=44,n;g.go_back()
    # メニューの行は、押している間に文字まで薄くならず、地の色だけが変わる
    g.click('#menuB');B1=g.locator('#menu .mi').first.bounding_box();g.mouse.move(B1['x']+30,B1['y']+20);g.mouse.down();g.wait_for_timeout(250);assert g.evaluate("()=>getComputedStyle(document.querySelector('#menu .mi')).opacity")=='1';g.mouse.move(5,5);g.mouse.up()
    print('errs',errs);b.close()
