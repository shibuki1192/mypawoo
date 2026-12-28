# iPhoneの大きい写真を、サーバーの上限に合わせてから投稿する。写真は、その場で作る作り物（上が青、下が赤）
import base64,json,re,tempfile
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent;OUT=Path(tempfile.gettempdir())/'fumitoot-shots';OUT.mkdir(exist_ok=True)
html=(ROOT/'index.html').read_text();MAX=10485760;PX=16777216;lim=dict(size=MAX,px=PX,ok=True);sent=[];asks=[]
def handle(r):
    q=r.request;p=urlparse(q.url).path;h={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    if q.method=='OPTIONS':return r.fulfill(status=200,headers=h)
    def j(d,s=200):r.fulfill(status=s,headers=h,content_type='application/json',body=json.dumps(d))
    if p=='/i.svg':return r.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg"/>')
    if p=='/api/v1/instance':asks.append(1);return j(dict(configuration=dict(media_attachments=dict(image_size_limit=lim['size'],image_matrix_limit=lim['px'])))if lim['ok'] else {})
    if p=='/api/v2/media':return j(dict(id='m1'))if lim['ok']!='no' else j(dict(error='6048x8064 images are not supported'),422)
    if p=='/api/v1/statuses':sent.append(json.loads(q.post_data));return j(dict(id='9',account=dict(id='1',acct='w',username='w',display_name='w',avatar='https://pawoo.net/i.svg',emojis=[]),content='',created_at='2026-12-26T10:00:00Z',emojis=[],mentions=[],tags=[],media_attachments=[],visibility='public',spoiler_text=''))
    j([])
S=dict(host='pawoo.net',token='T',id='c',secret='s',scope='read',max=500,vis='public',me=dict(id='1',acct='w',name='w',avatar='https://pawoo.net/i.svg'))
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport=dict(width=393,height=852),has_touch=True,locale='ja-JP');errs=[]
    c.route('https://pawoo.net/**',handle);c.route_web_socket(re.compile('^wss:'),lambda w:None);c.route('https://app.test/**',lambda r:r.fulfill(content_type='text/html',body=html))
    c.add_init_script("localStorage['potsuri.session']=%s;const o=FormData.prototype.append;FormData.prototype.append=function(k,v){if(k=='file')window.sentFile=v;return o.call(this,k,v)};const b=HTMLCanvasElement.prototype.toBlob;HTMLCanvasElement.prototype.toBlob=function(f,...a){b.call(this,x=>setTimeout(f,window.slow||0,x),...a)}"%json.dumps(json.dumps(S)))
    g=c.new_page();g.set_default_timeout(30000);g.on('pageerror',lambda e:errs.append(str(e)));g.on('console',lambda m:m.type=='error' and '422' not in m.text and errs.append(m.text))
    g.goto('https://app.test/')
    def pic(w,h,type='image/jpeg',space='srgb',noise=0,clear=False):
        s=g.evaluate("""async([w,h,type,colorSpace,noise,clear])=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{colorSpace});if(!clear){x.fillStyle='#00f';x.fillRect(0,0,w,h/2)}x.fillStyle='#f00';x.fillRect(0,h/2,w,h/2);
          if(noise){const d=x.getImageData(0,h/4,w,h/2);for(let i=0;i<d.data.length;i++)if(i%4<3)d.data[i]=Math.random()*256;x.putImageData(d,0,h/4)}
          const b=await new Promise(k=>c.toBlob(k,type,.95));return await new Promise(k=>{const r=new FileReader();r.onload=()=>k(r.result.split(',')[1]);r.readAsDataURL(b)})}""",[w,h,type,space,noise,clear])
        return dict(name='IMG.'+type[6:],mimeType=type,buffer=base64.b64decode(s))
    # iPhoneの写真と同じく、向きの情報（右に90度回して見る）を付ける
    def turn(f):return {**f,'buffer':f['buffer'][:2]+b'\xff\xe1\x00\x22Exif\0\0MM\0*\0\0\0\x08\0\x01\x01\x12\0\x03\0\0\0\x01\0\x06\0\0\0\0\0\0'+f['buffer'][2:]}
    info=lambda:g.evaluate("""async()=>{const f=sentFile,m=await createImageBitmap(f),x=document.createElement('canvas').getContext('2d');x.drawImage(m,0,0,50,50);const p=(X,Y)=>[...x.getImageData(X,Y,1,1).data];
      const t=new TextDecoder('latin1').decode(await f.arrayBuffer()).slice(0,9e4).replace(/\\0/g,'');return{w:m.width,h:m.height,size:f.size,type:f.type,tl:p(3,3),tr:p(46,3),low:p(25,47),p3:/Display P3|DisplayP3|P3/.test(t.slice(0,3000))}}""")
    def add(*f):g.click('.toot');g.set_input_files('#file',list(f))
    ready=lambda:g.wait_for_selector('#send:not([disabled])')
    def post():ready();g.click('#send');g.wait_for_selector('#compose',state='hidden');return info()
    # ふつうの大きさは、上限も聞かずにそのまま
    small=pic(1200,1600);n=len(asks);add(small);x=post();assert x['size']==len(small['buffer']) and len(asks)==n and sent.pop()['media_ids']==['m1'],x
    # 書き出しをわざと遅くして、途中の画面を確かめる
    # 今回の写真（6048x8064、約4900万画素）。上限いっぱいの大きさにする。その間は投稿できず、書いている説明は消えない
    big=pic(6048,8064,space='display-p3');g.evaluate('slow=1500');add(big);g.wait_for_selector('.up p:has-text("整えています")');assert g.is_disabled('#send');g.fill('.up input','せつ');g.evaluate("window.box=document.querySelector('.up input')")
    g.wait_for_selector('.up p:has-text("縮めました")');assert '6048×8064 から 3547×4729' in g.inner_text('.up p'),g.inner_text('.up p');assert g.evaluate("box.isConnected&&document.activeElement===box&&box.value==='せつ'");g.screenshot(path=OUT/'photo.png')
    x=post();assert PX*.99<x['w']*x['h']<=PX and x['size']<MAX and x['type']=='image/jpeg' and x['p3'] and x['tl'][2]>200 and x['low'][0]>200,x
    # 横向きで記録された写真も、見た目の向きのまま。上限に収まる2400万画素級はサーバーしだい
    add(turn(pic(8064,6048)));x=post();assert abs(x['w']/x['h']-.75)<.001 and not x['p3'] and x['tl'][0]>200 and x['tr'][2]>200,x
    lim.update(px=33177600);g.reload();mid=pic(4284,5712);add(mid);x=post();assert x['size']==len(mid['buffer']),x
    # 容量だけ超えるときは、縦横は変えない
    lim.update(px=PX,size=4000000);g.reload();f=pic(3000,4000,noise=1);assert len(f['buffer'])>4e6;add(f);g.wait_for_selector('.up p:has-text("MB にしました"),.up p:has-text("縮めました")');x=post();assert x['size']<4000000 and x['type']=='image/jpeg',x
    lim.update(size=MAX);g.reload();f=pic(3000,4000,'image/png',noise=1);assert len(f['buffer'])>MAX;add(f);x=post();assert (x['w'],x['h'])==(3000,4000) and x['size']<MAX and x['type']=='image/jpeg',x
    # PNGの透明な所は残す。上限が分からないときは、Pawooの値を使う
    lim.update(ok=False);g.reload();add(pic(5000,5000,'image/png',clear=True));x=post();assert x['type']=='image/png' and x['tl'][3]==0 and x['w']==4096,x
    # 何枚も選んだとき、途中で外したとき、閉じたとき
    lim.update(ok=True);g.reload();g.evaluate('slow=1000');add(big,small,big,small);g.wait_for_selector('.up p');g.click('.up button');ready();assert g.locator('.up').count()==3 and g.locator('.up p').count()==1;x=post();assert len(sent.pop()['media_ids'])==3
    add(big);g.wait_for_selector('.up p');g.click('#compose .x');g.click('#ask .del');g.wait_for_selector('#compose',state='hidden');g.wait_for_timeout(1500);g.click('.toot');assert not g.locator('.up').count();g.click('#compose .x');g.wait_for_selector('#compose',state='hidden')
    # 大きいGIFは動きが止まるので作り直さず、理由を出す。読めないHEICも同じ
    add(dict(name='a.gif',mimeType='image/gif',buffer=b'GIF89a'+b'\0'*MAX));g.wait_for_selector('#toast:has-text("10MB以上のGIF")');assert not g.locator('.up').count()
    g.set_input_files('#file',dict(name='a.heic',mimeType='image/heic',buffer=b'x'));g.wait_for_selector('#toast:has-text("読み込めませんでした")');assert not g.locator('.up').count()
    # それでもサーバーに断られたら、日本語で出す
    lim.update(ok='no');g.set_input_files('#file',small);ready();g.click('#send');g.wait_for_selector('#toast:has-text("サーバーに断られました")')
    print('errs',errs);b.close()
