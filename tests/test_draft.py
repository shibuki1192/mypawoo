# 下書き: 保存、呼び出し、上書き、投稿後の片付け、編集で消す、返信の下書き
src=open(__import__('pathlib').Path(__file__).with_name('test_compose.py')).read().split('with sync_playwright')[0];exec(src)
lost=set();_h=handle
def handle(r):
    p=urlparse(r.request.url).path;m=re.fullmatch(r'/api/v1/statuses/(\d+)',p)
    if m and r.request.method=='GET':
        H={'Access-Control-Allow-Origin':'*'};s=next((x for x in HOME if x['id']==m[1] and m[1] not in lost),None)
        return r.fulfill(status=200 if s else 404,headers=H,content_type='application/json',body=json.dumps(s or {}))
    return _h(r)
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=793),device_scale_factor=2,has_touch=True,locale='ja-JP',timezone_id='Asia/Tokyo');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("if(!localStorage['potsuri.session'])localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and '404' not in m.text and errs.append(m.text))
    wait=lambda:g.wait_for_timeout(300);shot=lambda n:(wait(),g.screenshot(path=OUT/f'{n}.png'));box=lambda s:g.locator(s).bounding_box()
    KB=lambda v:(g.evaluate("v=>{Object.defineProperty(visualViewport,'height',{value:v,configurable:true});visualViewport.dispatchEvent(new Event('resize'))}",v),wait())
    D=lambda:g.evaluate("JSON.parse(localStorage['potsuri.drafts:pawoo.net/1']||'[]')");texts=lambda:[x['text'] for x in D()]
    lst=lambda:(g.click('#drb'),g.wait_for_selector('#sheet[open]'),wait());shut=lambda:(g.click('#sheet .x'),wait());leave=lambda:(g.click('#compose .x'),wait());ans=lambda t:(g.click(f'#ask .sh:text-is("{t}")'),wait());new=lambda:(g.click('.toot'),wait())
    pick=lambda t:(g.click(f'.dr >> text={t}'),wait());small=lambda:g.evaluate("[...document.querySelectorAll('#compose .tools :is(button,.tb),#sheet[open] button')].filter(e=>e.offsetParent&&(e.offsetWidth<44||e.offsetHeight<44)).map(e=>[e.offsetWidth,e.outerHTML.slice(0,90)])")
    g.goto('https://app.test/');new()
    # 帯の一番左にある。キーボードが出ていても、全部のボタンが1行に収まり、押せる範囲は44以上
    assert g.evaluate("document.querySelector('#compose .tools').firstElementChild.id")=='drb'
    for v in(793,367):
        KB(v);assert not small(),small();assert g.evaluate("(t=>t.scrollWidth<=t.clientWidth)(document.querySelector('#compose .tools'))");shot('d1tools%d'%v)
    N,T=box('#send'),box('#compose .tools');assert N['x']+N['width']<=T['x']+T['width'] and box('#txt')['height']>=100;KB(793)
    # 何も書いていないときは、保存ボタンもなく空の案内だけ
    lst();assert g.is_visible('text=保存した下書きはありません') and not g.locator('.keep').count() and not g.is_visible('#sheet .ed');shut()
    # 保存すると編集中になり、書き直すと上書きされる。閉じるときに保存を選ぶと残り、次に開くと空
    g.fill('#txt','ひとつめ');lst();shot('d2save');g.click('.keep');wait();assert texts()==['ひとつめ'] and g.is_visible('text=編集中') and not g.locator('.keep').count();shut();assert g.input_value('#txt')=='ひとつめ'
    g.fill('#txt','ひとつめを直した');assert texts()==['ひとつめを直した'];leave();assert '書き直した' in g.inner_text('#ask');ans('下書きに保存');assert not g.locator('dialog[open]').count() and texts()==['ひとつめを直した'];new();assert g.input_value('#txt')==''
    # 1文字でもあれば、閉じるときに聞く。キャンセルなら残り、破棄したら次に開いても残らない。上の部分を下に引いても同じ
    AUTO=lambda:g.evaluate("localStorage['potsuri.draft:pawoo.net/1']??null");g.fill('#txt','あ');leave();assert g.locator('#ask .sh').all_inner_texts()==['破棄する','下書きに保存','キャンセル'];shot('d6new');ans('キャンセル');assert g.input_value('#txt')=='あ' and AUTO()
    cdp=c.new_cdp_session(g)
    for t,y in[('touchStart',40)]+[('touchMove',40+i*20) for i in range(1,11)]+[('touchEnd',None)]:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if y is None else [dict(x=195,y=y)]));g.wait_for_timeout(16)
    wait();assert g.locator('#ask[open]').count();ans('破棄する');assert not g.locator('dialog[open]').count() and AUTO() is None and texts()==['ひとつめを直した'];new();assert g.input_value('#txt')==''
    # 何も書いていなければ聞かずに閉じる。確認から保存すると一覧に入る
    leave();assert not g.locator('dialog[open]').count();new();g.fill('#txt','確認から保存');leave();ans('下書きに保存');assert texts()==['確認から保存','ひとつめを直した'] and AUTO() is None
    # 開いた下書き: 直さなければ聞かない。直して破棄、または空にして閉じると、開いたときの内容に戻る
    new();lst();pick('確認から保存');leave();assert not g.locator('dialog[open]').count();new();lst();pick('確認から保存');g.fill('#txt','だめな直し');assert 'だめな直し' in texts();leave();shot('d7redo');ans('破棄する');assert texts()==['確認から保存','ひとつめを直した']
    new();lst();pick('確認から保存');g.fill('#txt','');assert texts()==['ひとつめを直した'];leave();assert not g.locator('dialog[open]').count() and texts()==['確認から保存','ひとつめを直した']
    new();lst();g.click('#sheet .ed');g.locator('.dr',has_text='確認から保存').locator('.del').click();ans('下書きを消す');shut();assert texts()==['ひとつめを直した']
    # 書いている途中でアプリが落ちたときは、次に開くと戻る
    g.fill('#txt','まだ保存しない');g.reload();g.wait_for_selector('.st');new();assert g.input_value('#txt')=='まだ保存しない'
    # 別の下書きを開くと、書きかけは自動で下書きに入る
    lst();pick('ひとつめを直した');assert g.input_value('#txt')=='ひとつめを直した' and set(texts())=={'まだ保存しない','ひとつめを直した'} and '保存しました' in g.inner_text('#toast')
    # 注意書き・アンケート・公開範囲・言語も戻る
    g.click('#cwb');g.fill('#cwt','ねたばれ');g.click('#pollb');g.locator('.po input').nth(0).fill('ねこ');g.locator('.po input').nth(1).fill('いぬ');g.select_option('#vis','unlisted');g.select_option('#lang','en');leave();ans('下書きに保存');assert not g.locator('dialog[open]').count()
    g.reload();g.wait_for_selector('.st');new();assert g.input_value('#txt')=='' and not g.is_visible('#cwt') and not g.is_visible('#pollp');lst();pick('ひとつめを直した')
    assert g.input_value('#cwt')=='ねたばれ' and g.locator('.po input').nth(1).input_value()=='いぬ' and g.input_value('#vis')=='unlisted' and g.input_value('#lang')=='en'
    # 投稿したら、その下書きだけ消える
    g.click('#send');wait();x=sent.pop();assert x['status']=='ひとつめを直した' and x['spoiler_text']=='ねたばれ' and x['poll']['options']==['ねこ','いぬ'] and texts()==['まだ保存しない'],x
    # 返信: 閉じるときの確認から保存でき、開くと元のトゥートつきで戻り、返信として送られる
    rep=lambda i:(g.locator(f'.st[data-id="{i}"] [aria-label^=返信]').click(),wait())
    rep(50);g.fill('#txt','@hana つかえます');g.click('#compose .x');wait();assert g.locator('#ask .sh').all_inner_texts()==['破棄する','下書きに保存','キャンセル'];shot('d3ask');g.click('#ask >> text=下書きに保存');wait();assert not g.locator('dialog[open]').count() and D()[0]['to']=='50'
    new();lst();shot('d4list');pick('つかえます');assert 'これ使えませんか' in g.inner_text('#compose .to') and g.inner_text('#compose h2')=='返信';g.click('#send');wait();assert sent.pop()['in_reply_to_id']=='50' and texts()==['まだ保存しない']
    # 返信先が消えていたら、知らせて新しい投稿として開く
    rep(49);g.fill('#txt','@hana ながい');g.click('#compose .x');wait();g.click('#ask >> text=下書きに保存');wait();lost.add('49');new();lst();pick('ながい');assert '見つからない' in g.inner_text('#toast') and g.inner_text('#compose h2')=='新規投稿' and g.input_value('#txt')=='@hana ながい'
    # 画像は残せないので、外してよいか確認する。文字は残る
    g.set_input_files('#file',dict(name='a.png',mimeType='image/png',buffer=(OUT/'d3ask.png').read_bytes()));g.wait_for_selector('.up');lst();g.click('.dr >> text=まだ保存しない');g.wait_for_selector('#ask .del');g.click('#ask [data-close]');wait();assert g.locator('#sheet[open]').count();shut();assert g.locator('.up').count()==1
    leave();assert '画像を外して閉じますか' in g.inner_text('#ask');g.click('#ask .del');wait();assert not g.locator('dialog[open]').count() and len(D())==2
    # 編集で消す。編集中のものを消しても、書いた文字は手元に残る
    new();lst();pick('まだ保存しない');lst();g.click('#sheet .ed');wait();assert not small(),small();shot('d5edit');g.locator('.dr',has_text='まだ保存しない').locator('.del').click();g.click('#ask .del');wait();assert texts()==['@hana ながい'];g.locator('.dr .del').click();g.click('#ask .del');wait();assert D()==[] and g.is_visible('text=保存した下書きはありません')
    shut();assert g.input_value('#txt')=='まだ保存しない';leave();ans('破棄する');new();assert g.input_value('#txt')=='';leave()
    # 注意書きつきの新しい投稿を破棄しても、下書きは増えない
    new();g.fill('#txt','あ');g.click('#cwb');g.fill('#cwt','い');g.click('#compose .x');wait();g.click('#ask .del');wait();assert D()==[] and not g.locator('dialog[open]').count()
    # 左スワイプ: 途中で離すと「削除」が出る。ほかの所や行に触れると閉じる。縦や右に動かしても出ない。「削除」か大きなスワイプで消える
    g.evaluate("localStorage['potsuri.drafts:pawoo.net/1']=JSON.stringify(['いち','に','さん','よん'].map((t,i)=>({text:t,cw:null,vis:'private',lang:'ja',poll:null,to:null,id:'s'+i,at:Date.now()-i})))")
    def drag(i,dx,dy=0):
        b=g.locator('.dr').nth(i).bounding_box();x,y=b['x']+(b['width']-20 if dx<0 else 20),b['y']+30;P=lambda t,k=None:cdp.send('Input.dispatchTouchEvent',dict(type=t,touchPoints=[] if k is None else [dict(x=x+dx*k,y=y+dy*k)]))
        P('touchStart',0)
        for k in range(1,11):P('touchMove',k/10);g.wait_for_timeout(16)
        P('touchEnd');g.wait_for_timeout(500)
    cuts=lambda:g.locator('.cut:visible').count();new();lst();assert cuts()==0
    drag(0,-20);assert cuts()==0;drag(0,60);assert cuts()==0;drag(0,-10,60);assert cuts()==0 and len(D())==4
    drag(0,-90);assert cuts()==1 and len(D())==4 and g.locator('#sheet[open]').count();assert not small(),small();shot('d8swipe')
    drag(1,-90);assert cuts()==1;g.touchscreen.tap(100,box('.dr >> nth=1')['y']+30);wait();assert cuts()==0 and g.locator('#sheet[open]').count() and len(D())==4
    drag(1,-90);drag(1,60);assert cuts()==0;drag(1,-90);g.touchscreen.tap(*(lambda b:(b['x']+b['width']/2,b['y']+b['height']/2))(box('.cut:visible')));g.wait_for_timeout(500);assert texts()==['いち','さん','よん'],texts()
    drag(0,-300);assert texts()==['さん','よん'],texts();g.touchscreen.tap(100,box('.dr >> nth=0')['y']+30);wait();assert g.input_value('#txt')=='さん'
    # 編集中のものをスワイプで消しても、書いた文字は手元に残る。編集モードではスワイプしない
    lst();g.click('#sheet .ed');drag(0,-300);assert len(D())==2;g.click('#sheet .ed');drag(0,-300);assert texts()==['よん'];shut();assert g.input_value('#txt')=='さん';leave();ans('破棄する')
    # 保存できないとき（容量切れ）は知らせて、書いたものを残す
    new();g.fill('#txt','あ');g.evaluate("Storage.prototype.setItem=()=>{throw 1};0");lst();g.click('.keep');wait();assert '保存できません' in g.inner_text('#toast');shut();assert g.input_value('#txt')=='あ'
    assert g.evaluate('document.documentElement.scrollWidth')==393
    print('errs',errs);b.close()
