// アプリを閉じている間に届いた通知を受け取る。ページの保存（キャッシュ）はしない
'use strict';
// 通知がどのアカウント宛てかの目印。index.html の tagOf と同じ計算にする
const tagOf = async token => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(token)))].slice(0, 8).map(x => x.toString(16).padStart(2, '0')).join('');
const pages = () => self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(all => all.filter(c => c.url.startsWith(new URL('./', self.location).href)));

// 種類ごとの、サーバーから届く題名の決まり文句と、短くした題名。長いとiPhoneで途中で切れるため
const SHORT = {
  favourite: ['さんにお気に入りに登録されました', '⭐ ', 'さん'],
  reblog: ['さんにブーストされました', '🔁 ', 'さん'],
  mention: ['さんに返信されました', '💬 ', 'さん'],
  follow: ['さんにフォローされています', '👤 ', 'さんがフォロー'],
  follow_request: ['さんからのフォローリクエスト', '🙋 ', 'さんがフォロー申請'],
  poll: [' さんの投票が終了しました', '📊 ', 'さんの投票が終了'],
  status: ['さんが投稿しました', '📝 ', 'さんが投稿'],
  update: ['さんが投稿を更新しました', '✏️ ', 'さんが編集'],
};
// 決まり文句と違うとき（サーバーの言語が日本語以外など）は、届いた題名のまま出す
function titleOf(d) {
  const t = d.title || '新しい通知があります', plain = s => s.replace(/:[A-Za-z0-9_]+:/g, '').trim(), s = SHORT[d.notification_type];
  if (!s || !t.endsWith(s[0])) return plain(t) || t;
  const name = t.slice(0, -s[0].length);
  return s[1] + (plain(name) || name.trim()) + s[2];
}

self.addEventListener('install', () => self.skipWaiting());

self.addEventListener('push', e => e.waitUntil((async () => {
  let d = {};
  try { d = e.data.json(); } catch {}
  const k = d.access_token ? await tagOf(d.access_token) : '', id = String(d.notification_id || Date.now());
  // iPhoneでは、受け取ったのに何も表示しないと通知が止められるので、必ず表示する
  await self.registration.showNotification(titleOf(d), { body: d.body || '', icon: d.icon, tag: k + '-' + id, data: { k, id } });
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
