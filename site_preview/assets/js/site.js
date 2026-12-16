(function(){document.documentElement.classList.remove('no-js');var b=document.querySelector('.menu-btn'),n=document.getElementById('nav');if(!b||!n)return;b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false')});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&n.classList.contains('open')){n.classList.remove('open');b.setAttribute('aria-expanded','false');b.focus()}})})();
/* Scroll motion. Rules: whole-block fade only (never per-card); blocks in the first screen are never faded;
   line-drawing blocks (3 steps, 6-step diagram) draw their lines instead of fading; nothing runs under reduced motion. */
(function(){var d=document,root=d.documentElement;
if(!('IntersectionObserver' in window))return;
if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var vh=window.innerHeight||800;
var draws=[].slice.call(d.querySelectorAll('main .steps:not(.six), main .flow-diagram-wrap'));
var blocks=[].slice.call(d.querySelectorAll('main > .sec, main > .cta')).filter(function(el){
 if(el.getBoundingClientRect().top<vh)return false;
 return !draws.some(function(x){return el.contains(x)});
});
function watch(list,cls,opt){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add(cls);io.unobserve(e.target)}})},opt);list.forEach(function(el){io.observe(el)})}
if(draws.length){root.classList.add('js-draw');watch(draws,'drawn',{rootMargin:'0px 0px -12% 0px',threshold:0.3})}
if(blocks.length){root.classList.add('js-reveal');blocks.forEach(function(el){el.classList.add('reveal')});watch(blocks,'in',{rootMargin:'0px 0px -6% 0px',threshold:0.06})}
})();
