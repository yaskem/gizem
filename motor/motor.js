import {T,sik,kar,yum,cikis,gur,ekran,GLSLGUR} from './yardim.js';
import {ortamKur,ORTAMLAR,ZAMAN} from './ortamlar.js';
import {nesneKur,NESNELER} from './nesneler.js';
import {altyazi,grafikCiz,etiket3d,GRAFIKLER} from './grafik.js';
const W=1080,H=1920;let R,ep,olc,RT,Q,qs,qc,bl=[],fin,on,asg,yuk,tuval,g2,sahneler=new Map();
const KAM={yaklas:{aci:[-14,10],mesafe:[11,6],yukseklik:[2.6,1.7]},uzaklas:{aci:[12,-12],mesafe:[5,13],yukseklik:[1.6,4.5]},yorunge:{aci:[-45,45],mesafe:[8.5,7.5],yukseklik:[2.6,2]},dron:{aci:[-25,25],mesafe:[26,15],yukseklik:[15,7]},alcak:{aci:[16,-8],mesafe:[6.5,4.6],yukseklik:[.45,.75]},tepeden:{aci:[-10,25],mesafe:[2.5,3.5],yukseklik:[15,10]},yakin:{aci:[-22,14],mesafe:[4.2,3],yukseklik:[1.5,1.1]},takip:{aci:[150,195],mesafe:[6.5,5.4],yukseklik:[1.9,1.4]}};
export const KAMERALAR=Object.keys(KAM);
const gec=(fs,u)=>new T.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:fs});
const hedef=(w,h,o={})=>new T.WebGLRenderTarget(Math.max(2,w|0),Math.max(2,h|0),{type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false,...o});
export async function kur(E,o={}){ep=E;olc=o.olcek||1;R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setSize(W,H,false);R.setPixelRatio(1);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NoToneMapping;R.outputColorSpace=T.LinearSRGBColorSpace;
 const w=W*olc,h=H*olc;RT=hedef(w,h,{samples:4,depthBuffer:true,depthTexture:new T.DepthTexture(w|0,h|0)});qs=new T.Scene();qc=new T.Camera();Q=new T.Mesh(new T.PlaneGeometry(2,2),null);Q.frustumCulled=false;qs.add(Q);
 for(let i=1;i<=5;i++)bl.push({a:hedef(w/2**i,h/2**i),b:hedef(w/2**i,h/2**i)});const u=()=>({d:{value:null},e:{value:null},px:{value:new T.Vector2()}});
 asg=gec('varying vec2 q;uniform sampler2D d;uniform vec2 px;void main(){vec3 c=vec3(0.);c+=texture2D(d,q+px*vec2(-1.,-1.)).rgb;c+=texture2D(d,q+px*vec2(1.,-1.)).rgb;c+=texture2D(d,q+px*vec2(-1.,1.)).rgb;c+=texture2D(d,q+px).rgb;c+=texture2D(d,q).rgb*2.;gl_FragColor=vec4(min(c/6.,vec3(30.)),1.);}',u());
 yuk=gec('varying vec2 q;uniform sampler2D d,e;uniform vec2 px;void main(){vec3 c=texture2D(d,q).rgb*.0;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){float w=float((2-abs(i))*(2-abs(j)));c+=texture2D(d,q+px*vec2(i,j)).rgb*w/16.;}gl_FragColor=vec4(mix(texture2D(e,q).rgb,c,.62),1.);}',u());
 fin=gec(`varying vec2 q;uniform sampler2D d,b1,bs,z;uniform float t,odak,nr,fr,flas,karar,parazit,zoom,dof,poz,kirmizi;uniform vec2 savrul;${GLSLGUR}
  vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  float dz(vec2 p){float v=texture2D(z,p).x;return nr*fr/(fr-v*(fr-nr));}
  vec3 al(vec2 p){float D=dz(p);float c=clamp(abs(1.-odak/D)*dof-.12,0.,1.);if(D<odak)c*=.8;return mix(texture2D(d,p).rgb,texture2D(b1,p).rgb,smoothstep(0.,.7,c));}
  void main(){vec2 p=q;p=(p-.5)*(1.-zoom*.22)+.5;if(parazit>0.){float s=floor(p.y*34.+floor(t*24.)*7.);float r=h21(vec2(s,floor(t*24.)));p.x+=(r-.5)*parazit*.22*step(.62,h21(vec2(s,3.+floor(t*24.))));}
  vec2 k=(q-.5);vec3 c;float hiz=length(savrul)+zoom;
  if(hiz>.002){c=vec3(0.);for(int i=0;i<12;i++){float a=(float(i)+h21(q*999.+t)-.5)/11.-.5;c+=al(abs(1.-abs(1.-(p+savrul*(a+.0)-k*zoom*a*.35))));}c/=12.;}
  else{vec2 ca=k*dot(k,k)*.012+vec2(parazit*.014,0.);c=vec3(al(p+ca).r,al(p).g,al(p-ca).b);}
  vec3 B=texture2D(bs,p).rgb;c=mix(c,B,.1)+max(B-.55,0.)*.42;c*=poz;c*=1.-smoothstep(.32,.95,length(k*vec2(1.05,.92)))*.72;c=aces(c*1.05);
  float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.12);c+=mix(vec3(-.012,.004,.026),vec3(.022,.006,-.018),smoothstep(.1,.75,l));c=mix(c,vec3(l*1.3,l*.18,l*.12),kirmizi);
  c=pow(max(c,0.),vec3(1./2.2));c+=(h21(q*vec2(1080.,1920.)+fract(t*7.13)*91.)-.5)*.03;c=mix(c,vec3(1.),flas);c*=1.-karar;gl_FragColor=vec4(c,1.);}`,
  {d:{value:RT.texture},b1:{value:null},bs:{value:null},z:{value:RT.depthTexture},t:{value:0},odak:{value:8},nr:{value:.1},fr:{value:900},flas:{value:0},karar:{value:0},parazit:{value:0},zoom:{value:0},savrul:{value:new T.Vector2()},dof:{value:.5},poz:{value:1},kirmizi:{value:0}});
 tuval=document.createElement('canvas');tuval.width=W;tuval.height=H;g2=tuval.getContext('2d');document.body.appendChild(tuval);
 await Promise.all(['Anton','600 40px Oswald','"Special Elite"'].map(f=>document.fonts.load(f.includes('px')?f:`40px ${f}`,'ĞÜŞİÖÇğüşıöçA')));
 return{sure:ep.sure}}
function sahneAl(i){if(sahneler.has(i))return sahneler.get(i);for(const[k,s]of sahneler){s.S.traverse(m=>{m.geometry?.dispose?.();if(m.material){m.material.map?.dispose?.();m.material.dispose?.()}m.shadow?.map?.dispose?.()});sahneler.delete(k)}
 const s=ep.sahneler[i],S=new T.Scene(),O=ortamKur(S,s.ortam),N=(s.nesneler||[]).map(o=>nesneKur(S,O,o)),cam=new T.PerspectiveCamera(50,W/H,.1,900);cam.setViewOffset(W,H,0,H*.075,W,H);const x={S,O,N,cam,s};sahneler.set(i,x);return x}
function kamera(x,lt,sure,T0){const L=[].concat(x.s.kamera||{tip:'yaklas'});let i=0;while(i+1<L.length&&lt>=(L[i+1].an??0))i++;const k=L[i],a=k.an&&i?k.an:0,b=i+1<L.length?L[i+1].an:sure;const D=KAM[k.tip||'yaklas'];if(!D)throw Error('kamera yok: '+k.tip);const A=k.aci||D.aci,M=k.mesafe||D.mesafe,Y=k.yukseklik||D.yukseklik;const h=sik((lt-a)/(b-a));const e=kar(h,1-Math.pow(1-h,2.2),.55);
 let m;if(Array.isArray(k.hedef))m=new T.Vector3(...k.hedef);else m=(x.N[k.hedef??0]?.merkez||new T.Vector3(0,x.O.H(0,0)+1,0)).clone();if(k.kaydir)m.add(new T.Vector3(...k.kaydir));
 const al=kar(A[0],A[1],e)*Math.PI/180,d=kar(M[0],M[1],e),y=kar(Y[0],Y[1],e);const p=new T.Vector3(m.x+Math.sin(al)*d,0,m.z+Math.cos(al)*d);p.y=Math.max(m.y+y-(k.mutlak?m.y:0),x.O.H(p.x,p.z,T0)+.35);
 const el=.018*Math.min(d,9)*.5;p.x+=(gur(T0*.9,1)-.5)*el*4;p.y+=(gur(T0*.8,5)-.5)*el*3;let r=(gur(T0*.6,9)-.5)*.022;for(const s of x.s.sarsinti||[]){const q=lt-s.an;if(q>=0&&q<1.2){const g=s.guc*Math.exp(-q*4.5);p.x+=Math.sin(q*71)*g*.16;p.y+=Math.sin(q*83+1)*g*.16;r+=Math.sin(q*59)*g*.025}}
 x.cam.fov=k.fov||46;x.cam.position.copy(p);x.cam.lookAt(m);x.cam.rotateZ(r);x.cam.updateProjectionMatrix();x.cam.updateMatrixWorld(true);return{d:p.distanceTo(m),q:i?lt-a:9,poz:k.poz}}
const ciz=(m,h)=>{Q.material=m;R.setRenderTarget(h);R.render(qs,qc)};
export function kare(f){const t=f/ep.fps;let i=ep.sahneler.findIndex(s=>t<s.son);if(i<0)i=ep.sahneler.length-1;const s=ep.sahneler[i],lt=t-s.bas,sure=s.son-s.bas,x=sahneAl(i);
 for(const n of x.N)n.gun(lt,t,x.cam);const k=kamera(x,lt,sure,t);x.O.guncelle(t,lt,x.cam);for(const n of x.N)n.gun(lt,t,x.cam);
 const m=x.N[0]?.merkez||new T.Vector3();const g=x.O.gunes,Y=x.O.Z.yon;g.target.position.copy(m);g.position.set(m.x+Y[0],m.y+Y[1],m.z+Y[2]);
 R.shadowMap.needsUpdate=true;R.setRenderTarget(RT);R.clear();R.render(x.S,x.cam);
 let kay=RT.texture,kw=RT.width,kh=RT.height;for(const b of bl){asg.uniforms.d.value=kay;asg.uniforms.px.value.set(.9/kw,.9/kh);ciz(asg,b.a);kay=b.a.texture;kw=b.a.width;kh=b.a.height}
 let al=bl[4].a.texture,aw=bl[4].a.width,ah=bl[4].a.height;for(let j=3;j>=0;j--){yuk.uniforms.d.value=al;yuk.uniforms.e.value=bl[j].a.texture;yuk.uniforms.px.value.set(1/aw,1/ah);ciz(yuk,bl[j].b);al=bl[j].b.texture;aw=bl[j].b.width;ah=bl[j].b.height}
 const U=fin.uniforms;U.b1.value=bl[1].a.texture;U.bs.value=bl[0].b.texture;U.t.value=t;U.odak.value=k.d;U.dof.value=s.dof??.42;U.poz.value=(s.poz??1)*(k.poz??1);
 let fl=0,ka=0,pa=0,zo=0,sx=0,sy=0;const gir=(tip,q)=>{if(tip=='flas')fl+=Math.exp(-q*11)*.95*(q<.6);else if(tip=='karart')ka+=1-yum(0,.35,q);else if(tip=='parazit')pa+=q<.28?1-q/.28:0;else if(tip=='savrul')sx+=q<.24?.55*Math.pow(1-q/.24,2):0;else if(tip=='zoom')zo+=q<.28?1.6*Math.pow(1-q/.28,2):0};
 const cik=(tip,q)=>{if(tip=='karart')ka+=yum(.3,0,q);else if(tip=='parazit')pa+=q<.12?1-q/.12:0;else if(tip=='savrul')sx+=q<.17?.55*Math.pow(1-q/.17,2):0;else if(tip=='zoom')zo+=q<.17?1.6*Math.pow(1-q/.17,2):0};
 if(i>0)gir(s.gecis||'kes',lt);if(i+1<ep.sahneler.length)cik(ep.sahneler[i+1].gecis||'kes',sure-lt);if(k.q<.2)zo+=.5*Math.pow(1-k.q/.2,2);for(const p of s.parazit||[]){const q=lt-p;if(q>=0&&q<.22)pa+=.8*(1-q/.22)}
 let ki=0;for(const p of s.kizar||[]){const q=lt-p;if(q>=0&&q<.5)ki=Math.max(ki,.85*(1-q/.5))}
 U.flas.value=sik(fl);U.karar.value=sik(ka);U.parazit.value=sik(pa);U.zoom.value=zo;U.savrul.value.set(sx,sy);U.kirmizi.value=ki;ciz(fin,null);
 g2.globalAlpha=1;g2.drawImage(R.domElement,0,0,W,H);
 let y=g2.createLinearGradient(0,0,0,620);y.addColorStop(0,'rgba(2,5,10,.5)');y.addColorStop(1,'rgba(2,5,10,0)');g2.fillStyle=y;g2.fillRect(0,0,W,620);
 g2.save();g2.globalAlpha=1-sik(ka);for(const n of x.N)for(const e of n.etiketler||[])etiket3d(g2,ekran(e.p,x.cam,W,H),e.ad,lt-e.an);for(const o of s.grafik||[])grafikCiz(g2,o,lt,sure);g2.restore();altyazi(g2,t,ep.altyazi);return tuval}
window.kur=kur;window.katalog=()=>({ORTAMLAR,NESNELER,KAMERALAR,GRAFIKLER,ZAMANLAR:Object.keys(ZAMAN)});
window.kareAl=async(f,k=.95)=>{const c=kare(f);const b=await new Promise(r=>c.toBlob(r,'image/jpeg',k));const a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i+=32768)s+=String.fromCharCode.apply(null,a.subarray(i,i+32768));return btoa(s)};
window.hazir=true;
