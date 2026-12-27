// 调用本机已登录的豆包插件内部生图通道（Seedream，input_skill=imageGen）
// 用法：node doubao_image.mjs <任务.json>
// 任务 JSON: { "prompt": "...", "out": "D:/.../xxx.png" } 或 { "tasks":[{prompt,out},...] }
import fs from 'node:fs';
import path from 'node:path';
import { L as chat } from 'file:///C:/Users/15350/.dsh/profiles/desktop/node_modules/dsh-connect-doubao/lib/doubao-quota-DnX9krzt.js';

const jobPath = process.argv[2];
if (!jobPath) { console.error('usage: node doubao_image.mjs <job.json>'); process.exit(2); }
const job = JSON.parse(fs.readFileSync(jobPath, 'utf8'));
const tasks = job.tasks || [job];

for (const [idx, task] of tasks.entries()) {
  console.log(`[${idx + 1}/${tasks.length}] 生成：${task.prompt.slice(0, 80)}...`);
  const result = await chat(task.prompt, { modelKey: 'image-gen', skill: 'imageGen', ...(task.options || {}) });
  const images = result.images || [];
  console.log(`  model=${result.model || '?'} images=${images.length} text=${(result.text || '').slice(0, 120).replace(/\n/g, ' ')}`);
  if (!images.length) { console.error('  没有返回图片 URL'); continue; }
  for (const [i, img] of images.entries()) {
    const out = images.length === 1 ? task.out : task.out.replace(/(\.[a-zA-Z0-9]+)$/, `_${i + 1}$1`);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    const res = await fetch(img.url);
    if (!res.ok) { console.error('  下载失败', res.status, img.url); continue; }
    const buf = Buffer.from(await res.arrayBuffer());
    fs.writeFileSync(out, buf);
    console.log(`  已保存 ${out} (${buf.length} bytes, ${img.width || '?'}x${img.height || '?'}, magic=${buf.slice(0, 4).toString('hex')})`);
  }
  if (tasks.length > 1) await new Promise(r => setTimeout(r, 8000));
}
