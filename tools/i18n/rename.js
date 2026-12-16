// node tools/i18n/rename.js map.json [dry] : правит реплики в коде match3 и ключи en.js/tr.js разом. map: {"старый текст": "новый текст"}
const fs=require('fs'),path=require('path');
const dir=path.join(__dirname,'../../match3');
const map=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const src=fs.readdirSync(dir).filter(f=>/\.(js|html)$/.test(f)&&!['en.js','tr.js'].includes(f)).concat(['check/lines.py']).filter(f=>fs.existsSync(path.join(dir,f)));
const txt={};for(const f of src.concat(['en.js','tr.js']))txt[f]=fs.readFileSync(path.join(dir,f),'utf8');
const esc=s=>s.replace(/\\/g,'\\\\').replace(/\n/g,'\\n');
let bad=0;
for(const [o,n] of Object.entries(map)){
  if(/[–—]/.test(n)){console.log('DASH',n);bad++}
  let hits=0;
  for(const f of src){for(const q of ["'",'"','`']){const a=q+esc(o)+q,b=q+esc(n).replace(new RegExp(q,'g'),'\\'+q)+q;
    const parts=txt[f].split(a);if(parts.length>1){hits+=parts.length-1;txt[f]=parts.join(b)}}}
  if(!hits){console.log('NOT IN SOURCE:',o);bad++;continue}
  for(const f of ['en.js','tr.js']){const a='\n  '+JSON.stringify(o)+':',b='\n  '+JSON.stringify(n)+':';
    if(txt[f].includes(a))txt[f]=txt[f].replace(a,b);else console.log('no key',f,o.slice(0,60));}
  if(n.length>o.length*1.15+6)console.log('LONGER',o.length,'->',n.length,n.slice(0,50));
}
if(process.argv[3]!=='dry')for(const f in txt)fs.writeFileSync(path.join(dir,f),txt[f]);
console.log('done, problems:',bad);
