import * as T from './lib/three.module.min.js';
export {T};
export const sik=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const kar=(a,b,k)=>a+(b-a)*k;
export const yum=(a,b,x)=>{const k=sik((x-a)/(b-a||1e-6));return k*k*(3-2*k)};
export const cikis=k=>1-Math.pow(1-sik(k),4);
export const geri=k=>{k=sik(k);const c=1.9;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
// deterministik rastgele: her kare her işçide aynı çıkmalı
export function tohum(s){let a=s>>>0;return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const h2=(x,y)=>{let n=Math.imul(x|0,374761393)+Math.imul(y|0,668265263)|0;n=Math.imul(n^n>>>13,1274126177);return((n^n>>>16)>>>0)/4294967296};
export function gur(x,y){const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
 return kar(kar(h2(i,j),h2(i+1,j),u),kar(h2(i,j+1),h2(i+1,j+1),u),v)}
export function fbm(x,y,o=4){let s=0,a=.5;for(let i=0;i<o;i++){s+=a*gur(x,y);x=x*2.03+17.1;y=y*2.03+9.7;a*=.5}return s}
export function sirt(x,y,o=5){let s=0,a=.5;for(let i=0;i<o;i++){const n=1-Math.abs(gur(x,y)*2-1);s+=a*n*n;x=x*2.07+3.1;y=y*2.07+7.7;a*=.5}return s}
export const GLSLGUR=`
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float gn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*gn(p);p=p*2.03+17.;a*=.5;}return s;}`;
let _yum;
export function yumusakDoku(){if(_yum)return _yum;const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');
 const r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.35,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');
 g.fillStyle=r;g.fillRect(0,0,128,128);return _yum=new T.CanvasTexture(c)}
let _dum;
export function dumanDoku(){if(_dum)return _dum;const N=128,c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d'),d=g.createImageData(N,N);
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const r=Math.hypot(x-64,y-64)/64;const a=sik(1-r)*sik(fbm(x/22,y/22,5)*2.1-.55);const i=(y*N+x)*4;d.data[i]=d.data[i+1]=d.data[i+2]=255;d.data[i+3]=255*sik(a*1.3)}
 g.putImageData(d,0,0);return _dum=new T.CanvasTexture(c)}
export const mat=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.9,metalness:0,...o});
export function orgu(g,m,golge=true){const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=golge;return o}
export function ekran(P,cam,W,H){const v=P.clone().project(cam);return{x:(v.x*.5+.5)*W,y:(-.5*v.y+.5)*H,on:v.z<1}}
