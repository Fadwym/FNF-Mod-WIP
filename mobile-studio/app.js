(()=>{'use strict';
const $=id=>document.getElementById(id);
const state={files:new Map(),originals:new Map(),name:'Untitled Mod',format:'Unknown',dirty:new Set(),selected:null,projectOpen:false,root:''};
const textExt=new Set(['txt','json','xml','yaml','yml','ini','cfg','lua','hxs','hx','js','ts','css','html','md','toml','csv','frag','vert','fsh','glsl','script']);
const imageExt=new Set(['png','jpg','jpeg','gif','webp','svg','bmp']);
const audioExt=new Set(['ogg','mp3','wav','flac','m4a']);
const ext=p=>(p.split('.').pop()||'').toLowerCase();
const safeName=s=>(s||'Untitled Mod').replace(/\\/g,'/').split('/').filter(Boolean).pop()||'Untitled Mod';
function bytes(blob){return blob.size<1024?blob.size+' B':blob.size<1048576?(blob.size/1024).toFixed(1)+' KB':(blob.size/1048576).toFixed(1)+' MB'}
function setStatus(s){$('saveState').textContent=s}
function cleanPath(p){return String(p).replace(/\\/g,'/').replace(/^\/+/, '').split('/').filter(x=>x&&x!=='.'&&x!=='..').join('/')}
function detect(){
 const paths=[...state.files.keys()].map(x=>x.toLowerCase()),has=x=>paths.some(p=>p.endsWith(x));
 const psych=has('mods/psychengine.lua')||has('mods/psychengine.json')||has('mods/psychengine.xml')||paths.some(p=>/(^|\\/)pack\\.json$/.test(p)&&/(^|\\/)mods\\//.test(p))||has('mods/README.md');
 const codename=has('mods/mod.json')||has('mod.json')||paths.some(p=>p.includes('codename')&&p.endsWith('.json'))||has('data/mod.json');
 const official=has('polymod.mod.json')||has('_polymod_meta.json')||has('project.xml')||has('funkin.mod.json')||paths.some(p=>p.includes('/data/songs/')&&p.endsWith('-metadata.json'));
 const hits=[psych?'Psych Engine':null,codename?'Codename Engine':null,official?'Official FNF / Polymod':null].filter(Boolean);
 state.format=hits.length?hits.join(' + '):'Unknown / Custom';
 if(hits.length>1)state.format='Multiple signatures: '+hits.join(', ');
}
function openProject(name){
 state.name=safeName(name);state.projectOpen=true;detect();$('welcome').classList.add('hidden');$('workspace').classList.remove('hidden');
 $('projectName').textContent=state.name;$('projectFormat').textContent=state.format.toUpperCase();$('overviewTitle').textContent=state.name;$('overviewEngine').textContent=state.format.toUpperCase();$('overviewDescription').textContent='Project contents are loaded locally in this browser workspace.';
 renderTree();renderOverview();renderCharts();setStatus('PROJECT READY');
}
async function importZip(file){
 if(!window.JSZip){alert('The ZIP reader did not load. Reconnect and reload the page.');return}
 if(file.size>300*1024*1024&&!confirm('This archive is over 300 MB. Importing may exceed available phone memory. Continue?'))return;
 setStatus('IMPORTING…');state.files.clear();state.originals.clear();state.dirty.clear();state.selected=null;
 try{const zip=await JSZip.loadAsync(file);const entries=Object.values(zip.files).filter(f=>!f.dir);for(let i=0;i<entries.length;i++){const f=entries[i],p=cleanPath(f.name);if(!p)continue;state.files.set(p,await f.async('blob'));if(i%25===0)setStatus('IMPORTING '+Math.round(i/Math.max(1,entries.length)*100)+'%')}for(const [p,b] of state.files)state.originals.set(p,b);openProject(file.name.replace(/\.zip$/i,''));}
 catch(e){setStatus('IMPORT FAILED');alert('Could not read this ZIP: '+e.message)}
}
async function importFolder(list){
 state.files.clear();state.originals.clear();state.dirty.clear();state.selected=null;setStatus('IMPORTING…');
 for(const f of [...list]){const p=cleanPath(f.webkitRelativePath||f.name);if(p)state.files.set(p,f)}
 for(const [p,b] of state.files)state.originals.set(p,b);
 const first=[...state.files.keys()][0]||'Untitled Mod';openProject(first.split('/')[0]);
}
function icon(p){const e=ext(p);return imageExt.has(e)?'▧':audioExt.has(e)?'♫':e==='json'?'{}':e==='lua'||e==='hx'||e==='hxs'?'⌘':'▤'}
function renderTree(){
 const root=$('fileTree');root.innerHTML='';const query=$('fileSearch').value.toLowerCase(),paths=[...state.files.keys()].filter(p=>p.toLowerCase().includes(query)).sort((a,b)=>a.localeCompare(b));
 $('fileTotal').textContent=state.files.size+' FILES';if(!paths.length){root.innerHTML='<p class="empty-hint">No matching files.</p>';return}
 for(const p of paths){const b=document.createElement('button');b.className='tree-file'+(state.selected===p?' selected':'');b.title=p;b.innerHTML='<span class="tree-icon">'+icon(p)+'</span><span class="tree-path"></span>'+(state.dirty.has(p)?'<i>●</i>':'');b.querySelector('.tree-path').textContent=p;b.onclick=()=>selectFile(p);root.append(b)}
}
function selectFile(p){state.selected=p;renderTree();const blob=state.files.get(p);$('fileTitle').textContent=safeName(p);$('fileMeta').textContent=p+' • '+bytes(blob);$('editorBody').innerHTML='';$('saveFile').disabled=true;$('revertFile').disabled=true;
 const e=ext(p);
 if(textExt.has(e)||blob.type.startsWith('text/')){
  const reader=new FileReader();reader.onload=()=>{const area=document.createElement('textarea');area.className='code-editor';area.spellcheck=false;area.value=reader.result;$('editorBody').append(area);$('saveFile').disabled=false;$('revertFile').disabled=false;state.editor=area};reader.readAsText(blob);return;
 }
 if(imageExt.has(e)){const u=URL.createObjectURL(blob),img=document.createElement('img');img.className='asset-preview';img.src=u;img.alt=p;$('editorBody').append(img);const info=document.createElement('p');info.className='preview-caption';info.textContent='Image preview • original file will be preserved unless replaced.';$('editorBody').append(info);return}
 if(audioExt.has(e)){const a=document.createElement('audio');a.controls=true;a.src=URL.createObjectURL(blob);a.className='asset-audio';$('editorBody').append(a);return}
 const box=document.createElement('div');box.className='binary-preview';box.innerHTML='<span>▣</span><b>FILE PRESERVED</b><small>This file type has no built-in preview yet. It will remain unchanged in the exported project.</small>';const dl=document.createElement('button');dl.className='secondary';dl.textContent='DOWNLOAD FILE';dl.onclick=()=>download(p.split('/').pop(),blob);box.append(dl);$('editorBody').append(box);
}
async function saveSelected(){const p=state.selected;if(!p||!state.editor)return;const b=new Blob([state.editor.value],{type:'text/plain;charset=utf-8'});state.files.set(p,b);state.dirty.add(p);$('fileMeta').textContent=p+' • '+bytes(b)+' • EDITED';$('dirtyState').textContent=state.dirty.size+' EDITED FILE(S)';setStatus('CHANGES IN MEMORY');renderTree();renderOverview();renderCharts()}
function revertSelected(){if(!state.selected)return;const p=state.selected;state.files.set(p,state.originals.get(p));state.dirty.delete(p);selectFile(p);$('dirtyState').textContent=state.dirty.size+' EDITED FILE(S)';renderTree()}
function renderOverview(){
 const paths=[...state.files.keys()],count=ext=>paths.filter(p=>p.toLowerCase().endsWith('.'+ext)).length;
 const stats=[['CHART JSON',count('json')],['IMAGES', ['png','jpg','jpeg','webp','gif','svg'].reduce((n,e)=>n+count(e),0)],['AUDIO',['ogg','mp3','wav','flac'].reduce((n,e)=>n+count(e),0)],['SCRIPTS',['lua','hx','hxs','js'].reduce((n,e)=>n+count(e),0)]];
 $('contentStats').innerHTML='';for(const [k,v] of stats){const d=document.createElement('div');d.className='stat-card';d.innerHTML='<b>'+v+'</b><small>'+k+'</small>';$('contentStats').append(d)}
 const candidates=paths.filter(p=>/(_polymod_meta|polymod\.mod|mod\.json|metadata\.json)$/i.test(p));$('formatDetails').textContent=candidates.length?'Metadata candidates: '+candidates.slice(0,8).join(' • '):'No common mod metadata file was identified. You can inspect and edit files directly.';
}
function renderCharts(){const paths=[...state.files.keys()].filter(p=>p.toLowerCase().endsWith('.json')&&/(chart|song|data\/songs)/i.test(p));const box=$('chartList');box.innerHTML='';if(!paths.length){box.innerHTML='<p class="empty-hint">No chart JSON files detected yet.</p>';return}for(const p of paths){const b=document.createElement('button');b.className='chart-entry';b.innerHTML='<span>♫</span><span class="chart-path"></span><b>OPEN →</b>';b.querySelector('.chart-path').textContent=p;b.onclick=()=>{document.querySelector('[data-panel="files"]').click();selectFile(p)};box.append(b)}}
function download(name,blob){const a=document.createElement('a'),u=URL.createObjectURL(blob);a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)}
async function exportProject(){if(!window.JSZip){alert('ZIP exporter is unavailable.');return}const zip=new JSZip();for(const [p,b] of state.files)zip.file(p,b);setStatus('BUILDING ZIP…');try{const blob=await zip.generateAsync({type:'blob',compression:'DEFLATE',compressionOptions:{level:4}},m=>setStatus('EXPORT '+Math.round(m.percent)+'%'));download(state.name.replace(/[^a-z0-9_-]/gi,'-')+'-edited.zip',blob);setStatus('EXPORT READY')}catch(e){setStatus('EXPORT FAILED');alert('Could not export project: '+e.message)}}
function switchPanel(name){document.querySelectorAll('.studio-tab').forEach(b=>b.classList.toggle('active',b.dataset.panel===name));document.querySelectorAll('.studio-panel').forEach(b=>b.classList.toggle('active',b.id==='panel-'+name))}
document.querySelectorAll('.studio-tab').forEach(b=>b.onclick=()=>switchPanel(b.dataset.panel));
$('zipInput').onchange=e=>{const f=e.target.files[0];if(f)importZip(f);e.target.value=''};$('folderInput').onchange=e=>{if(e.target.files.length)importFolder(e.target.files);e.target.value=''};
$('exportZip').onclick=exportProject;$('saveFile').onclick=saveSelected;$('revertFile').onclick=revertSelected;$('fileSearch').oninput=renderTree;$('refreshTree').onclick=renderTree;
$('closeProject').onclick=()=>{if(state.dirty.size&&!confirm('You have edits not exported. Close this project anyway?'))return;state.files.clear();state.originals.clear();state.dirty.clear();state.projectOpen=false;$('workspace').classList.add('hidden');$('welcome').classList.remove('hidden');setStatus('NO PROJECT')};
$('newProject').onclick=()=>{state.files.clear();state.originals.clear();state.dirty.clear();const meta={title:'New FNF Mod',description:'Created with FNF Mod Studio',contributors:[],api_version:'0.7.0',mod_version:'1.0.0'};state.files.set('_polymod_meta.json',new Blob([JSON.stringify(meta,null,2)],{type:'application/json'}));state.files.set('README.txt',new Blob(['New mod workspace. Add your assets, charts, scripts and metadata here.'],{type:'text/plain'}));for(const [p,b] of state.files)state.originals.set(p,b);openProject('New FNF Mod')};
})();
if('serviceWorker' in navigator){
 navigator.serviceWorker.register('./sw.js?v=20270102-modstudio').catch(e=>console.warn('Offline cache unavailable:',e));
}
