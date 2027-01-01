
(function(){var b=document.getElementById('fsBtn');if(!b)return;
b.addEventListener('click',function(){if(!document.fullscreenElement){if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen();}else{if(document.exitFullscreen)document.exitFullscreen();}});
document.addEventListener('fullscreenchange',function(){b.textContent=document.fullscreenElement?'⛶ 退出全屏':'⛶ 全屏';});
})();

;

(function(){
var ROOT=document.querySelector('.wrap');
if(!ROOT)return;
var FEISHU_WEBHOOK=''; /* 飞书群机器人 webhook 地址（待填） */
var KEY='readAnno::'+location.pathname;
var annos=[];
try{annos=JSON.parse(localStorage.getItem(KEY)||'[]')||[];}catch(e){annos=[];}
function $(id){return document.getElementById(id);}
var btn=$('annoBtn'),mask=$('annoMask'),editor=$('annoEditor'),panel=$('annoPanel');
var quoteEl=$('annoQuote'),textEl=$('annoText'),listEl=$('annoList'),countEl=$('annoCount'),toastEl=$('annoToast'),exportBox=$('annoExportBox');
var pending=null,editingId=null,selTimer=null;

function persist(){try{localStorage.setItem(KEY,JSON.stringify(annos));}catch(e){}updateCount();}
function updateCount(){countEl.textContent=String(annos.length);}
function toast(msg){toastEl.textContent=msg;toastEl.hidden=false;clearTimeout(toast._t);toast._t=setTimeout(function(){toastEl.hidden=true;},2200);}
function fmtTime(ts){var d=new Date(ts);function p(n){return (n<10?'0':'')+n;}return (d.getMonth()+1)+'-'+p(d.getDate())+' '+p(d.getHours())+':'+p(d.getMinutes());}

/* ---------- 文本定位（把选中文字记成「第几个字到第几个字」） ---------- */
function textNodes(){
  var out=[],w=document.createTreeWalker(ROOT,4,null,false),n;
  while((n=w.nextNode())){if(n.nodeValue)out.push(n);}
  return out;
}
function indexMap(){
  var pos=0,arr=[];
  textNodes().forEach(function(n){var len=n.nodeValue.length;arr.push({node:n,st:pos,en:pos+len});pos+=len;});
  return arr;
}
function wrapOffsets(s,e,id){
  indexMap().forEach(function(t){
    if(t.en<=s||t.st>=e)return;
    var a=Math.max(s,t.st)-t.st,b=Math.min(e,t.en)-t.st;
    var node=t.node,target=node;
    if(b<node.nodeValue.length)node.splitText(b);
    if(a>0)target=node.splitText(a);
    var m=document.createElement('mark');m.className='anno';m.setAttribute('data-id',String(id));
    target.parentNode.insertBefore(m,target);m.appendChild(target);
  });
}
function selInfo(){
  var sel=window.getSelection();
  if(!sel||sel.rangeCount===0)return null;
  var r=sel.getRangeAt(0);if(r.collapsed)return null;
  if(!ROOT.contains(r.commonAncestorContainer))return null;
  var raw=r.toString();
  var lead=raw.length-raw.replace(/^\s+/,'').length;
  var text=raw.trim();if(!text)return null;
  var pre=document.createRange();pre.setStart(ROOT,0);pre.setEnd(r.startContainer,r.startOffset);
  var s=pre.toString().length+lead;
  return {s:s,e:s+text.length,text:text};
}

/* ---------- 浮出「批注」按钮 ---------- */
function updateFab(){
  if(!editor.hidden||!panel.hidden){btn.hidden=true;return;}
  var info=selInfo();
  if(!info){btn.hidden=true;return;}
  var sel=window.getSelection();
  var rect=sel.getRangeAt(0).getBoundingClientRect();
  if(!rect||(rect.width===0&&rect.height===0)){btn.hidden=true;return;}
  var left=rect.left+rect.width/2-48;
  left=Math.max(8,Math.min(window.innerWidth-104,left));
  var top=rect.bottom+10;
  if(top>window.innerHeight-70)top=Math.max(10,rect.top-50);
  btn.style.left=Math.max(8,Math.min(window.innerWidth-104,left))+'px';
  btn.style.top=top+'px';btn.hidden=false;
}
document.addEventListener('selectionchange',function(){clearTimeout(selTimer);selTimer=setTimeout(updateFab,220);});

/* ---------- 发飞书群机器人 ---------- */
function feishuText(a){
  return '📖 阅读批注｜'+document.title+'\n原文：「'+a.text.replace(/\s+/g,' ')+'」\n批注：'+a.comment+'\n时间：'+fmtTime(a.time);
}
function pushOne(a){
  if(!FEISHU_WEBHOOK){return;}
  fetch(FEISHU_WEBHOOK,{method:'POST',headers:{'Content-Type':'application/json; charset=utf-8'},body:JSON.stringify({msg_type:'text',content:{text:feishuText(a)}})})
    .then(function(r){return r.json();})
    .then(function(j){var ok=j&&(j.StatusCode===0||j.code===0);a.sent=!!ok;persist();if(!ok)toast('飞书没收到，稍后点「重发未同步」');})
    .catch(function(){a.sent=false;persist();toast('网络没连上，已存本机，稍后点「重发未同步」');});
}
function pushPending(){if(!FEISHU_WEBHOOK)return;annos.forEach(function(a){if(!a.sent)pushOne(a);});}

/* ---------- 弹层开关 ---------- */
function openSheet(el){mask.hidden=false;editor.hidden=true;panel.hidden=true;btn.hidden=true;el.hidden=false;}
function closeSheets(){mask.hidden=true;editor.hidden=true;panel.hidden=true;}
mask.addEventListener('click',closeSheets);
$('annoCancel').addEventListener('click',closeSheets);
$('annoClose').addEventListener('click',closeSheets);

/* ---------- 选中 → 写批注 ---------- */
btn.addEventListener('pointerdown',function(e){e.preventDefault();});
btn.addEventListener('mousedown',function(e){e.preventDefault();});
btn.addEventListener('click',function(){
  var info=selInfo();if(!info){btn.hidden=true;return;}
  pending=info;editingId=null;
  quoteEl.textContent='「'+info.text+'」';
  textEl.value='';
  openSheet(editor);
  try{window.getSelection().removeAllRanges();}catch(e){}
  setTimeout(function(){textEl.focus();},60);
});

$('annoSave').addEventListener('click',function(){
  var c=textEl.value.trim();
  if(!c){toast('先写点内容再保存');return;}
  if(editingId!==null){
    var a=annos.filter(function(x){return String(x.id)===String(editingId);})[0];
    if(a){a.comment=c;a.sent=false;persist();pushOne(a);}
    closeSheets();toast('已修改');
  }else if(pending){
    var item={id:String(Date.now())+Math.floor(Math.random()*900+100),s:pending.s,e:pending.e,text:pending.text,comment:c,time:Date.now(),sent:false};
    annos.push(item);persist();wrapOffsets(item.s,item.e,item.id);pushOne(item);
    closeSheets();toast(FEISHU_WEBHOOK?'已保存':'已保存（本机）');
  }
  pending=null;editingId=null;
});

/* ---------- 批注列表 / 查看 / 修改 / 删除 ---------- */
function updateCount(){countEl.textContent=String(annos.length);}
function removeAnno(id){
  annos=annos.filter(function(a){return String(a.id)!==String(id);});
  persist();
  var marks=ROOT.querySelectorAll('mark.anno[data-id="'+id+'"]');
  for(var i=0;i<marks.length;i++){var m=marks[i],p=m.parentNode;while(m.firstChild)p.insertBefore(m.firstChild,m);p.removeChild(m);p.normalize();}
  renderList(null);toast('已删除');
}
function renderList(focusId){
  listEl.innerHTML='';
  var sorted=annos.slice().sort(function(a,b){return a.s-b.s;});
  if(!sorted.length){listEl.innerHTML='<div style="font-size:14px;color:#8a8577">还没有批注。选中一段文字→点「✍️ 批注」就行。</div>';return;}
  sorted.forEach(function(a){
    var div=document.createElement('div');
    div.className='anno-item'+(String(a.id)===String(focusId)?' focus':'');
    var q=document.createElement('div');q.className='aq';q.textContent='「'+a.text+'」';
    var c=document.createElement('div');c.className='ac';c.textContent=a.comment;
    var m=document.createElement('div');m.className='am';
    var t=document.createElement('span');t.textContent=fmtTime(a.time)+(FEISHU_WEBHOOK?(a.sent?' · 已同步':''):'');
    var btns=document.createElement('span');
    var ed=document.createElement('button');ed.type='button';ed.textContent='修改';
    ed.addEventListener('click',function(){editingId=a.id;pending=null;quoteEl.textContent='「'+a.text+'」';textEl.value=a.comment;openSheet(editor);setTimeout(function(){textEl.focus();},60);});
    var del=document.createElement('button');del.type='button';del.textContent='删除';
    del.addEventListener('click',function(){if(!window.confirm('删除这条批注？'))return;removeAnno(a.id);});
    btns.appendChild(ed);btns.appendChild(del);
    m.appendChild(t);m.appendChild(btns);
    div.appendChild(q);div.appendChild(c);div.appendChild(m);
    listEl.appendChild(div);
  });
  var f=listEl.querySelector('.focus');if(f&&f.scrollIntoView)try{f.scrollIntoView({block:'center'});}catch(e){}
}
function openPanel(focusId){renderList(focusId);openSheet(panel);}
$('annoListBtn').addEventListener('click',function(){openPanel(null);});
ROOT.addEventListener('click',function(e){
  var t=e.target;
  while(t&&t!==ROOT){
    if(t.nodeName==='MARK'&&t.className&&t.className.indexOf('anno')>=0){openPanel(t.getAttribute('data-id'));return;}
    t=t.parentNode;
  }
});

/* ---------- 导出（备用） / 重发 ---------- */
function exportText(){
  var sorted=annos.slice().sort(function(a,b){return a.s-b.s;});
  var lines=['【阅读批注】'+document.title];
  sorted.forEach(function(a,i){
    lines.push((i+1)+'. 原文：「'+a.text.replace(/\s+/g,' ')+'」');
    lines.push('   批注：'+a.comment.replace(/\n/g,' / ')+'（'+fmtTime(a.time)+'）');
  });
  return lines.join('\n');
}
$('annoExport').addEventListener('click',function(){
  if(!annos.length){toast('还没有批注');return;}
  var txt=exportText();
  function fallback(){exportBox.hidden=false;exportBox.value=txt;exportBox.select();exportBox.focus();toast('已放到下面文本框，长按全选复制');}
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(txt).then(function(){toast('已复制，去聊天里粘贴');},fallback);
  }else fallback();
});
$('annoSync').addEventListener('click',function(){
  if(!FEISHU_WEBHOOK){toast('还没接飞书');return;}
  pushPending();toast('正在重发未同步的批注…');
  setTimeout(function(){renderList(null);},800);
});
if(!FEISHU_WEBHOOK){$('annoSync').hidden=true;}

/* ---------- 启动：恢复上次的批注底色 ---------- */
function restore(){
  var T=ROOT.textContent;
  var changed=false;
  annos.forEach(function(a){
    if(T.slice(a.s,a.e)!==a.text){
      var i=T.indexOf(a.text),best=-1;
      if(i>=0){
        best=i;var bestd=Math.abs(i-a.s);
        while((i=T.indexOf(a.text,i+1))>=0){var d=Math.abs(i-a.s);if(d<bestd){best=i;bestd=d;}}
      }
      if(best<0){a._lost=true;return;}
      a.s=best;a.e=best+a.text.length;changed=true;
    }
    wrapOffsets(a.s,a.e,a.id);
  });
  if(changed)persist();
  pushPending();
}
restore();
updateCount();
})();
