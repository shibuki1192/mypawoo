// アプリを閉じている間に届いた通知を受け取る。ページの保存（キャッシュ）はしない
'use strict';
// 通知がどのアカウント宛てかの目印。index.html の tagOf と同じ計算にする
const tagOf = async token => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(token)))].slice(0, 8).map(x => x.toString(16).padStart(2, '0')).join('');
const pages = () => self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(all => all.filter(c => c.url.startsWith(new URL('./', self.location).href)));

self.addEventListener('install', () => self.skipWaiting());

self.addEventListener('push', e => e.waitUntil((async () => {
  let d = {};
  try { d = e.data.json(); } catch {}
  const k = d.access_token ? await tagOf(d.access_token) : '', id = String(d.notification_id || Date.now());
  const title = (d.title || '新しい通知があります').replace(/:[A-Za-z0-9_]+:/g, '').trim();
  // iPhoneでは、受け取ったのに何も表示しないと通知が止められるので、必ず表示する
  await self.registration.showNotification(title, { body: d.body || '', icon: d.icon, tag: k + '-' + id, data: { k, id } });
  try { await self.navigator.setAppBadge?.((await self.registration.getNotifications()).length || 1); } catch {}
  for (const c of await pages()) c.postMessage({ type: 'pushed', k, id });
})()));

self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil((async () => {
    // どのアカウントの通知が押されたかを置いておき、開いたページに読ませる
    const c = await caches.open('fumitoot');
    await c.put('open', new Response(JSON.stringify({ k: e.notification.data?.k, at: Date.now() })));
    const page = (await pages())[0];
    if (!page) return self.clients.openWindow('./');
    page.postMessage({ type: 'open' });
    await page.focus();
  })());
});
