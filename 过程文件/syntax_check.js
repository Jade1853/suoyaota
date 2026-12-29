const fs=require('fs');
const html=fs.readFileSync('锁妖塔.html','utf8');
const re=/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g;let m,i=0,bad=0;
while((m=re.exec(html))){i++;if(!m[1].trim())continue;
  try{new Function(m[1]);}catch(e){bad++;console.log('script#'+i+' 错误:',e.message);const lines=m[1].split('\n');const ln=/(\d+)/.exec(e.stack||'');if(ln){const n=+ln[1];console.log(lines.slice(Math.max(0,n-3),n+2).join('\n'))}}}
console.log('scripts:',i,'bad:',bad);process.exit(bad?1:0);
