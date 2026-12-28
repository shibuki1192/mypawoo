# アプリを閉じている間の通知: 許可のやり直し、登録、受け取り（sw.js）、押したときの動き、オフ
# 本物の配信サーバーは使わず、登録の部分だけ偽物にして、届いたことにして確かめる
src=open(__import__('pathlib').Path(__file__).with_name('test_main.py')).read().split('with sync_playwright')[0];exec(src)
import threading,hashlib,functools
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://localhost:{srv.server_port}/'
C2=acc(8,'chigau');state=dict(tok=0,who=A,subs={},apps=[],auth=[],revoked=[],users={},deny=False)
def h4(r):
    q=r.request;u=urlparse(q.url);p=u.path;tok=q.headers.get('authorization','')[7:]
    H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    j=lambda d,s=200:r.fulfill(status=s,headers=H,content_type='application/json',body=json.dumps(d))
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=H)
    if p=='/api/v1/apps':state['apps'].append(json.loads(q.post_data));return j(dict(client_id='c',client_secret='s',**({} if state.get('v5') else dict(vapid_key='BAECAw=='))))
    if p=='/api/v2/instance':return j(dict(configuration=dict(vapid=dict(public_key='BAECAw==') if state['v5']!='nokey' else {}))) if state.get('v5') else j({},404)
    if p=='/oauth/authorize':state['auth'].append(u.query);return handle(r)
    if p=='/oauth/token':state['tok']+=1;t='T%d'%state['tok'];state['users'][t]=state['who'];return j(dict(access_token=t,scope=json.loads(q.post_data)['scope']))
    if p=='/oauth/revoke':t=parse_qs(q.post_data)['token'][0];state['revoked'].append(t);state['subs'].pop(t,None);return j({})
    if p=='/api/v1/push/subscription':
        if q.method=='POST':state['subs'][tok]=json.loads(q.post_data)
        if q.method=='DELETE':state['subs'].pop(tok,None);return j({})
        return j(dict(endpoint=state['subs'][tok]['subscription']['endpoint'])) if tok in state['subs'] else j({},404)
    if p.endswith('verify_credentials'):return j(state['users'][tok])
    class Q:method=q.method;url=q.url;headers={**q.headers,'authorization':'Bearer T'};post_data=None
    class R:request=Q;fulfill=r.fulfill
    return handle(R)
FAKE="""{let sub=null;const mk=k=>({endpoint:'https://push.example/1',options:{applicationServerKey:k.buffer},toJSON(){return{endpoint:this.endpoint,keys:{p256dh:'P',auth:'A'}}},unsubscribe(){sub=null;window.unsub=1;return Promise.resolve(true)}});
PushManager.prototype.getSubscription=async()=>sub;PushManager.prototype.subscribe=async o=>{if(!o.userVisibleOnly)throw 1;return sub=mk(o.applicationServerKey)}}"""
tag=lambda t:hashlib.sha256(t.encode()).hexdigest()[:16]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chromium');c=b.new_context(viewport=dict(width=393,height=852),device_scale_factor=2,has_touch=True,locale='ja-JP');g=c.new_page();errs=[];g.set_default_timeout(5000)
    g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and '404' not in m.text and 'apple-touch-icon' not in m.text and errs.append(m.text))
    c.route('https://pawoo.net/**',h4);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.add_init_script(FAKE)
    c.grant_permissions(['notifications'],origin=U[:-1])
    def until(f):
        for _ in range(80):
            if f():return
            g.wait_for_timeout(50)
        raise AssertionError('終わらない')
    acct=lambda:g.evaluate("JSON.parse(localStorage['potsuri.session'])")
    def settings():g.click('#menuB');g.click('#menu >> text=通知の設定');g.wait_for_selector('.set')
    SW='.set .sw'
    # 前の版でログインした人（許可に push がない）
    g.goto(U);g.click('#lf .btn');g.wait_for_selector('.st');assert 'push' in state['apps'][0]['scopes']
    g.evaluate("for(const k of ['session','accounts']){const v=JSON.parse(localStorage['potsuri.'+k]);[v].flat().forEach(a=>{delete a.scope;delete a.vapid});localStorage['potsuri.'+k]=JSON.stringify(v)}");g.reload();g.wait_for_selector('.st')
    settings();assert not g.is_checked(SW) and '許可画面が一度開きます' in g.inner_text('.set');g.wait_for_timeout(200);g.screenshot(path=OUT/'p1off.png')
    # 別のアカウントで許可されたら、何も変えずに知らせる
    state['who']=C2;g.click(SW);g.wait_for_selector('#toast:popover-open');assert '別のアカウント' in g.inner_text('#toast') and acct()['token']=='T1' and 'T2' in state['revoked'] and not state['subs']
    # 同じアカウントなら、戻ってきて自動でオンになる。前の許可は取り消す
    state['who']=A;g.wait_for_selector('.st');settings();g.click(SW);until(lambda:'T3' in state['subs']);until(lambda:acct().get('push') and g.is_checked(SW));assert 'force_login' not in state['auth'][-1] and 'T1' in state['revoked'] and g.evaluate("JSON.parse(localStorage['potsuri.accounts']).length")==1
    d=state['subs']['T3'];assert d['subscription']==dict(endpoint='https://push.example/1',keys=dict(p256dh='P',auth='A')) and d['data']['alerts']['favourite'] is True;g.wait_for_timeout(200);g.screenshot(path=OUT/'p2on.png')
    # サーバー側の登録が消えていたら、開いたときに直す
    state['subs'].clear();g.reload();until(lambda:'T3' in state['subs'])
    # 届いたら必ず表示する
    cdp=c.new_cdp_session(g);regs=[];cdp.on('ServiceWorker.workerRegistrationUpdated',lambda e:regs.extend(e['registrations']));cdp.send('ServiceWorker.enable');until(lambda:regs)
    # 表示している途中で一覧を見にいくと、Chromiumが記録を消してしまうことがあるので、sw.js から届いた合図を待つ
    g.evaluate("()=>{window.M=0;navigator.serviceWorker.addEventListener('message',()=>M++)}")
    def push(i,raw=None):
        n=g.evaluate('M');cdp.send('ServiceWorker.deliverPushMessage',dict(origin=U[:-1],registrationId=regs[0]['registrationId'],data=raw or json.dumps(dict(access_token='T3',notification_id=i,notification_type='favourite',title='hana :cat:さんにお気に入りに登録されました',body='猫の絵'))));until(lambda:g.evaluate('M')>n)
    shade=lambda:g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.getNotifications()).then(a=>a.map(n=>[n.title,n.body,n.data.k,n.data.id]))")
    hide=lambda v:g.evaluate("v=>{Object.defineProperty(document,'hidden',{value:v,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}",v)
    # Chromiumは起動して最初の通知の記録を取りこぼすことがあるので、記録されるまで出して慣らしておく
    until(lambda:(g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.showNotification('準備',{data:{}}))"),g.wait_for_timeout(300),shade())[-1]);g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.getNotifications()).then(a=>a.forEach(n=>n.close()))");until(lambda:not shade())
    hide(True);push(7);until(shade);assert shade()==[['⭐ hanaさん','猫の絵',tag('T3'),'7']],shade()
    push(0,raw='こわれた文字');until(lambda:len(shade())==2);assert '新しい通知があります' in [x[0] for x in shade()]
    # 開いているときに届いたら、アプリ内のお知らせに任せて片づける
    hide(False);push(8);until(lambda:'8' not in [x[3] for x in shade()]);assert '7' in [x[3] for x in shade()]
    # 題名は種類ごとに短くする。知らない文や、絵文字だけの名前でも崩れない
    w=c.service_workers[0]
    for t,a,z in(('favourite','アイマスKRさんにお気に入りに登録されました','⭐ アイマスKRさん'),('reblog','花さんにブーストされました','🔁 花さん'),('mention','花さんに返信されました','💬 花さん'),('follow','花さんにフォローされています','👤 花さんがフォロー'),('follow_request','花さんからのフォローリクエスト','🙋 花さんがフォロー申請'),('poll','花 さんの投票が終了しました','📊 花さんの投票が終了'),('status','花さんが投稿しました','📝 花さんが投稿'),('update','花さんが投稿を更新しました','✏️ 花さんが編集'),('favourite',':cat:さんにお気に入りに登録されました','⭐ :cat:さん'),('favourite','hana favourited your post','hana favourited your post'),('admin.sign_up','花さんがサインアップしました','花さんがサインアップしました')):
        r=w.evaluate('d=>titleOf(d)',dict(notification_type=t,title=a));assert r==z,(r,z)
    # 押すと通知タブが開き、見た分は片づく
    assert g.get_attribute('[data-t=home]','aria-current')=='page'
    CLICK="async()=>{const n=(await registration.getNotifications()).find(n=>n.data.id==='7');const e=new NotificationEvent('notificationclick',{notification:n});dispatchEvent(e)}"
    w.evaluate(CLICK);until(lambda:g.get_attribute('[data-t=bell]','aria-current')=='page');until(lambda:'7' not in [x[3] for x in shade()])
    # アプリが終了していても、置いてある印を読んで通知タブから始まる。古い印は無視する
    put="([k,at])=>caches.open('fumitoot').then(c=>c.put('open',new Response(JSON.stringify({k,at:Date.now()-at}))))"
    g.evaluate(put,[tag('T3'),0]);g.reload();until(lambda:g.get_attribute('[data-t=bell]','aria-current')=='page')
    g.click('[data-t=home]');g.evaluate(put,[tag('T3'),90000]);g.reload();g.wait_for_selector('.st');g.wait_for_timeout(500);assert g.get_attribute('[data-t=home]','aria-current')=='page'
    # オフ
    settings();assert g.is_checked(SW);g.click(SW);until(lambda:'T3' not in state['subs']);until(lambda:not acct()['push']);assert not g.is_checked(SW)
    # 許可済みなら、オンに戻すときログインはいらない。ログアウトで登録も消える
    n=len(state['auth']);g.click(SW);until(lambda:'T3' in state['subs']);until(lambda:acct()['push']);assert len(state['auth'])==n;g.click('#back');g.wait_for_timeout(300)
    g.click('#menuB');g.click('#menu >> text=ログアウト');g.click('#ask .del');g.wait_for_selector('#login:visible');until(lambda:'T3' in state['revoked']);assert not state['subs'] and g.evaluate('window.unsub')==1
    # 使えない開き方のときは、手順を出す
    g2=c.new_page();g2.add_init_script("delete window.PushManager");g2.goto(U);g2.click('#lf .btn');g2.wait_for_selector('.st');g2.click('#menuB');g2.click('#menu >> text=通知の設定');g2.wait_for_selector('.set ol');assert g2.is_disabled(SW);g2.wait_for_timeout(200);g2.screenshot(path=OUT/'p3no.png')
    # Mastodon 5.0以降: アプリの登録で鍵がもらえないので、サーバーの情報から取る。許可画面には戻らない
    state['v5']=1;c2=b.new_context(viewport=dict(width=393,height=852),has_touch=True,locale='ja-JP');c2.route('https://pawoo.net/**',h4);c2.route_web_socket(re.compile('^wss:'),lambda w:None);c2.add_init_script(FAKE);c2.grant_permissions(['notifications'],origin=U[:-1])
    g=c2.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:errs.append(str(e)));g.goto(U);g.click('#lf .btn');g.wait_for_selector('.st');assert not acct().get('vapid');n=len(state['auth']);t=acct()['token']
    settings();state['v5']='nokey';g.click(SW);g.wait_for_selector('#toast:popover-open');until(lambda:'使えません' in g.inner_text('#toast'));assert not g.is_checked(SW)
    state['v5']=1;g.click(SW);until(lambda:t in state['subs']);until(lambda:acct().get('push') and acct().get('vapid')=='BAECAw==');assert len(state['auth'])==n
    # 知らせる種類が増えたら、前からの登録も一度だけ直す
    assert state['subs'][t]['data']['alerts']['quote'] is True;state['subs'][t]['data']['alerts']={};g.evaluate("for(const k of ['session','accounts']){const v=JSON.parse(localStorage['potsuri.'+k]);[v].flat().forEach(a=>delete a.al);localStorage['potsuri.'+k]=JSON.stringify(v)}");g.reload();until(lambda:state['subs'][t]['data']['alerts'].get('emoji_reaction'))
    print('errs',errs);b.close()
