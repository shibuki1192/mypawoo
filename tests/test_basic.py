# @と#の入力候補、プロフィールから書く、DMの未読、固定、削除して書き直す、会話のミュート
src=open(__import__('pathlib').Path(__file__).with_name('test_social.py')).read().split('with sync_playwright')[0];exec(src)
_h=handle;gone=set();convs=[];media=[];found=[]
ALL='read write:statuses write:media write:favourites write:bookmarks write:follows write:mutes write:blocks write:reports write:filters write:accounts write:conversations push'
ME=dict(id='1',username='watashi',acct='watashi',url='https://pawoo.net/@watashi')
MINE.update(poll=None,pinned=False,muted=False,in_reply_to_id='88',spoiler_text='ちゅうい')
P=next(t for t in HOME if t['id']=='81');P.update(poll=dict(poll('2026-12-29T10:00:00Z'),multiple=True),in_reply_to_id='999',spoiler_text='')
HOME[2]['mentions']=[ME]
def conv(i,sid,who,un=True,text='こんにちは'):return dict(id=str(i),accounts=[who],unread=un,last_status=toot(sid,text,who,visibility='direct',mentions=[ME]))
def handle(r):
    q=r.request;u=urlparse(q.url);p=u.path;qs=parse_qs(u.query);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    j=lambda d,s=200:r.fulfill(status=s,headers=H,content_type='application/json',body=json.dumps(d))
    if q.method=='OPTIONS':return _h(r)
    if p=='/api/v1/conversations':return j(convs)
    if p=='/api/v1/timelines/home':return j([t for t in HOME if t['id'] not in gone] if 'since_id' not in qs else [])
    if p=='/api/v1/accounts/search':found.append(qs);return j([a for a in(H_,J) if a['acct'].startswith(qs['q'][0])])
    if p=='/api/v2/search':found.append(qs);return j(dict(accounts=[],statuses=[],hashtags=[dict(name=n) for n in('猫','猫写真','犬') if n.startswith(qs['q'][0])]))
    x=re.match(r'/api/v1/statuses/(\d+)(?:/(pin|unpin|mute|unmute))?$',p)
    if x:
        o=next((t for t in HOME+[c['last_status'] for c in convs] if t['id']==x[1] and x[1] not in gone),None)
        if not o:return j(dict(error='Record not found'),404)
        if x[2]:log.append((q.method,p,None));o[{'p':'pinned','m':'muted'}[x[2].replace('un','')[0]]]=not x[2].startswith('un');return j(o)
        if q.method=='DELETE':log.append((q.method,p,None));gone.add(x[1]);return j(dict(o,text='x'))
        return j(o)
    if p.startswith('/api/v1/media/') and q.method=='PUT':media.append((p,json.loads(q.post_data)));return j({})
    return _h(r)
H_=H
with sync_playwright() as pw:
    b=pw.chromium.launch();errs=[]
    def start(scope,**ls):
        c=b.new_context(viewport=dict(width=393,height=793),device_scale_factor=2,has_touch=True,locale='ja-JP',timezone_id='Asia/Tokyo');c.set_default_timeout(6000)
        c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
        ls={'session':dict(S,scope=scope),**ls};c.add_init_script("if(!localStorage['potsuri.session'])for(const[k,v]of Object.entries(%s))localStorage['potsuri.'+k]=JSON.stringify(v)"%json.dumps(ls))
        g=c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and '404' not in m.text and errs.append(m.text));g.goto('https://app.test/');g.wait_for_selector('.st');return c,g
    c,g=start(ALL,**{'tags:pawoo.net/1':[dict(name='猫の日',vis='')]})
    wait=lambda n=300:g.wait_for_timeout(n);shot=lambda n:(wait(),g.screenshot(path=OUT/f'{n}.png'));toast=lambda:g.inner_text('#toast');val=lambda:g.input_value('#txt');hints=lambda:g.locator('#hint button').all_inner_texts() if g.is_visible('#hint') else []
    LS=lambda k:g.evaluate("k=>JSON.parse(localStorage['potsuri.'+k+':pawoo.net/1']??'null')",k)
    KB=lambda v:(g.evaluate("v=>{Object.defineProperty(visualViewport,'height',{value:v,configurable:true});visualViewport.dispatchEvent(new Event('resize'))}",v),wait())
    menu=lambda i:(g.locator(f'main section:not([hidden]) .st[data-id="{i}"] [aria-label=その他]').first.click(),wait());it=lambda t:(g.click(f'#menu .mi:text-is("{t}")'),wait());items=lambda:g.locator('#menu .mi').all_inner_texts();shut=lambda:(g.click('#compose .x'),wait())
    # 入力候補: 人。日本語のすぐ後ろでは空白をはさむ。メールアドレスや、打ち終わったあとは出さない
    g.click('.toot');wait();T=g.locator('#txt');T.press_sequentially('おはよう@ha');wait(500);assert len(hints())==1 and 'はな' in hints()[0] and found[-1]['resolve']==['false'],hints();shot('b1who')
    for v in(793,367):
        KB(v);assert g.evaluate("(()=>{const h=document.querySelector('#hint button').getBoundingClientRect(),s=document.querySelector('#send').getBoundingClientRect();return h.height>=44&&h.width>=44&&s.bottom<=visualViewport.height&&h.bottom<=s.top})()"),v
    shot('b2whokb');KB(793);g.click('#hint button');wait();assert val()=='おはよう @hana ' and not hints(),val();T.press_sequentially('mail a@ha');wait(500);assert not hints()
    # タグ: 登録したお気に入りが先。1つだけで同じ名前なら出さない。途中に入れても、後ろの文はそのまま
    g.fill('#txt','まえ  うしろ');T.evaluate('e=>e.setSelectionRange(3,3)');T.press_sequentially('＃猫');wait(500);assert hints()==['#猫の日','#猫','#猫写真'],hints();shot('b3tag');g.click('#hint >> text=#猫写真');wait();assert val()=='まえ #猫写真 うしろ' and T.evaluate('e=>e.selectionStart')==8,(val(),T.evaluate('e=>e.selectionStart'))
    g.fill('#txt','');T.press_sequentially('#犬');wait(500);assert not hints();g.fill('#txt','');T.press_sequentially('@zz');wait(500);assert not hints()
    # 変換中でも出て、選ぶと二重に入らない
    g.fill('#txt','');cd=c.new_cdp_session(g);cd.send('Input.insertText',dict(text='#'));cd.send('Input.imeSetComposition',dict(text='猫',selectionStart=1,selectionEnd=1));wait(500);assert len(hints())==3,hints();g.click('#hint >> text=#猫写真');wait();assert val()=='#猫写真 ',val()
    g.fill('#txt','');shut();assert not g.locator('dialog[open]').count()
    # 一番せまいとき（返信、注意書き、キーボード）でも、候補と投稿ボタンが見えている範囲に収まる
    g.locator('.st[data-id="89"] [aria-label^=返信]').click();wait();g.click('#cwb');KB(367);T.press_sequentially('@ha');wait(500);shot('b3tight');assert hints() and g.evaluate("(()=>{const y=e=>document.querySelector(e).getBoundingClientRect();return y('#hint button').top>y('#txt').top&&y('#hint').bottom<=y('#send').top&&y('#send').bottom<=367})()")
    KB(793);shut();g.click('#ask .del');wait(500)
    # プロフィールから書く。開いただけなら、聞かずに閉じる
    g.locator('.st[data-id="89"] .av').click();g.wait_for_selector('.pact .rnd');wait();M=lambda t:(g.click('.pact .rnd'),wait(),shot('b4prof'),it(t))
    M('@つきで投稿');assert val()=='@hana ' and g.input_value('#vis')=='public';shut();assert not g.locator('dialog[open]').count() and LS('draft') is None
    M('DMを送る');assert val()=='@hana ' and g.input_value('#vis')=='direct';shot('b5dm');T.press_sequentially('ひみつ');wait();assert LS('draft')=='@hana ひみつ'
    # 書いている途中で落ちても、公開の投稿としては戻らない
    g.reload();g.wait_for_selector('.st');g.click('.toot');wait();assert val()=='@hana ひみつ' and g.input_value('#vis')=='direct';shut();g.click('#ask .del');wait(500);assert LS('draft') is None and LS('draftv') is None
    g.click('.toot');wait();assert g.input_value('#vis')=='public' and val()=='';shut()
    # 会話のミュート: 自分が関わる投稿にだけ出る
    menu(89);assert not [x for x in items() if '会話' in x];g.keyboard.press('Escape');wait();menu(88);it('この会話をミュート');assert log[-1][1]=='/api/v1/statuses/88/mute' and '止めました' in toast();menu(88);it('会話のミュートを解除');assert log[-1][1].endswith('/unmute')
    # 固定
    menu(90);shot('b6menu');it('プロフィールに固定');assert log[-1][1]=='/api/v1/statuses/90/pin' and '固定しました' in toast();menu(90);assert '固定を外す' in items();it('固定を外す');assert log[-1][1].endswith('/unpin')
    # 削除して書き直す: 画像、注意書き、返信先、公開範囲を引き継ぐ。閉じても下書きに残る
    log.clear();menu(90);it('削除して書き直す');shot('b7ask');g.click('#ask [data-close]');wait();assert not log
    g.locator('.st[data-id="90"] .tm').click();g.wait_for_selector('.focus');wait();menu(90);it('削除して書き直す');g.click('#ask .del');g.wait_for_selector('#compose[open]');wait();assert log==[('DELETE','/api/v1/statuses/90',None)] and val()=='まちがい :neko:' and g.input_value('#vis')=='unlisted' and g.locator('.up').count()==1 and g.is_checked('#sens') and g.is_visible('#compose .to') and g.is_enabled('#vis') and LS('drafts')[0]['text']=='まちがい :neko:';shot('b8redo')
    assert g.locator('main>section:not([hidden]) .focus').count()==0 and not g.locator('.st[data-id="90"]').count()
    g.fill('#txt','なおした');g.fill('.up input','猫の絵');g.click('#send');wait(600);x=log[-1][2];assert log[-1][:2]==('POST','/api/v1/statuses') and x['status']=='なおした' and x['media_ids']==['5'] and x['in_reply_to_id']=='88' and x['visibility']=='unlisted' and media==[('/api/v1/media/5',dict(description='猫の絵'))] and LS('drafts')==[],(x,media)
    # アンケートつき。返信先が消えていたら新しい投稿になる
    menu(81);it('削除して書き直す');g.click('#ask .del');g.wait_for_selector('#compose[open]');wait();assert g.locator('#pollp .po input').first.input_value()=='あ' and g.input_value('#pollp select')=='259200' and not g.is_visible('#compose .to'),g.input_value('#pollp select');shut();assert not g.locator('dialog[open]').count() and len(LS('drafts'))==1
    c.close()
    # DMの未読: 初めて確認したときより前のものには付けない。新しく届くと付き、開くと消えて、サーバーにも伝える
    convs[:]=[conv(1,500,H)];log.clear();c,g=start(ALL);wait();dot=lambda:g.evaluate("(b=>b.classList.contains('new')?b.dataset.n:'')(document.querySelector('[data-t=dm]'))");assert dot()==''
    convs[:]=[conv(2,600,J,text='新しいDM'),conv(1,500,H)];g.reload();g.wait_for_selector('.st');wait();assert dot()=='1'
    g.click('[data-t=dm]');g.wait_for_selector('.un');assert g.locator('.un').count()==1 and '新しいDM' in g.inner_text('.un');shot('b9dm')
    convs.insert(0,conv(3,700,H,text='もう1つ'));news[:]=[dict(id='99',type='mention',account=H,status=convs[0]['last_status'])];g.evaluate("window.dispatchEvent(new Event('online'))");wait(600);assert dot()=='2' and g.locator('.un').count()==2,dot()
    g.locator('.un .tm').nth(1).click();g.wait_for_selector('.focus .when');wait();assert dot()=='1' and [l[1] for l in log]==['/api/v1/conversations/2/read'],log;g.click('#back');wait();assert g.locator('.un').count()==1
    g.reload();g.wait_for_selector('.st');wait();assert dot()=='1';c.close()
    # 前からのログイン: DMの印は許可がなくても消える。固定は許可をもらってから
    log.clear();c,g=start(OLD,**{'dms:pawoo.net/1':dict(base='500',read=[])});g.click('[data-t=dm]');g.wait_for_selector('.un');g.locator('.un .tm').first.click();g.wait_for_selector('.focus .when');wait();assert dot()=='1' and not log
    g.click('#back');wait();gone.clear();g.click('[data-t=home]');g.click('#reload');g.wait_for_selector('.st[data-id="90"]');wait();menu(90);it('プロフィールに固定');assert '許可' in g.inner_text('#ask') and not log;g.click('#ask .ok');g.wait_for_selector('.prof h2');assert 'write:accounts' in apps[-1]['scopes'] and 'write:conversations' in apps[-1]['scopes']
    print('errs',errs);b.close()
