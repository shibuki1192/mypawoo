# ほかのサーバーへの対応: 引用の表示、絵文字リアクション、お気に入りタグ
src=open(__import__('pathlib').Path(__file__).with_name('test_compose.py')).read().split('def handle(r)')[0];exec(src)
from urllib.parse import unquote
KEN=dict(HANA,id='3',acct='ken@example.com',username='ken',display_name='けん');MOTO=lambda i='70',**k:toot(i,'<p>引用元の本文です</p>',**dict(dict(account=KEN),**k))
RE='<p class="quote-inline">RE: <a href="https://example.com/70">https://example.com/70</a></p>'
q5=lambda st,o=None:dict(state=st,quoted_status=o)
flt=lambda act:[dict(filter=dict(id='1',title='ねたばれ',context=['home'],expires_at=None,filter_action=act))]
RX=[dict(name='👍',count=2,me=False,account_ids=['2','3']),dict(name='ohayoo',count=1,me=False,domain='misskey.io',url='https://pawoo.net/i.svg',static_url='https://pawoo.net/i.svg',account_ids=['3'])]
HOME=[toot(60,RE+'<p>みて</p>',quote=q5('accepted',MOTO(media_attachments=[IMG]))),
  toot(59,'<p>fedibirdの引用<span class="quote-inline"><br>QT: [<a href="https://example.com/71">url</a>]</span></p>',quote=MOTO('71',quote=None),quote_id='71',emoji_reactions=RX),
  toot(58,'<p>けされた</p>',quote=q5('deleted')),toot(57,'<p>かくす</p>',quote=q5('accepted',MOTO('72',filtered=flt('hide')))),toot(56,'<p>警告</p>',quote=q5('accepted',MOTO('73',filtered=flt('warn')))),
  toot(55,'<p>CWつき</p>',quote=q5('accepted',MOTO('74',spoiler_text='注意',content='<p>なかみ</p>'))),
  toot(54,RE+'<p>前のサーバー</p>'),toot(53,'<p>多い</p>',visibility='unlisted',emoji_reactions=[dict(name=x,count=1,me=False) for x in '😀😁😂😃😄😅😆😇😈😉'])]
calls=[]
def handle(r):
    q=r.request;p=unquote(urlparse(q.url).path);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=H)
    def j(d):r.fulfill(headers=H,content_type='application/json',body=json.dumps(d))
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body=SVG)
    if p=='/api/v1/custom_emojis':return j([dict(shortcode='e%d'%i,url='https://pawoo.net/i.svg',static_url='https://pawoo.net/i.svg') for i in range(450)])
    if p=='/api/v1/timelines/home':return j([] if 'since_id' in q.url else HOME)
    if p=='/api/v1/notifications':return j([dict(id='9',type='emoji_reaction',created_at='2026-12-26T10:00:00Z',account=KEN,status=toot(80,'<p>自分の</p>',account=A,emoji_reactions=RX),emoji_reaction=RX[1]),dict(id='8',type='quote',created_at='2026-12-26T10:00:00Z',account=KEN,status=toot(81,'<p>引用したよ</p>',account=KEN,quote=q5('accepted',toot(80,'<p>自分の</p>',account=A))))])
    m=re.match(r'/api/v1/statuses/(\d+)/emoji_reactions/(.+)$',p)
    if m:
        calls.append((q.method,m[2]));s=json.loads(json.dumps(next(x for x in HOME if x['id']==m[1])));n=m[2].split('@')[0];e=next((x for x in s['emoji_reactions'] if x['name']==n),None);on=q.method=='PUT'
        if e:e.update(me=on,count=e['count']+(1 if on else 0))
        else:s['emoji_reactions'].append(dict(name=n,count=1,me=True))
        return j(s)
    # fedibirdの返事には番号（id）がない
    if p.endswith('/emoji_reactioned_by'):
        if 'max_id' in q.url:return j([dict(RX[0],account=HANA)])
        return r.fulfill(headers=dict(H,**{'Access-Control-Expose-Headers':'Link','Link':'<https://pawoo.net'+p+'?limit=40&max_id=5>; rel="next"'}),content_type='application/json',body=json.dumps([dict(RX[1],account=KEN),dict(RX[0],account=KEN)]))
    m=re.match(r'/api/v1/statuses/(\d+)(/context)?$',p)
    if m:return j(dict(ancestors=[],descendants=[]) if m[2] else next((x for x in HOME if x['id']==m[1]),None) or MOTO(m[1]))
    if p=='/api/v1/statuses':sent.append(json.loads(q.post_data));return j(toot(900,'',account=A))
    if p.endswith('/mute'):return j(dict(id='3',muting=True))
    return j([])
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read write:mutes',max=500,vis='public',me=dict(id='1',acct='watashi',name='わたし',avatar='https://pawoo.net/i.svg'))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP',timezone_id='Asia/Tokyo');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("if(!localStorage['potsuri.session'])localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append(m.text))
    shot=lambda n:(g.wait_for_timeout(300),g.screenshot(path=OUT/f'{n}.png'));wait=lambda n=300:g.wait_for_timeout(n);st=lambda i:f'.st[data-id="{i}"]'
    g.goto('https://app.test/');g.wait_for_selector(st(60));shot('s1home')
    # 引用: 枠に出し、本文の「RE:」は消す。引用に対応しないサーバーでは残す
    for i in(60,59):t=g.inner_text(st(i));assert '引用元の本文です' in t and 'けん' in t and 'RE:' not in t and 'QT:' not in t,t
    assert 'RE:' in g.inner_text(st(54)) and '削除されました' in g.inner_text(st(58))
    t=g.inner_text(st(57));assert 'フィルターで隠しています' in t and '引用元の本文' not in t
    t=g.inner_text(st(56));assert 'フィルター: ねたばれ' in t and '引用元の本文' not in t;g.click(st(56)+' .qt >> text=表示する');assert '引用元の本文' in g.inner_text(st(56))
    assert not g.is_visible(st(55)+' .qt .tx');g.click(st(55)+' .qt .cw');assert g.is_visible(st(55)+' .qt .tx')
    # 枠を押すと引用元が開く
    g.click(st(60)+' .qt .tx');g.wait_for_selector('.focus[data-id="70"]');g.click('#done');wait()
    # リアクションに対応しないサーバーではボタンを出さない
    assert not g.query_selector(st(60)+' .rb') and g.query_selector(st(59)+' .rb')
    assert g.evaluate("[...document.querySelectorAll('.rx button,.act button')].every(e=>e.offsetWidth>=44&&e.offsetHeight>=44)")
    assert g.evaluate("[...document.querySelectorAll('.act')].every(e=>e.scrollWidth<=e.clientWidth+1)")
    # 付いているものを押すと付け外し。よそのサーバーの絵文字は 名前@サーバー
    g.click(st(59)+' .rx button:nth-child(2)');g.wait_for_selector(st(59)+' .rx button:nth-child(2)[aria-pressed=true]');assert calls[-1]==('PUT','ohayoo@misskey.io')
    g.click(st(59)+' .rx button:nth-child(2)');g.wait_for_selector(st(59)+' .rx button:nth-child(2)[aria-pressed=false]');assert calls[-1]==('DELETE','ohayoo@misskey.io')
    assert g.locator(st(53)+' .rx button').count()==8 and '+3' in g.inner_text(st(53)+' .rx')
    # 選ぶ画面: ふつうの絵文字、サーバーの絵文字、打ち込んだ絵文字
    g.click(st(59)+' .rb');g.wait_for_selector('#sheet[open] img');shot('s2pick');assert g.locator('#sheet .b>.emos img').count()==400 and '絞り込んで' in g.inner_text('#sheet .note')
    g.click('#sheet [aria-label="🎉"]');g.wait_for_selector(st(59)+' .rx [aria-label^="🎉"]');assert calls[-1]==('PUT','🎉');wait()
    g.click(st(59)+' .rb');g.wait_for_selector('#sheet h3:has-text("最近使った")');g.fill('#sheet input','👨‍👩‍👧');g.click('#sheet [aria-label="👨‍👩‍👧"]');wait(500);assert calls[-1]==('PUT','👨‍👩‍👧')
    g.click(st(59)+' .rb');g.wait_for_selector('#sheet img');g.fill('#sheet input','e449');g.click('#sheet [aria-label="e449"]');wait(500);assert calls[-1]==('PUT','e449');shot('s3reacted')
    # トゥート画面と通知
    g.click(st(59)+' .tm >> nth=0');g.wait_for_selector('.focus .rx');shot('s4thread')
    # リアクションした人の一覧。見るだけで、付け外しはしない
    k=len(calls);g.click('.focus .ppl >> text=3件のリアクション');g.wait_for_selector('.rxr >> nth=2');shot('s4who');assert g.locator('.rxr').count()==3 and len(calls)==k
    t=g.locator('.rxr').all_inner_texts();assert 'けん' in t[0] and 'けん' in t[1] and '👍' in t[1] and '👍' in t[2] and g.locator('.rxr >> nth=0 >> div:last-child .emo[alt=":ohayoo:"]').count()==1,t
    g.click('#back');wait();g.click('#done');wait()
    g.click(st(59)+' [aria-label=その他]');g.click('#menu >> text=リアクションした人');g.wait_for_selector('.rxr');g.click('#done');wait()
    g.click(st(60)+' .tm >> nth=0');g.wait_for_selector('.focus .ppl');assert 'リアクション' not in g.inner_text('.focus .ppl');g.click('#done');wait()
    g.click('[data-t=bell]');g.wait_for_selector('.nh.emoji_reaction img');t=g.inner_text('#main');assert 'でリアクションしました' in t and 'あなたの投稿を引用しました' in t;shot('s5bell');g.click('[data-t=home]')
    # お気に入りタグ
    g.click('.toot');g.fill('#txt','たのしい');g.click('#tagb');g.wait_for_selector('#sheet[open] .form');assert 'まだ登録' in g.inner_text('#sheet')
    g.fill('#sheet .form input','12');g.click('#sheet .form .btn');wait();assert not g.query_selector('.tg')
    g.fill('#sheet .form input','＃デレラジ');g.select_option('#sheet select','unlisted');g.click('#sheet .form .btn');g.wait_for_selector('.tg');g.fill('#sheet .form input','imas_dj');g.click('#sheet .form .btn');wait();assert g.locator('.tg').count()==2;shot('s6tags')
    assert g.evaluate("[...document.querySelectorAll('#sheet button,#sheet select')].filter(e=>e.offsetParent).every(e=>e.offsetWidth>=44&&e.offsetHeight>=44)")
    g.click('.tg >> text=デレラジ');wait();assert g.input_value('#txt')=='たのしい #デレラジ' and g.input_value('#vis')=='unlisted' and g.evaluate("document.querySelector('#txt').selectionStart")==4
    # 二重には入れない。今よりせまい公開範囲を広げない
    g.select_option('#vis','private');g.click('#tagb');g.click('.tg >> text=デレラジ');wait();assert g.input_value('#txt')=='たのしい #デレラジ' and g.input_value('#vis')=='private'
    g.click('#tagb');g.click('.tg >> text=imas_dj');wait();assert g.input_value('#txt')=='たのしい #デレラジ #imas_dj';shot('s7compose')
    g.click('#send');wait(600);assert sent[-1]['status']=='たのしい #デレラジ #imas_dj' and sent[-1]['visibility']=='private'
    # 検索の画面からも開ける。消すときは確認する
    g.click('#menuB');g.click('#menu >> text=検索');g.wait_for_selector('.tag >> text=#デレラジ');g.click('#back');wait()
    g.click('.toot');g.click('#tagb');g.click('.tg >> nth=0 >> [aria-label$="登録を消す"]');g.click('#ask .del');wait();assert g.locator('.tg').count()==1;g.click('#sheet .x');wait();g.click('#compose .x');wait()
    # 返信の画面では、引用元を1行で見せる。ミュートした人の引用元はすぐ隠す
    g.click(st(60)+' .act [aria-label^=返信]');t=g.inner_text('#compose .to');assert '引用: けん' in t and 'RE:' not in t,t;shot('s8reply');g.click('#compose .x');wait()
    g.click(st(60)+' .qt .tx');g.wait_for_selector('.focus[data-id="70"] .act');g.click('.focus [aria-label=その他]');g.click('#menu >> text=この人をミュート');wait(500);g.click('#done');wait();assert 'ミュートかブロック' in g.inner_text(st(60)) and '引用元の本文' not in g.inner_text(st(60))
    print('errs',errs);b.close()
