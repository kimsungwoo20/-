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
