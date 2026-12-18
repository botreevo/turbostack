// Scripted players for trying a room out: each joins the room and plays the choices of a file a line each
// (`tools/roomplay.wac` writes them), a move every so often. The server must be dealing the seed the files were made
// for (`ROOM_SEED`). Needs node 22 or later, for its WebSocket.
//
//     node tools/roombots.mjs <ws://host:port> <room code> <name>:<choices file>:<ms a move> ... [--start]
//
// With `--start` the first of them starts the match once all are in, as the room's first seat; without it they wait
// for whoever is. A player stops when its file runs out or the referee says its game is over.
import { readFileSync } from 'node:fs';

const [base, code, ...rest] = process.argv.slice(2);
const start = rest.includes('--start');
const specs = rest.filter(a => a !== '--start').map(a => { const [name, file, ms] = a.split(':'); return { name, file, ms: Number(ms) }; });
if (!base || !code || specs.length === 0) { console.error('usage: roombots.mjs <ws://host:port> <code> <name>:<file>:<ms> ... [--start]'); process.exit(2); }
let seated = 0;
const bots = specs.map((spec, index) => {
  const choices = readFileSync(spec.file, 'utf8').trim().split('\n').map(Number);
  const ws = new WebSocket(`${base}/api/room/${code}`);
  const bot = { ws, seat: -1, n: 0, pieces: {}, over: false, timer: null };
  const play = () => {
    if (bot.over || bot.n >= choices.length || bot.pieces[bot.n + 1] === undefined) return;
    bot.n++;
    ws.send(JSON.stringify({ t: 'move', n: bot.n, choice: choices[bot.n - 1] }));
  };
  ws.onopen = () => setTimeout(() => ws.send(JSON.stringify({ t: 'hello', name: spec.name, token: '', watch: 0 })), 150 * index);
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.t === 'you') {
      if (bot.seat < 0 && m.seat >= 0) { seated++; }
      bot.seat = m.seat;
      if (start && seated === specs.length && bots[0].seat === 0 && !bots[0].started) { bots[0].started = true; setTimeout(() => bots[0].ws.send('{"t":"start"}'), 500); }
    }
    if (m.t === 'piece') bot.pieces[m.n] = m.piece;
    if (m.t === 'go') bot.timer = setInterval(play, spec.ms);
    if (m.t === 'placed' && m.seat === bot.seat && m.over) bot.over = true;
    if (m.t === 'won' && m.seat === bot.seat) { bot.over = true; console.log(`${spec.name}: place ${m.place}`); }
    if (m.t === 'no') console.log(`${spec.name}: refused, ${m.why}`);
    if (m.t === 'done') { clearInterval(bot.timer); ws.close(); }
  };
  ws.onerror = () => { console.error(`${spec.name}: no room answers at ${base} to ${code}`); process.exit(1); };
  return bot;
});
