// ws MQTT brokers on given ports; "dead" ports accept TCP but never answer
const aedes = require('aedes'), http = require('http'), ws = require('websocket-stream'), net = require('net');
module.exports = {
  live(port) { const a = aedes(); const s = http.createServer(); ws.createServer({ server: s }, a.handle); return new Promise(r => s.listen(port, () => r({ close: () => new Promise(z => { s.close(); a.close(z); }) }))); },
  dead(port) { const socks = []; const s = net.createServer(c => socks.push(c)); return new Promise(r => s.listen(port, () => r({ close: () => { socks.forEach(c => c.destroy()); s.close(); } }))); },
};
// TCP proxy in front of a live broker: delays the connection by `delay` ms; .drop() kills current sockets
module.exports.slow = (port, target, delay) => {
  const socks = [];
  const s = net.createServer(c => { c.pause(); setTimeout(() => { const u = net.connect(target, '127.0.0.1', () => { c.pipe(u); u.pipe(c); c.resume(); }); socks.push(c, u); u.on('error', () => c.destroy()); c.on('error', () => u.destroy()); }, delay); });
  return new Promise(r => s.listen(port, () => r({ drop: () => socks.splice(0).forEach(x => x.destroy()), close: () => { socks.forEach(x => x.destroy()); s.close(); } })));
};
// proxy with per-chunk lag; .cut() drops current sockets and refuses new ones (that path goes dead)
module.exports.lag = (port, target, delay) => {
  const socks = []; let dead = false;
  const s = net.createServer(c => {
    if (dead) { c.destroy(); return; }
    const u = net.connect(target, '127.0.0.1'); socks.push(c, u);
    const pipe = (from, to) => from.on('data', d => setTimeout(() => { if (!to.destroyed) to.write(d); }, delay));
    pipe(c, u); pipe(u, c); u.on('error', () => c.destroy()); c.on('error', () => u.destroy()); u.on('close', () => c.destroy()); c.on('close', () => u.destroy());
  });
  return new Promise(r => s.listen(port, () => r({ cut: () => { dead = true; socks.splice(0).forEach(x => x.destroy()); }, close: () => { dead = true; socks.forEach(x => x.destroy()); s.close(); } })));
};
// 판을 보관(retain)해 주지 않는 중계 서버: 방을 만든 기기가 직접 대답해야 찾을 수 있음
module.exports.forgetful = port => { const a = aedes({ authorizePublish: (c, p, cb) => { p.retain = false; cb(null); } }); const s = http.createServer(); ws.createServer({ server: s }, a.handle); return new Promise(r => s.listen(port, () => r({}))); };
