import {T,sik,kar,yum,tohum,gur,fbm,sirt,GLSLGUR,yumusakDoku,dumanDoku,mat,orgu} from './yardim.js';
// Işık/hava paletleri
export const ZAMAN={
 gece:{ust:0x030815,ufuk:0x1b3558,sis:0x10233d,yog:.0065,isik:0x9fc4ff,guc:1.75,ort:.24,gokort:0x35588c,yer:0x0b1424,yildiz:1,yon:[-30,42,-18]},
 firtina:{ust:0x060b14,ufuk:0x22344a,sis:0x1b2b3e,yog:.026,isik:0x9ab8dd,guc:1.25,ort:.3,gokort:0x3c5878,yer:0x111b2a,yildiz:0,yon:[-25,45,-10]},
 safak:{ust:0x1a2947,ufuk:0xd98a5b,sis:0x6d6a80,yog:.012,isik:0xffb27a,guc:2.8,ort:.75,gokort:0x6c83b5,yer:0x2a2c3c,yildiz:.25,yon:[-45,16,-40]},
 gunduz:{ust:0x5f7f9f,ufuk:0xc4d0da,sis:0xaebecb,yog:.016,isik:0xfff0dc,guc:2.6,ort:1.0,gokort:0xa9c1d8,yer:0x6a7480,yildiz:0,yon:[-30,34,25]},
 kizil:{ust:0x120406,ufuk:0x5e1a14,sis:0x2c0d0d,yog:.018,isik:0xff8a66,guc:1.9,ort:.5,gokort:0x6b2f2f,yer:0x140709,yildiz:.5,yon:[-30,30,-30]}};
function gok(Z){return new T.Mesh(new T.SphereGeometry(480,32,20),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,
 uniforms:{u:{value:new T.Color(Z.ust)},f:{value:new T.Color(Z.ufuk)},s:{value:new T.Color(Z.sis)},y:{value:Z.yildiz},ay:{value:new T.Vector3(...Z.yon).normalize()},ac:{value:new T.Color(Z.isik)},t:{value:0}},
 vertexShader:`varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}`,
 fragmentShader:`varying vec3 d;uniform vec3 u,f,s,ay,ac;uniform float y,t;${GLSLGUR}
 void main(){vec3 n=normalize(d);float h=clamp(n.y,0.,1.);vec3 c=mix(f,u,pow(h,.45));c=mix(s,c,smoothstep(-.02,.2,n.y));
 vec2 q=vec2(atan(n.z,n.x)*3.,n.y*7.);float b=fb(q*vec2(1.2,2.)+t*.02);c=mix(c,s*1.25,smoothstep(.45,.85,b)*.55*(1.-h));
 float m=max(dot(n,ay),0.);c+=ac*(pow(m,900.)*3.+pow(m,40.)*.14+pow(m,6.)*.07);
 vec2 g=vec2(atan(n.z,n.x),asin(n.y))*70.;vec2 id=floor(g);float r=h21(id);vec2 o=fract(g)-.5-(vec2(h21(id+3.),h21(id+7.))-.5)*.7;
 c+=y*step(.86,r)*smoothstep(.11,.0,length(o))*smoothstep(.05,.35,n.y)*(.6+.4*sin(t*3.+r*90.))*vec3(.8,.9,1.)*(r-.8)*6.;
 gl_FragColor=vec4(c,1.);}`}))}
function isiklar(S,Z,o){const hm=new T.HemisphereLight(Z.gokort,Z.yer,Z.ort*2);S.add(hm);
 const d=new T.DirectionalLight(Z.isik,Z.guc);d.position.set(...Z.yon).multiplyScalar(1.4);d.castShadow=true;d.shadow.mapSize.set(2048,2048);
 const c=d.shadow.camera,r=o.golge||26;c.left=c.bottom=-r;c.right=c.top=r;c.near=1;c.far=160;d.shadow.bias=-.0006;d.shadow.normalBias=.05;d.shadow.radius=3;S.add(d,d.target);return d}
// Yağan kar / toz: kameranın çevresinde sonsuz sarılan kutu
// Çizgi halinde yağan, kamerayı izleyen yağmur
export function yagmur({n=4200,kutu=[24,20,24],hiz=[-3,-19,1],boy=.6,en=.0065,renk=0xb9d2ee,opak=.42}={}){const R=tohum(11),p=new Float32Array(n*12),k=new Float32Array(n*8),r=new Float32Array(n*4),I=[];
 for(let i=0;i<n;i++){const a=[R(),R(),R()],q=R();for(let j=0;j<4;j++){p.set(a,(i*4+j)*3);k.set([j&1?1:-1,j>>1],(i*4+j)*2);r[i*4+j]=q}const b=i*4;I.push(b,b+1,b+2,b+1,b+3,b+2)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('k',new T.BufferAttribute(k,2));g.setAttribute('r',new T.BufferAttribute(r,1));g.setIndex(I);
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{t:{value:0},K:{value:new T.Vector3(...kutu)},V:{value:new T.Vector3(...hiz)},b:{value:boy},e:{value:en},c:{value:new T.Color(renk)},o:{value:opak}},
 vertexShader:`attribute vec2 k;attribute float r;uniform float t,b,e;uniform vec3 K,V;varying float a;void main(){vec3 q=position*K+V*t*(.8+.4*r);q=mod(q-cameraPosition+K*.5,K)-K*.5;float d=length(q);vec3 y=normalize(V);q+=y*b*(k.y-.5)*(.6+.8*r)+normalize(cross(y,q))*k.x*e*(.6+d*.09);
 a=smoothstep(1.2,3.,d)*(1.-smoothstep(K.x*.36,K.x*.5,d))*(.35+.65*k.y)*(.5+.5*r);gl_Position=projectionMatrix*viewMatrix*vec4(q+cameraPosition,1.);}`,
 fragmentShader:'varying float a;uniform vec3 c;uniform float o;void main(){gl_FragColor=vec4(c,a*o);}'});
 const M=new T.Mesh(g,m);M.frustumCulled=false;M.renderOrder=5;M.guncelle=t=>{m.uniforms.t.value=t};return M}
export function parcacik({n=2600,kutu=[26,20,26],hiz=[-3.2,-1.6,.8],boy=.055,renk=0xffffff,opak=.85,salin=.5,tohumu=5}){
 const g=new T.BufferGeometry(),p=new Float32Array(n*3),r=new Float32Array(n*2),R=tohum(tohumu);
 for(let i=0;i<n;i++){p[i*3]=R();p[i*3+1]=R();p[i*3+2]=R();r[i*2]=R();r[i*2+1]=R()}
 g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('r',new T.BufferAttribute(r,2));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.NormalBlending,uniforms:{t:{value:0},K:{value:new T.Vector3(...kutu)},V:{value:new T.Vector3(...hiz)},b:{value:boy},c:{value:new T.Color(renk)},o:{value:opak},s:{value:salin},h:{value:1000}},
 vertexShader:`attribute vec2 r;uniform float t,b,s,h;uniform vec3 K,V;varying float a;void main(){
 vec3 q=position*K+V*t*(.6+.8*r.x)+s*vec3(sin(t*1.7+r.x*40.),sin(t*1.1+r.y*30.)*.4,cos(t*1.4+r.y*40.));
 q=mod(q-cameraPosition+K*.5,K)-K*.5+cameraPosition;vec4 v=viewMatrix*vec4(q,1.);float d=-v.z;
 a=smoothstep(.4,2.,d)*(1.-smoothstep(K.x*.32,K.x*.5,d));gl_PointSize=min(b*(.5+r.y)*h/d,34.);gl_Position=projectionMatrix*v;}`,
 fragmentShader:`varying float a;uniform vec3 c;uniform float o;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(c,a*o*smoothstep(.5,.05,d));}`});
 const P=new T.Points(g,m);P.frustumCulled=false;P.renderOrder=5;P.guncelle=(t)=>{m.uniforms.t.value=t};return P}
// Zeminde süzülen sis/savrulan kar bulutları
export function sisler(S,H,{n=16,renk=0xffffff,opak=.1,alan=34,boy=11,hiz=-1.6,yuk=1.2}){const R=tohum(77),L=[];
 for(let i=0;i<n;i++){const m=new T.SpriteMaterial({map:dumanDoku(),color:renk,transparent:true,opacity:opak,depthWrite:false,rotation:R()*6});const s=new T.Sprite(m);
 s.userData={x:R()*alan*2,z:(R()-.5)*alan*1.6,v:.6+R()*.8,b:boy*(.6+R()*.8)};S.add(s);L.push(s)}
 return t=>L.forEach(s=>{const u=s.userData;let x=((u.x+hiz*u.v*t)%(alan*2)+alan*2)%(alan*2)-alan;s.position.set(x,H(x,u.z)+yuk,u.z);s.scale.set(u.b,u.b*.5,1);s.material.opacity=opak*sik((alan-Math.abs(x))/8);s.material.rotation+=0})}
export function arazi(H,{boy=130,bol=230,renk,puruz=.95,parilti=0,kx=0,kz=0,golge=true}){const g=new T.PlaneGeometry(boy,boy,bol,bol);g.rotateX(-Math.PI/2);
 const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)+kx,z=p.getZ(i)+kz;p.setX(i,x);p.setZ(i,z);p.setY(i,H(x,z))}g.computeVertexNormals();
 const m=mat(0xffffff,{roughness:puruz});m.onBeforeCompile=s=>{
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wp;').replace('#include <project_vertex>','#include <project_vertex>\nwp=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.uniforms.k1={value:new T.Color(renk[0])};s.uniforms.k2={value:new T.Color(renk[1])};s.uniforms.pr={value:parilti};
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 wp;uniform vec3 k1,k2;uniform float pr;${GLSLGUR}`)
  .replace('#include <color_fragment>',`float nn=fb(wp.xz*.55);float ince=gn(wp.xz*9.);diffuseColor.rgb=mix(k1,k2,smoothstep(.3,.72,nn))*(.9+.16*ince);`)
  .replace('#include <normal_fragment_maps>',`vec2 e=vec2(.07,0.);vec2 pp=wp.xz*vec2(2.2,1.1);float n0=fb(pp);vec3 bmp=vec3(fb(pp+e.xy)-n0,0.,fb(pp+e.yx)-n0)*2.6;normal=normalize(normal-(viewMatrix*vec4(bmp,0.)).xyz);`)
  .replace('#include <opaque_fragment>',`vec2 sg=wp.xz*42.;float sp=step(.9965,h21(floor(sg)))*smoothstep(.5,.1,length(fract(sg)-.5));sp*=step(.55,fract(h21(floor(sg)+5.)+dot(normalize(cameraPosition-wp),vec3(2.3,3.1,1.7))));outgoingLight+=sp*pr*(reflectedLight.directDiffuse+.05)*6.;\n#include <opaque_fragment>`)};
 const o=orgu(g,m,golge);o.castShadow=false;return o}
export function agacGeo(tohumu,kar){const R=tohum(tohumu),P=[],N=[],C=[],yes=new T.Color(0x16261f),yes2=new T.Color(0x22382c),beyaz=new T.Color(0xcfdcec),gov=new T.Color(0x2a1d16);
 const ekle=(g,f)=>{g=g.toNonIndexed();g.computeVertexNormals();const p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i++){P.push(p.getX(i),p.getY(i),p.getZ(i));N.push(n.getX(i),n.getY(i),n.getZ(i));const c=f(p.getY(i),n.getY(i));C.push(c.r,c.g,c.b)}};
 const t=new T.CylinderGeometry(.07,.17,2,6);t.translate(0,1,0);ekle(t,()=>gov);const K=8;
 for(let k=0;k<K;k++){const u=k/(K-1),r=1.75*(1-u*.86),h=1.35*(1-u*.35),y=1+u*5.1;const c=new T.ConeGeometry(r,h,13,3,true);const p=c.attributes.position;
  for(let i=0;i<p.count;i++){const yy=p.getY(i),q=(h/2-yy)/h,a=Math.atan2(p.getZ(i),p.getX(i));const w=1+(.2*Math.sin(a*6+k*2.1)+(R()-.5)*.22)*q;p.setX(i,p.getX(i)*w);p.setZ(i,p.getZ(i)*w);p.setY(i,yy-q*q*.35-(R()*.16)*q)}
  c.translate(0,y+h*.3,0);const top=y+h*.3;ekle(c,(yy,ny)=>{const q=(yy-top)/h;return R()<.1+kar*(.25+q*1.1)?beyaz:(R()<.5?yes:yes2)})}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));return g}
export function orman(S,H,{n=260,kar=.75,ic=6,dis=60,kosul=()=>true,tohumu=3}){const R=tohum(tohumu),M=new T.MeshStandardMaterial({vertexColors:true,roughness:1,flatShading:true,side:T.DoubleSide});
 const yer=[];let d=0;while(yer.length<n&&d++<n*20){const a=R()*6.283,r=ic+Math.sqrt(R())*(dis-ic),x=Math.cos(a)*r,z=Math.sin(a)*r;if(kosul(x,z))yer.push([x,z])}
 for(let v=0;v<3;v++){const L=yer.filter((_,i)=>i%3==v),I=new T.InstancedMesh(agacGeo(11+v*7,kar),M,L.length),D=new T.Object3D();
 L.forEach(([x,z],i)=>{const s=.75+R()*.95;D.position.set(x,H(x,z)-.15,z);D.rotation.set((R()-.5)*.08,R()*6.28,(R()-.5)*.08);D.scale.set(s*(.85+R()*.3),s*1.15,s);D.updateMatrix();I.setMatrixAt(i,D.matrix)});I.castShadow=I.receiveShadow=true;I.frustumCulled=false;S.add(I)}}
function daglar(S,renk,{ic=62,yuk=120,tohumu=0}={}){const g=new T.PlaneGeometry(760,760,190,190);g.rotateX(-Math.PI/2);const p=g.attributes.position;
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),r=Math.hypot(x,z);const k=yum(ic,ic+120,r);p.setY(i,-14+k*(sirt(x/125+tohumu,z/125+3,6)*yuk-6))}
 g.computeVertexNormals();const m=mat(0xffffff);m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wn,wp;').replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nwn=objectNormal;wp=position;');
 s.uniforms.k1={value:new T.Color(renk[0])};s.uniforms.k2={value:new T.Color(renk[1])};
 s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 wn,wp;uniform vec3 k1,k2;${GLSLGUR}`).replace('#include <color_fragment>','diffuseColor.rgb=mix(k2,k1,smoothstep(.62,.84,normalize(wn).y+(fb(wp.xz*.16)-.5)*.35));')};
 const o=new T.Mesh(g,m);S.add(o)}
const K={
 kar_dagi(S,Z,o){const eg=o.egim??.045;const H=(x,z)=>-z*eg+fbm(x*.07+5,z*.07,4)*3.2-1.5+fbm(x*.5,z*.18,3)*.35-.18+yum(18,60,-z)*sirt(x*.03,z*.03,4)*5;
  S.add(arazi(H,{renk:[0xdfe9f5,0xb9cbe2],parilti:1}));daglar(S,[0xc9d7ea,0x2a3345]);
  if(o.agac)orman(S,H,{n:o.agac,ic:16,dis:62,kosul:(x,z)=>z>9||Math.abs(x)>26});
  const f=o.zaman=='firtina';const P=parcacik({n:f?5200:2400,hiz:f?[-13,-2.6,2.5]:[-2.4,-1.3,.6],boy:f?.06:.05,opak:f?.8:.75});S.add(P);
  const s=sisler(S,H,{opak:f?.24:.13,renk:Z.isik,hiz:f?-9:-2});return{H,gun:t=>{P.guncelle(t);s(t)}}},
 orman(S,Z,o){const kr=o.kar??1;const H=(x,z)=>fbm(x*.08,z*.08,4)*2.4-1.2+fbm(x*.6,z*.6,2)*.18;
  S.add(arazi(H,{renk:kr?[0xd5e2f0,0xa9bdd6]:[0x2a2a1e,0x171c12],parilti:kr}));if(kr)daglar(S,[0xc9d7ea,0x2a3345]);
  if(o.agac!==0)orman(S,H,{n:o.agac??300,kar:kr?.75:-.1,ic:o.acik??7,dis:56});
  const P=o.yagmur?yagmur():parcacik(kr?{n:1700,hiz:[-.8,-1.1,.3],boy:.05}:{n:500,hiz:[.2,.12,.1],boy:.03,opak:.5,renk:0xffe0a0});S.add(P);
  const s=sisler(S,H,{opak:kr?.12:.2,renk:Z.isik,hiz:-.8,yuk:.9});return{H,gun:t=>{P.guncelle(t);s(t)}}},
 okyanus(S,Z,o){const siddet=o.dalga??1;const D=[[1,.25,.055,1.1,.9],[.6,-.8,.11,1.5,.5],[-.3,.9,.2,2.1,.24],[.9,.6,.37,2.7,.12]];
  const H=(x,z,t=0)=>{let h=0;for(const[a,b,k,w,A]of D)h+=Math.sin((x*a+z*b)*k*2.2+t*w)*A*siddet;return h};
  const g=new T.PlaneGeometry(420,420,300,300);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),k=.25+.75*Math.hypot(x,z)/210;p.setX(i,x*k);p.setZ(i,z*k)}
  const m=mat(0x0a2030,{roughness:.22,metalness:.35});const u={t:{value:0},sd:{value:siddet}};m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
   const fn=`uniform float t,sd;float dl(vec2 p){float h=0.;${D.map(([a,b,k,w,A])=>`h+=sin(dot(p,vec2(${a.toFixed(3)},${b.toFixed(3)}))*${(k*2.2).toFixed(4)}+t*${w.toFixed(3)})*${A.toFixed(3)};`).join('')}return h*sd;}`;
   s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wp;'+fn).replace('#include <beginnormal_vertex>','vec2 q=position.xz;float e=.3,h0=dl(q);vec3 objectNormal=normalize(vec3(h0-dl(q+vec2(e,0.)),e,h0-dl(q+vec2(0.,e))));').replace('#include <begin_vertex>','vec3 transformed=position;transformed.y+=h0;wp=transformed;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 wp;uniform float t,sd;${GLSLGUR}`).replace('#include <normal_fragment_maps>',`vec2 pp=wp.xz*.9+t*vec2(.35,.2);float n0=fb(pp);vec3 bm=vec3(fb(pp+vec2(.1,0.))-n0,0.,fb(pp+vec2(0.,.1))-n0)*3.2;normal=normalize(normal-(viewMatrix*vec4(bm,0.)).xyz);`)
   .replace('#include <color_fragment>',`float kp=smoothstep(.9,2.1,wp.y/max(sd,.4)+fb(wp.xz*1.3+t*.3)*1.6-.6)*smoothstep(.35,.6,fb(wp.xz*3.));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.72,.78),kp*.8);`)};
  const w=new T.Mesh(g,m);w.receiveShadow=true;S.add(w);const f=o.zaman=='firtina';const P=f?yagmur({hiz:[-6,-18,1]}):parcacik({n:500,hiz:[-1,.1,.2],boy:.03,opak:.35});S.add(P);
  const s=sisler(S,()=>0,{opak:.16,renk:Z.isik,hiz:-1.5,yuk:2.5,alan:60,boy:26});return{H,su:true,gun:t=>{u.t.value=t;P.guncelle(t);s(t)}}},
 col(S,Z,o){const H=(x,z)=>sirt(x*.018+2,z*.03,3)*7-3.5+fbm(x*.2,z*.2,3)*.5-yum(14,4,Math.hypot(x,z))*0;S.add(arazi(H,{renk:[0xb98a5a,0x8e6238],boy:240,bol:260}));daglar(S,[0xa87a50,0x4a3020],{ic:130,yuk:50});
  const P=parcacik({n:900,hiz:[-4,.1,.6],boy:.03,opak:.4,renk:0xffd9a0});S.add(P);const s=sisler(S,H,{opak:.14,renk:0xd9ab78,hiz:-3});return{H,gun:t=>{P.guncelle(t);s(t)}}},
 bosluk(S,Z,o){const H=()=>0;const m=mat(0x0b0e14,{roughness:.32,metalness:.6});const z=orgu(new T.CircleGeometry(60,48),m);z.rotation.x=-Math.PI/2;S.add(z);
  const a=new T.PointLight(o.renk||0x4aa3ff,40,30);a.position.set(-4,4.5,-3);const b=new T.PointLight(0xff6a3a,22,30);b.position.set(4.5,2,3);S.add(a,b);
  const P=parcacik({n:900,hiz:[.12,.1,.05],boy:.028,opak:.6,kutu:[14,12,14],renk:0xbcd8ff});S.add(P);const s=sisler(S,H,{n:9,opak:.08,renk:o.renk||0x4aa3ff,alan:12,boy:9,hiz:-.4,yuk:.5});return{H,gun:t=>{P.guncelle(t);s(t)}}},
 masa(S,Z,o){const H=()=>0;const m=mat(0x3a2415,{roughness:.55});m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wp;').replace('#include <begin_vertex>','#include <begin_vertex>\nwp=position;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 wp;${GLSLGUR}`).replace('#include <color_fragment>','float dm=fb(vec2(wp.x*.5+fb(wp.xy*.6)*.8,wp.y*7.));float tz=smoothstep(.03,.0,abs(fract(wp.y/2.4)-.5)-.485);diffuseColor.rgb*=(.45+dm*1.1)*(1.-.0*tz);')};
  const z=orgu(new T.PlaneGeometry(40,40),m);z.rotation.x=-Math.PI/2;S.add(z);
  const l=new T.SpotLight(0xffc98a,260,22,.55,.75);l.position.set(-2.2,7.5,-2.4);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.bias=-.0004;l.shadow.radius=4;S.add(l,l.target);
  const P=parcacik({n:500,hiz:[.1,.06,.03],boy:.013,opak:.5,kutu:[9,8,9],renk:0xffdcae});S.add(P);return{H,karanlik:true,gun:t=>{P.guncelle(t);l.intensity=260*(1-.06*Math.abs(Math.sin(t*13)*Math.sin(t*3.1)))}}},
 harita(S,Z,o){const dz=o.deniz?1:0;const H=(x,z)=>{const h=sirt(x*.075+(o.tohum||1),z*.075+2,5)*3.4+fbm(x*.2,z*.2,3)*.8-1.2;return dz?Math.max(-.15,h*yum(4,10,Math.hypot(x-6,z+6))*1.2-1+yum(9,3,Math.hypot(x+2,z-3))*1.4):h};
  const g=new T.PlaneGeometry(52,52,300,300);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,H(p.getX(i),p.getZ(i)));g.computeVertexNormals();
  const u={t:{value:0},ac:{value:0},c:{value:new T.Color(o.renk||0x59c8ff)}};const m=mat(0x0c1622,{roughness:.6,metalness:.3});m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wp;').replace('#include <begin_vertex>','#include <begin_vertex>\nwp=position;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 wp;uniform float t,ac;uniform vec3 c;').replace('#include <opaque_fragment>',`float r=length(wp.xz);float k=smoothstep(ac*32.,ac*32.-4.,r);
   float y=wp.y*3.4;float fw=fwidth(y);float l=1.-smoothstep(0.,1.5*fw,abs(fract(y-.5)-.5));float yk=wp.y*.68;float f2=fwidth(yk);float l2=1.-smoothstep(0.,2.2*f2,abs(fract(yk-.5)-.5));
   vec2 q=wp.xz*.5;vec2 fq=fwidth(q);vec2 gg=1.-smoothstep(vec2(0.),fq*1.2,abs(fract(q-.5)-.5));float iz=max(gg.x,gg.y);
   float tr=smoothstep(1.2,0.,abs(r-mod(t*7.,40.)))*.35;outgoingLight+=c*(l*.2+l2*.6+iz*.05+tr*(.15+l))*k+c*.05*max(wp.y,0.)*k;outgoingLight+=c*1.6*smoothstep(1.,0.,abs(r-ac*32.+1.))*step(ac,.98);\n#include <opaque_fragment>`)};
  const M=orgu(g,m);M.castShadow=false;S.add(M);const P=parcacik({n:500,hiz:[.1,.15,0],boy:.035,opak:.5,kutu:[24,14,24],renk:o.renk||0x9fdcff});S.add(P);return{H,karanlik:true,gun:(t,lt)=>{u.t.value=t;u.ac.value=yum(-.35,1.1,lt);P.guncelle(t)}}}
};
export const ORTAMLAR=Object.keys(K);
export function ortamKur(S,o){const Z={...ZAMAN[o.zaman||'gece']};const f=K[o.tip||'kar_dagi'];if(!f)throw Error('ortam yok: '+o.tip);
 const koyu=['bosluk','masa','harita'].includes(o.tip);if(koyu)Object.assign(Z,{sis:o.tip=='masa'?0x080504:0x04070d,yog:o.tip=='masa'?.03:o.tip=='harita'?.026:.045,ort:o.tip=='masa'?.12:.3,guc:o.tip=='masa'?.15:o.tip=='harita'?1.1:.5});
 if(o.tip=='okyanus'){Z.yog*=.75}
 S.fog=new T.FogExp2(Z.sis,Z.yog*(o.sis??1));S.background=new T.Color(Z.sis);let g;if(!koyu){g=gok(Z);S.add(g)}
 const d=isiklar(S,Z,o);const R=f(S,Z,o);return{...R,Z,gunes:d,guncelle:(t,lt,cam)=>{R.gun(t,lt);if(g){g.position.copy(cam.position);g.material.uniforms.t.value=t}}}}
