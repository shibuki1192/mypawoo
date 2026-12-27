# フォロー・ミュート・ブロック・通報・投稿の編集・言葉のフィルター・プロフィール・動画
import json,re,tempfile
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text();I='https://pawoo.net/i.svg'
SVG='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 4"><rect width="4" height="4" fill="#58a"/><circle cx="2" cy="2" r="1" fill="#fff"/></svg>'
def acc(i,n,name,**k):return dict(dict(id=str(i),acct=n,username=n,display_name=name,avatar=I,emojis=[],header=I,note='<p>絵を描きます</p>',url='https://pawoo.net/@'+n,statuses_count=1234,following_count=10,followers_count=20,locked=False,fields=[]),**k)
A=acc(1,'watashi','わたし');H=acc(2,'hana','はな',locked=True,fields=[dict(name='サイト',value='<a href="https://example.com/">example.com</a>',verified_at='2026-01-01T00:00:00Z'),dict(name='好きなもの',value='雨と<script>window.pwn=1</script>猫',verified_at=None)]);J=acc(3,'jiro@example.com','じろう')
def toot(i,text,a=H,**k):return dict(dict(id=str(i),account=a,content='<p>'+text+'</p>',created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],poll=None,visibility='public',spoiler_text='',sensitive=False,favourites_count=0,reblogs_count=0,replies_count=0,language='ja',edited_at=None,url='https://pawoo.net/@x/%s'%i),**k)
def fl(action,*ctx,**k):return [dict(filter=dict(dict(id='1',title='ねたばれ',context=list(ctx),expires_at=None,filter_action=action),**k),keyword_matches=['x'])]
IMG=dict(id='5',type='image',url=I,preview_url=I,description='絵')
poll=lambda end:dict(id='1',options=[dict(title='あ',votes_count=1),dict(title='い',votes_count=0)],votes_count=1,voters_count=1,multiple=False,expired=False,voted=True,own_votes=[0],expires_at=end)
MINE=toot(90,'まちがい',A,media_attachments=[IMG],visibility='unlisted',sensitive=True)
HOME=[MINE,toot(89,'はなの投稿'),toot(88,'じろうの投稿',J),toot(87,'隠れる言葉',filtered=fl('warn','home')),toot(86,'消える言葉',filtered=fl('hide','home')),toot(85,'通知だけの言葉',filtered=fl('hide','notifications')),toot(84,'期限切れ',filtered=fl('hide','home',expires_at='2020-01-01T00:00:00Z')),
 toot(83,'',J,reblog=toot(82,'ブーストされた',H)),toot(81,'アンケート',A,poll=poll('2099-01-01T00:00:00Z')),toot(80,'もうすぐ終わる',A,poll=poll('2020-01-01T00:00:00Z'))]
REL=dict(id='2',following=False,requested=False,followed_by=True,blocking=False,muting=False,blocked_by=False,showing_reblogs=True)
F=[dict(id='4',title='猫、cat',context=['home'],expires_at=None,filter_action='warn',keywords=[dict(id='41',keyword='猫',whole_word=False),dict(id='42',keyword='cat',whole_word=True)])]
log=[];apps=[];news=[]
def handle(r):
    q=r.request;u=urlparse(q.url);p=u.path;qs=parse_qs(u.query);h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'};m=q.method
    if m=='OPTIONS':return r.fulfill(status=200,headers=h)
    def j(d,s=200):r.fulfill(status=s,headers=h,content_type='application/json',body=json.dumps(d))
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body=SVG)
    if p=='/oauth/authorize':return r.fulfill(content_type='text/html',body='<script>location.replace(%s)</script>'%json.dumps(qs['redirect_uri'][0]+'?code=abc&state='+qs['state'][0]))
    if p=='/oauth/token':return j(dict(access_token='T2',scope=json.loads(q.post_data)['scope']))
    if p=='/oauth/revoke':return j({})
    if p=='/api/v1/apps':apps.append(json.loads(q.post_data));return j(dict(client_id='c',client_secret='s'))
    if p=='/api/v1/instance':return j(dict(configuration=dict(statuses=dict(max_characters=500),media_attachments=dict(video_size_limit=3000,video_matrix_limit=2304000))))
    if p.endswith('verify_credentials'):return j(A)
    if m!='GET':
        b=None
        try:b=json.loads(q.post_data or 'null')
        except Exception:pass
        log.append((m,p,b))
    x=re.match(r'/api/v1/accounts/2/(follow|unfollow|mute|unmute|block|unblock)$',p)
    if x:
        REL.update({'follow':dict(requested=True),'unfollow':dict(requested=False,following=False),'mute':dict(muting=True),'unmute':dict(muting=False),'block':dict(blocking=True,followed_by=False),'unblock':dict(blocking=False)}[x[1]]);return j(REL)
    if p.endswith('/relationships'):return j([REL] if qs['id[]']==['2'] else [dict(REL,id=qs['id[]'][0],muting=False,blocking=False)])
    if p=='/api/v1/timelines/home':return j(HOME if 'since_id' not in qs else [])
    if p=='/api/v1/notifications':return j(news)
    if p in('/api/v1/follow_requests','/api/v1/mutes','/api/v1/blocks'):return j([H])
    if p.startswith('/api/v2/filters'):return j({} if m=='DELETE' else F)
    if p=='/api/v1/statuses/90/source':return j(dict(id='90',text='まちがい :neko:',spoiler_text=''))
    if p.endswith('/source'):return j(dict(id='81',text='アンケート',spoiler_text='ちゅうい'))
    if p.endswith('/context'):return j(dict(ancestors=[],descendants=[toot(70,'会話で隠す',a=J,filtered=fl('warn','thread')),toot(71,'会話',J)]))
    x=re.match(r'/api/v1/statuses/(\d+)$',p)
    if x:
        o=next(t for t in HOME if t['id']==x[1]);return j(o if m=='GET' else dict(o,content='<p>'+log[-1][2]['status']+'</p>',edited_at='2026-12-27T00:00:00Z'))
    if p=='/api/v2/media':return j(dict(id='v1'))
    if p=='/api/v1/statuses':return j(toot(200,'動画',A))
    if p in('/api/v1/accounts/2','/api/v1/accounts/1'):return j(H if p[-1]=='2' else A)
    if p.endswith('/followers') or p.endswith('/following'):return j([J])
    if p.endswith('/statuses'):return j([toot(30,'固定した投稿'),toot(29,'固定ふたつめ',filtered=fl('hide','account'))] if 'pinned' in qs else [toot(41,'ふつうの投稿'),toot(30,'固定した投稿')])
    return j({} if m!='GET' else [])
OLD='read write:statuses write:media write:favourites write:bookmarks push'
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope=OLD,max=500,vis='public',me=dict(id='1',acct='watashi',name='わたし',avatar=I))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP',timezone_id='Asia/Tokyo');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("if(!localStorage['potsuri.session'])localStorage['potsuri.session']=%s"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append(m.text))
    wait=lambda n=300:g.wait_for_timeout(n);shot=lambda n:(wait(),g.screenshot(path=OUT/f'{n}.png'))
    small=lambda:g.evaluate("[...document.querySelectorAll('main section:not([hidden]) :is(.pill,.btn,.nums button,.pact button,.tag,.req button,.flt button),#sheet[open] button')].filter(e=>e.offsetParent&&(e.offsetWidth<44||e.offsetHeight<44)).map(e=>e.outerHTML.slice(0,90))")
    cards=lambda:g.evaluate("[...document.querySelectorAll('main section:not([hidden]) .st')].map(e=>e.dataset.id)")
    menu=lambda i,t:(g.locator(f'main section:not([hidden]) .st[data-id="{i}"] [aria-label=その他]').first.click(),g.click(f'#menu >> text={t}'))
    g.goto('https://app.test/');g.wait_for_selector('.st')
    # フィルター: 警告は押すと読める、完全に隠すものは出ない、場所違いと期限切れは普通に出る
    assert cards()==['90','89','88','87','85','84','82','81','80'],cards();E=g.locator('.flt');assert E.count()==1 and 'ねたばれ' in E.inner_text() and '隠れる言葉' not in E.inner_text();shot('s1filter');E.locator('button').click();assert not E.count() and g.is_visible('text=隠れる言葉')
    # プロフィール: 固定、項目欄、関係、フォロワーの一覧
    g.locator('.st[data-id="89"] .av').click();g.wait_for_selector('.pins .st');wait();assert cards()==['30','41','30'],cards();assert '固定されたトゥート' in g.inner_text('.pins') and g.inner_text('.pact button >> nth=0')=='フォロー' and 'フォローされています' in g.inner_text('.prof')
    assert g.locator('.flds .ok a').get_attribute('href')=='https://example.com/' and 'pwn' not in g.inner_text('.flds') and not small(),small();shot('s2prof')
    assert g.evaluate("(()=>{const b=document.querySelector('.pact').getBoundingClientRect(),i=document.querySelector('.prof .hd').getBoundingClientRect(),h=document.querySelector('.prof h2').getBoundingClientRect();return b.top>=i.bottom&&b.bottom<=h.top})()")
    g.click('.prof~.seg [data-k=r]');assert not g.locator('.pins').count();g.click('.prof~.seg [data-k=p]');assert g.locator('.pins .st').count()==1
    g.click('.nums button:has-text("フォロワー")');g.wait_for_selector('.acc:has-text("じろう")');g.click('#back');wait()
    # 前からのログインには許可がない: 送らずに許可をもらい直し、同じプロフィールに戻る
    g.click('.pact button >> nth=0');g.wait_for_selector('#ask .ok');shot('s3allow');assert not log;g.click('#ask [data-close]');wait();assert not apps
    g.click('.pact button >> nth=0');g.click('#ask .ok');g.wait_for_selector('.pact .btn');assert 'write:follows' in apps[0]['scopes'] and json.loads(g.evaluate("localStorage['potsuri.session']"))['token']=='T2'
    log.clear();wait();g.click('.pact .btn');g.wait_for_selector('.pact >> text=リクエスト済み');assert log==[('POST','/api/v1/accounts/2/follow',None)],log
    g.click('.pact >> text=リクエスト済み');g.click('#ask .del');g.wait_for_selector('.pact .btn');assert log[-1][1].endswith('/unfollow')
    REL['following']=True;g.click('#reload');g.wait_for_selector('.pact >> text=フォロー中');g.click('.pact >> text=フォロー中');assert '承認' in g.inner_text('#ask');g.click('#ask .del');g.wait_for_selector('.pact .btn')
    # プロフィールからミュート・解除
    g.click('.pact .rnd');shot('s4menu');g.click('#menu >> text=この人をミュート');g.wait_for_selector('.chip:has-text("ミュート中")');assert g.locator('.pbox .st').count()==3;g.click('#back');wait();assert cards()==['90','88','87','85','84','81','80'] or not {'89','82','87'}&set(cards()),cards()
    g.click('#menuB');shot('s5main');g.click('#menu >> text=フィルターとミュート');g.wait_for_selector('.tag small');assert '警告を出す' in g.inner_text('.tag small');shot('s6filters');assert not small(),small()
    g.click('text=ミュートした人');g.wait_for_selector('.man .pill');shot('s7mutes');g.click('.man .pill');g.wait_for_selector('.man',state='detached');assert log[-1][1].endswith('/unmute');g.click('#back');wait()
    # フィルターを足す・直す・消す
    g.click('text=言葉を追加');g.click('#sheet >> text=保存');wait();assert '書いてください' in g.inner_text('#toast');g.fill('#sheet .po input','ネタバレ');g.click('text=言葉を増やす');g.locator('#sheet .po input').nth(1).fill('spoiler');g.locator('#sheet .sw').nth(0).check();g.locator('#sheet .sw').nth(5).uncheck();shot('s8edit');assert not small(),small()
    g.click('#sheet .btn');g.wait_for_selector('#sheet',state='hidden');m,p,x=log[-1];assert (m,p)==('POST','/api/v2/filters') and x==dict(title='ネタバレ、spoiler',context=['home','notifications','public','thread'],filter_action='hide',keywords_attributes=[dict(keyword='ネタバレ',whole_word=False),dict(keyword='spoiler',whole_word=True)]),x
    wait();g.click('.tag:has(small)');g.click('#sheet .po button >> nth=1');g.fill('#sheet .po input','ねこ');g.click('#sheet .btn');wait();m,p,x=log[-1];assert (m,p)==('PUT','/api/v2/filters/4') and x['title']=='ねこ' and x['keywords_attributes']==[dict(id='41',keyword='ねこ',whole_word=False),dict(id='42',_destroy=True)] and x['context']==['home'],x
    g.click('.tag:has(small)');g.click('text=フィルターを消す');g.click('#ask .del');wait(500);assert log[-1][:2]==('DELETE','/api/v2/filters/4') and not g.locator('dialog[open]').count()
    g.click('#back');wait(500);assert '89' in cards(),cards()
    # 通報とブロック
    menu(88,'通報する');g.fill('#sheet textarea','めいわく');g.locator('#sheet .poll input').nth(1).check();g.locator('#sheet .sw').check();shot('s9report');g.click('#sheet .btn');g.wait_for_selector('#sheet',state='hidden');assert log[-1]==('POST','/api/v1/reports',dict(account_id='3',status_ids=['88'],category='other',comment='めいわく',forward=True)),log[-1]
    menu(89,'この人をブロック');assert 'フォローも' in g.inner_text('#ask');g.click('#ask [data-close]');wait();assert '89' in cards();menu(89,'この人をブロック');g.click('#ask .del');wait(500);assert log[-1][1].endswith('/2/block') and cards()==['90','88','81','80'],cards()
    # 編集: 元の文・画像・公開範囲が入り、下書きには触らない
    g.locator('.st[data-id="90"] [aria-label=その他]').click();shot('s10more');g.click('#menu >> text=編集する');g.wait_for_selector('#compose[open]');assert g.input_value('#txt')=='まちがい :neko:' and g.input_value('#vis')=='unlisted' and g.is_disabled('#vis') and g.is_disabled('#drb') and g.is_checked('#sens') and g.inner_text('#send')=='保存' and g.locator('.up').count()==1
    g.click('#compose .x');wait();assert not g.locator('dialog[open]').count();menu(90,'編集する');g.wait_for_selector('#compose[open]');g.fill('#txt','なおした');g.fill('.up input','猫の絵');shot('s11edit');g.click('#compose .x');assert g.locator('#ask .sh').count()==2;g.click('#ask [data-close]');wait()
    assert g.evaluate("Object.keys(localStorage).filter(k=>/draft/.test(k))")==[]
    g.click('#send');wait(500);m,p,x=log[-1];assert (m,p)==('PUT','/api/v1/statuses/90') and x==dict(status='なおした',media_ids=['5'],language='ja',spoiler_text='',sensitive=True,media_attributes=[dict(id='5',description='猫の絵')]),x;assert 'なおした' in g.inner_text('.st[data-id="90"]') and not g.locator('dialog[open]').count()
    menu(81,'編集する');g.wait_for_selector('#compose[open]');assert g.input_value('#cwt')=='ちゅうい' and g.input_value('#pollp select')=='0';shot('s12poll');g.fill('#txt','x');g.click('#send');wait(500);x=log[-1][2];assert x['poll']['options']==['あ','い'] and x['poll']['expires_in']>1e6 and x['spoiler_text']=='ちゅうい',x
    menu(80,'編集する');wait(500);assert '編集できません' in g.inner_text('#toast') and not g.locator('dialog[open]').count()
    g.click('.toot');assert g.is_enabled('#vis') and g.is_enabled('#drb') and g.inner_text('#send')=='投稿' and g.input_value('#txt')==''
    # 動画: 1本だけ。壊れていて小さくできないものは送らない（小さくする方は test_video.py）
    V=lambda n,t='video/mp4':dict(name='a.mp4',mimeType=t,buffer=b'x'*n)
    g.set_input_files('#file',V(4000));wait(500);assert '小さくできない形式' in g.inner_text('#toast') and not g.locator('.up').count()
    webm=g.evaluate("async()=>{const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),s=c.captureStream(20),r=new MediaRecorder(s,{mimeType:'video/webm'}),d=[];r.ondataavailable=e=>d.push(e.data);r.start();for(let i=0;i<8;i++){x.fillStyle=i%2?'#e58':'#58a';x.fillRect(0,0,64,64);await new Promise(f=>setTimeout(f,60))}await new Promise(f=>{r.onstop=f;r.stop()});return[...new Uint8Array(await new Blob(d).arrayBuffer())]}")
    assert len(webm)<3000,len(webm);g.set_input_files('#file',dict(name='a.webm',mimeType='video/webm',buffer=bytes(webm)));g.wait_for_selector('.up video');assert '動画を閲覧注意' in g.inner_text('#sensl') and g.is_disabled('#pollb');shot('s13video')
    g.set_input_files('#file',dict(name='a.svg',mimeType='image/png',buffer=b'x'));wait();assert '1本だけ' in g.inner_text('#toast') and g.locator('.up').count()==1
    g.fill('#txt','どうが');g.click('#send');wait(500);assert log[-1][2]['media_ids']==['v1'] and log[-2][1]=='/api/v2/media',log[-2:]
    # 会話のフィルターと、通知のフォローリクエスト
    REL['blocking']=False;g.locator('.st[data-id="88"] .tm').click();g.wait_for_selector('.flt');assert cards()==['88','70','71'],cards();g.click('#done');wait()
    news[:]=[dict(id='9',type='follow_request',account=J),dict(id='8',type='mention',account=J,status=toot(60,'ひみつ',J,filtered=fl('hide','notifications'))),dict(id='7',type='follow',account=J)]
    g.reload();g.wait_for_selector('.st');g.wait_for_selector('#nav .new');assert g.get_attribute('#nav .new','data-n')=='2';g.click('[data-t=bell]');g.wait_for_selector('.req');shot('s14req');assert g.locator('.nsec .nt').count()==2 and not small(),small()
    g.click('.req .btn');g.wait_for_selector('.req:has-text("承認しました")');assert log[-1][1]=='/api/v1/follow_requests/3/authorize'
    g.click('#menuB');g.click('#menu >> text=フォローリクエスト');g.wait_for_selector('.man .req');shot('s15reqs');g.click('.man .pill');g.click('#ask .del');g.wait_for_selector('.man',state='detached');assert log[-1][1]=='/api/v1/follow_requests/2/reject'
    assert not g.evaluate('window.pwn') and g.evaluate('document.documentElement.scrollWidth')==393;print('errs',errs);b.close()
