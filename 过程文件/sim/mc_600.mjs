// 锁妖塔 · 数值蒙特卡洛跑批器（600 局）
// 目的：照抖音那条“四套数学公式”里的第 4 招，把同一套数值模型反复跑，
//       看 TTK（打一只怪要几秒）/ 同屏怪数 / 每层清怪时间 是否落在目标带。
//
// 这是「数值模型仿真 v1」：
//   - ENEMY 基础表、ROOM_TYPES、楼层倍率，全部从 锁妖塔.html 里实时抽取（不手抄）；
//   - 玩家侧用 DPS 模型（pAtk × rate），不是逐帧跑真引擎，所以不建模走位/躲避/多弹；
//   - 房间图用随机抽样近似（每层 5~7 间，按权重抽类型）。
// 它回答的是“打多久、会不会满屏、哪层变慢”，不是“这局会不会死”。
//
// 用法：node 过程文件/sim/mc_600.mjs   → 生成 report.md 并打印摘要
//
// 校准点：DPS 模型只算单发单体，忽略穿透/多弹/增伤被动，所以算出来的 TTK 是「上限（偏悲观）」，
//        实机 TTK 通常更短。要精确，就用游戏内 F9 监控面板读真实值回来改 PROFILES。

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '../..');
const HTML = path.join(ROOT, '锁妖塔.html');
const src = fs.readFileSync(HTML, 'utf8');

// ---------- 从 HTML 里抽取真实常数 ----------
function balanced(s, start, open, close) {
  let d = 0;
  for (let i = start; i < s.length; i++) {
    if (s[i] === open) d++;
    else if (s[i] === close) { d--; if (d === 0) return i; }
  }
  throw new Error('unbalanced at ' + start);
}
function sliceAfter(marker, open, close) {
  const i = src.indexOf(marker);
  if (i < 0) throw new Error('marker not found: ' + marker);
  const start = sIndexOf(src, open, i);
  const end = balanced(src, start, open, close);
  return src.slice(start, end + 1);
}
function sIndexOf(s, ch, from) { const j = s.indexOf(ch, from); if (j < 0) throw new Error('open not found'); return j; }

const ENEMY = new Function('return ' + sliceAfter('const base={', '{', '}'))();          // 锁妖塔.html:2397 base 表
const ROOM_TYPES = new Function('return ' + sliceAfter('const ROOM_TYPES=[', '[', ']'))(); // 锁妖塔.html:1648

// ---------- 从游戏复刻的纯函数（与源码同式）----------
function floorStage(f) { return f <= 3 ? 0 : f <= 6 ? 1 : 2; }
function floorStrMul(f) { return Math.pow(2.6, (f - 1) / 8); } // 与游戏 floorHpMul 一致（方案C连续层增）
function mobPool(f) { const p = ['bone', 'fox', 'tree', 'evil']; if (f >= 2) p.push('stone'); if (f >= 3) p.push('ghost'); if (f >= 4) p.push('talisman'); if (f >= 6) p.push('stone', 'ghost'); if (f >= 8) p.push('talisman', 'ghost'); return p; }
function weekMul(week, floor) { return (1 + 0.55 * (week - 1)) * (1 + 0.10 * (floor - 1)) * floorStrMul(floor); }

// ---------- 玩家战力档位（假设值，可按实机 F9 读数改）----------
// week=周目，realm/phase=境界·小期（realmAtk=1.2^step, realmRate=1.1^step），permAtk/permRate=轮回殿永久加点次数
const PROFILES = [
  { id: 'P0 新手', week: 1, realm: 0, phase: 0, permAtk: 0,  permRate: 0 },
  { id: 'P1 中期', week: 4, realm: 2, phase: 1, permAtk: 6,  permRate: 4 },
  { id: 'P2 后期', week: 8, realm: 4, phase: 2, permAtk: 12, permRate: 8 },
];
function dpsOf(pr) {
  const step = pr.realm + pr.phase / 3;
  const realmAtk = Math.pow(1.2, step), realmRate = Math.pow(1.1, step);
  const atk = 12 * (1 + pr.permAtk * 0.03) * realmAtk;
  const rate = 2 * (1 + pr.permRate * 0.025) * realmRate;
  return atk * rate;
}

const RUNS_PER_PROFILE = 200;          // 3 档 × 200 = 600 局
const FLOORS = 9;
const ROOMS_PER_FLOOR = [5, 7];
// 目标带（对齐视频口径 + 你这游戏的房间制）
const TARGET = { ttkBand: [1.0, 2.5], opening: [1.2, 1.4], peakMax: 9, fullFracMax: 0.20 };
const PLAYER_GROWTH = 0.126; // 方案C：每下一层玩家射速+12.6%，与怪物层增同斜率

function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function pickW(list, rng) { let tot = 0; for (const x of list) tot += x.weight; let r = rng() * tot; for (const x of list) { r -= x.weight; if (r <= 0) return x; } return list[list.length - 1]; }
function randi(a, b, rng) { return a + Math.floor(rng() * (b - a + 1)); }
function pct(arr, p) { if (!arr.length) return 0; const s = arr.slice().sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; }
function mean(arr) { return arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0; }
function fx(n, d) { return Number(n).toFixed(d === undefined ? 2 : d); }

const results = {};
for (const pr of PROFILES) {
  const dps = dpsOf(pr);
  const fs2 = {};
  for (let f = 1; f <= FLOORS; f++) fs2[f] = { ttk: [], clear: [], peak: [], full: 0, empty: 0, rooms: 0 };
  let seed = 20261224 + PROFILES.indexOf(pr) * 997;
  const rng = mulberry32(seed);
  for (let run = 0; run < RUNS_PER_PROFILE; run++) {
    for (let f = 1; f <= FLOORS; f++) {
      const wm = weekMul(pr.week, f);
      const dpsF = dps * Math.pow(1 + PLAYER_GROWTH, f - 1);
      const nRooms = randi(ROOMS_PER_FLOOR[0], ROOMS_PER_FLOOR[1], rng);
      for (let ri = 0; ri < nRooms; ri++) {
        const rt = pickW(ROOM_TYPES, rng);
        const st = fs2[f]; st.rooms++;
        let n = randi(rt.enemies[0], rt.enemies[1], rng);
        if (rt.special === 'challenge' || rt.special === 'shop' || rt.special === 'empty') n = 0;
        n = Math.max(0, Math.min(9, n));
        if (n === 0) { st.empty++; st.peak.push(0); st.clear.push(0); continue; }
        if (n >= 7) st.full++;
        const pool = mobPool(f);
        let roomHP = 0;
        for (let k = 0; k < n; k++) {
          const t = pool[Math.floor(rng() * pool.length)];
          const hp = ENEMY[t].hp * wm * rt.hpMul;
          roomHP += hp; st.ttk.push(hp / dpsF);
        }
        st.clear.push(roomHP / dpsF);
        st.peak.push(n);
      }
    }
  }
  results[pr.id] = { dps, fs2 };
}

// ---------- 出报告 ----------
const md = [];
md.push('# 锁妖塔 · 数值蒙特卡洛报告（600 局）\n');
md.push('> 自动生成：`过程文件/sim/mc_600.mjs`。ENEMY/ROOM_TYPES/楼层倍率从 `锁妖塔.html` 实时抽取；玩家侧为 DPS 模型（偏悲观，未计穿透/多弹/增伤被动）。\n');
md.push('> 目标带：TTK ∈ [' + TARGET.ttkBand.join(', ') + '] s；开局 TTK ∈ [' + TARGET.opening.join(', ') + '] s；同屏峰值 ≤ ' + TARGET.peakMax + '；满屏房占比 ≤ ' + (TARGET.fullFracMax * 100) + '%。\n');

let warnings = [];
for (const pr of PROFILES) {
  const R = results[pr.id];
  md.push('\n## ' + pr.id + '（周目 ' + pr.week + '，DPS ≈ ' + Math.round(R.dps) + '）\n');
  md.push('| 层 | 平均TTK | P95 TTK | 楼层倍率 | 平均清怪 | P95 清怪 | 同屏均值 | 同屏P95 | 满屏房% | 空房% | 判定 |');
  md.push('|---|---|---|---|---|---|---|---|---|---|---|');
  for (let f = 1; f <= FLOORS; f++) {
    const s = R.fs2[f];
    const mT = mean(s.ttk), pT = pct(s.ttk, 0.95), mC = mean(s.clear), pC = pct(s.clear, 0.95);
    const mP = mean(s.peak), pP = pct(s.peak, 0.95);
    const fullPct = s.rooms ? s.full / s.rooms : 0, emptyPct = s.rooms ? s.empty / s.rooms : 0;
    const bad = [];
    if (mT > TARGET.ttkBand[1]) bad.push('TTK偏慢');
    if (mT < TARGET.ttkBand[0]) bad.push('TTK偏快');
    if (pP > TARGET.peakMax) bad.push('同屏偏多');
    if (fullPct > TARGET.fullFracMax) bad.push('满屏房多');
    const verdict = bad.length ? '⚠ ' + bad.join('/') : 'OK';
    if (bad.length) warnings.push(pr.id + ' 第' + f + '层：' + bad.join('/') + '（TTK ' + fx(mT) + 's, 同屏P95 ' + pP + '）');
    md.push('| ' + f + ' | ' + fx(mT) + ' | ' + fx(pT) + ' | ×' + fx(weekMul(pr.week, f), 2) + ' | ' + fx(mC, 1) + 's | ' + fx(pC, 1) + 's | ' + fx(mP, 1) + ' | ' + pP + ' | ' + fx(fullPct * 100, 0) + '% | ' + fx(emptyPct * 100, 0) + '% | ' + verdict + ' |');
  }
}

const opening = mean(results['P0 新手'].fs2[1].ttk);
md.push('\n## 关键结论\n');
md.push('- **开局 TTK（P0 第 1 层）= ' + fx(opening) + ' s**，目标 ' + TARGET.opening.join('–') + ' s → ' + (opening >= TARGET.opening[0] && opening <= TARGET.opening[1] ? '✅ 在带内' : '⚠ 偏离，需要调 base.hp 或玩家 atk/rate') + '。');
md.push('- 报警条目共 **' + warnings.length + '** 条' + (warnings.length ? '（见下）' : '，全部在带内。'));
if (warnings.length) { md.push('\n### 报警清单\n'); for (const w of warnings) md.push('- ' + w); }
md.push('\n### 模型边界（务必知道）\n');
md.push('- 玩家 DPS 只算「单发单体」，没算穿透/多弹/火焰/增伤被动 → 真实 TTK 通常比这里短，**本表是悲观上限**。');
md.push('- 没有逐帧走位/受击，所以「会不会死」不在本表；要看生存，用游戏内 F9 面板打真机。');
md.push('- 房间图是随机抽样近似，不是真 BSP 图；每层房间数与类型分布按权重抽。');
md.push('- `PROFILES` 的三档战力是假设值；用 F9 面板读到真实 DPS/周目后回来改这里再跑，才贴合你实际的成长曲线。');

fs.writeFileSync(path.join(__dirname, 'report.md'), md.join('\n') + '\n', 'utf8');

// 控制台摘要
console.log('=== 600 局摘要（3 档 × 200 局）===');
for (const pr of PROFILES) {
  const R = results[pr.id];
  console.log('\n[' + pr.id + '] DPS≈' + Math.round(R.dps));
  for (let f = 1; f <= FLOORS; f++) {
    const s = R.fs2[f];
    console.log('  第' + f + '层: TTK ' + fx(mean(s.ttk)) + 's (P95 ' + fx(pct(s.ttk, 0.95)) + 's)  清怪 ' + fx(mean(s.clear), 1) + 's  同屏P95 ' + pct(s.peak, 0.95) + '  满屏房 ' + fx(s.rooms ? s.full / s.rooms * 100 : 0, 0) + '%');
  }
}
console.log('\n开局TTK(P0-1层)=' + fx(opening) + 's  报警=' + warnings.length + ' 条');
console.log('报告已写入: ' + path.join(__dirname, 'report.md'));
