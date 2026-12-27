// La paella gira con el desplazamiento y los ingredientes van a otra velocidad. Sin librerías. Sin movimiento si el sistema lo pide.
(()=>{const q=s=>[...document.querySelectorAll(s)],L=q('.w li'),D=q('.w .d i');L.forEach((l,i)=>{const f=v=>()=>D[i].classList.toggle('on',v);l.addEventListener('pointerenter',f(true));l.addEventListener('pointerleave',f(false))});
if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;const h=document.querySelector('.h .pan img'),s=q('.su'),g=document.querySelector('.g');let t=0;
const p=()=>{t=0;const y=scrollY,H=innerHeight;if(h&&y<H*1.2){h.style.setProperty('--g',(y*.055).toFixed(2));s.forEach(e=>e.style.setProperty('--y',(-y*e.dataset.v).toFixed(1)))}
if(g){const r=g.getBoundingClientRect(),k=Math.max(0,Math.min(1,(H-r.top)/(H+r.height)));g.style.setProperty('--z',k.toFixed(3))}};
addEventListener('scroll',()=>{t=t||requestAnimationFrame(p)},{passive:true});p()})();
