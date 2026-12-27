# 大きい動画を小さくしてから投稿する。clip.mov は縦向きに回した4秒の作り物（640x360、60コマ/秒、音つき）
import json,re,tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text();CLIP=ROOT/'tests/clip.mov';SIZE=CLIP.stat().st_size;lim=dict(size=280000,px=2304000);sent=[]
def handle(r):
    q=r.request;p=urlparse(q.url).path;h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=h)
    def j(d):r.fulfill(headers=h,content_type='application/json',body=json.dumps(d))
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg"/>')
    if p=='/api/v1/instance':return j(dict(configuration=dict(media_attachments=dict(video_size_limit=lim['size'],video_matrix_limit=lim['px']))))
    if p=='/api/v2/media':return j(dict(id='v1'))
    if p=='/api/v1/statuses':sent.append(json.loads(q.post_data));return j(dict(id='9',account=dict(id='1',acct='w',username='w',display_name='w',avatar='https://pawoo.net/i.svg',emojis=[]),content='',created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],visibility='public',spoiler_text=''))
    j([])
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read',max=500,vis='public',me=dict(id='1',acct='w',name='w',avatar='https://pawoo.net/i.svg'))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),has_touch=True,locale='ja-JP');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("localStorage['potsuri.session']=%s;const o=FormData.prototype.append;FormData.prototype.append=function(k,v){if(k=='file')window.sentFile=v;return o.call(this,k,v)}"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(30000);g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and errs.append(m.text+' '+m.location['url']))
    g.goto('https://app.test/');toast=lambda:g.inner_text('#toast')
    # 送ったファイルを再生できるか。大きさ、長さ、音声があるか、色のある絵が出るか
    info=lambda:g.evaluate("""async()=>{const v=document.createElement('video');v.muted=true;v.src=URL.createObjectURL(sentFile);await new Promise((ok,ng)=>{v.onloadeddata=ok;v.onerror=()=>ng(Error('再生できない'))});v.currentTime=2;await new Promise(f=>v.onseeked=f);
      const a=await new AudioContext().decodeAudioData(await sentFile.arrayBuffer()),x=document.createElement('canvas').getContext('2d');x.drawImage(v,0,0,50,50);const p=(X,Y)=>[...x.getImageData(X,Y,1,1).data].slice(0,3);
      return{w:v.videoWidth,h:v.videoHeight,t:v.duration,audio:a.duration,loud:Math.max(...a.getChannelData(0).slice(20000,40000)),top:p(10,3),low:p(10,47),size:sentFile.size,type:sentFile.type}}""")
    def post():g.click('#send');g.wait_for_selector('#compose',state='hidden');return info()
    # 上限を超える: 進み具合を出し、その間は投稿できない。文は書ける
    g.click('.toot');g.fill('#txt','どうが');g.set_input_files('#file',CLIP);g.wait_for_selector('.work');assert g.is_disabled('#send') and '小さくしています' in g.inner_text('.work');g.fill('#txt','どうがです');assert g.is_disabled('#send');g.screenshot(path=OUT/'v1work.png')
    g.wait_for_selector('.up p');assert 'に小さくしました' in g.inner_text('.up p') and g.is_enabled('#send');g.screenshot(path=OUT/'v2done.png')
    x=post();assert x['size']<=lim['size']<SIZE and x['type']=='video/mp4' and x['h']>x['w']>=100 and abs(x['w']/x['h']-.5625)<.02 and abs(x['t']-4)<.1 and abs(x['audio']-4)<.15 and x['loud']>.05,x
    assert x['top'][2]>150 and x['top'][0]<90 and x['low'][0]>150 and x['low'][2]<90,x;assert sent.pop()['media_ids']==['v1']
    # 容量は足りていて、画面だけ大きすぎるとき
    lim.update(size=41943040,px=100000);g.click('.toot');g.set_input_files('#file',CLIP);g.wait_for_selector('.up p');x=post();assert x['w']*x['h']<=100000 and x['h']>x['w'],x
    # 収まっていれば、そのまま送る
    lim.update(px=2304000);g.click('.toot');g.set_input_files('#file',CLIP);g.wait_for_selector('.up');assert not g.locator('.work,.up p').count();g.click('#send');g.wait_for_selector('#compose',state='hidden');assert g.evaluate('sentFile.size')==SIZE
    # 途中で外す・閉じると、やめる。長すぎるものは理由を出す
    lim.update(size=280000);g.click('.toot');g.set_input_files('#file',CLIP);g.wait_for_selector('.work');g.click('.up button');assert not g.locator('.up').count();g.wait_for_timeout(1500);assert not g.locator('.up').count()
    g.set_input_files('#file',CLIP);g.wait_for_selector('.work');g.click('#compose .x');g.click('#ask .del');g.wait_for_selector('#compose',state='hidden');g.wait_for_timeout(1000);g.click('.toot');assert not g.locator('.up').count()
    lim.update(size=120000);g.set_input_files('#file',CLIP);g.wait_for_selector('#toast:has-text("長すぎて")');assert not g.locator('.up').count()
    print('errs',errs);b.close()
