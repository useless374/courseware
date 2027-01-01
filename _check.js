
const stage=document.getElementById('stage');
const slides=[...document.querySelectorAll('.slide')];
const pager=document.getElementById('pager');
const hint=document.getElementById('hint');
let i=0;

function fit(){
  const s=Math.min(innerWidth/1600,innerHeight/900);
  stage.style.transform=`translate(-50%,-50%) scale(${s})`;
}
addEventListener('resize',fit); fit();

function paint(){
  slides.forEach((s,k)=>s.classList.toggle('on',k===i));
  slides[i].querySelectorAll('.reveal').forEach(e=>e.classList.remove('show'));
  pager.textContent=(i+1)+' / '+slides.length;
  hint.style.opacity=slides[i].querySelector('.reveal:not(.show)')?1:0;
}
function go(d){ i=Math.max(0,Math.min(slides.length-1,i+d)); paint(); }
function reveal(){
  const n=slides[i].querySelector('.reveal:not(.show)');
  if(n) n.classList.add('show');
  hint.style.opacity=slides[i].querySelector('.reveal:not(.show)')?1:0;
}
addEventListener('keydown',e=>{
  if(['ArrowRight','PageDown'].includes(e.key)){e.preventDefault();go(1)}
  else if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();go(-1)}
  else if(e.key===' '||e.key==='Enter'){e.preventDefault();reveal()}
  else if(e.key==='a'||e.key==='A'){e.preventDefault();slides[i].querySelectorAll('.reveal').forEach(x=>x.classList.add('show'));hint.style.opacity=0}
  else if(e.key==='Home'){i=0;paint()}
  else if(e.key==='End'){i=slides.length-1;paint()}
  else if(e.key==='f'||e.key==='F'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}
});
stage.addEventListener('click',reveal);

let tx=0,ty=0;
stage.addEventListener('touchstart',e=>{tx=e.touches[0].clientX;ty=e.touches[0].clientY;},{passive:true});
stage.addEventListener('touchend',e=>{
  const dx=e.changedTouches[0].clientX-tx, dy=e.changedTouches[0].clientY-ty;
  if(Math.abs(dx)>60 && Math.abs(dx)>Math.abs(dy)){ go(dx<0?1:-1); }
  else { reveal(); }
  e.preventDefault();
},{passive:false});
paint();
