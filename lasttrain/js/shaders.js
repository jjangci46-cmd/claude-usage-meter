// 셰이더. 세상 전체가 질감 묶음 하나(uTex)와 정점 색을 함께 쓴다.
const COMMON = `
const float PI=3.14159265;
uniform vec3 uCam,uSun,uSunCol; uniform float uTime,uNear;
uniform sampler2D uSky; uniform sampler2DArray uTex; uniform sampler2DShadow uSh0,uSh1; uniform mat4 uM0,uM1;
uniform vec4 uLP[6]; uniform vec4 uLC[6]; uniform vec3 uFog; uniform vec2 uShPx; uniform float uFx; uniform vec3 uAmb;
vec2 dir2uv(vec3 d){return vec2(atan(d.x,d.z)/(2.*PI)+.5, acos(clamp(d.y,-1.,1.))/PI);}
vec3 sky(vec3 d,float lod){vec3 c=textureLod(uSky,dir2uv(d),lod).rgb;return c*c*4.;}
float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
// 카메라와 주인공 사이를 가리는 것은 성기게 비워 언제나 주인공이 보이게 한다
uniform vec4 uSee; uniform float uVe; bool veil(vec3 p,vec3 n,float m){ if(uSee.w<=0.||n.y>.72)return false; vec3 a=uSee.xyz-uCam,v=p-uCam; float L=length(a); vec3 d=a/L; float t=dot(v,d); if(t<.05||t>L-m+uVe)return false; float R=uSee.w*(.42+.58*t/L),r=length(v-d*t); return r<R&&hash(floor(gl_FragCoord.xy)*.71)>smoothstep(.62,1.,r/R)*.95+.05; }
float shadow(vec3 P,vec3 N){
  vec3 q=P+N*.035; vec3 a=(uM0*vec4(q,1.)).xyz*.5+.5,b=(uM1*vec4(q,1.)).xyz*.5+.5; float s=1.;
  if(all(greaterThan(a,vec3(0.)))&&all(lessThan(a,vec3(1.)))){ s=0.; for(int i=0;i<4;i++){vec2 o=vec2(i&1,i>>1)-.5; s+=texture(uSh0,vec3(a.xy+o*uShPx.x*1.6,a.z-.0009));} s*=.25; }
  if(uFx>0.&&all(greaterThan(b,vec3(.002)))&&all(lessThan(b,vec3(.998)))){ float t=0.; for(int i=0;i<4;i++){vec2 o=vec2(i&1,i>>1)-.5; t+=texture(uSh1,vec3(b.xy+o*uShPx.y*1.5,b.z-.0016));} s=min(s,t*.25); }
  return s;
}
vec3 fog(vec3 c,vec3 P){
  vec3 v=P-uCam; float d=length(v); vec3 r=v/d; float h=exp(-max(0.,P.y+1.)*uFog.y); float f=1.-exp(-pow(d*uFog.x,1.35)*(.35+h));
  float s=pow(max(0.,dot(r,uSun)),6.); vec3 fc=sky(normalize(vec3(r.x,max(.03,r.y)*.6+.04,r.z)),5.)*uFog.z; fc=mix(fc,uSunCol*.30,s*.55); return mix(c,fc,clamp(f,0.,.94));
}
struct Mat{vec3 alb;float rough,metal,ao;};
vec3 shade(Mat m,vec3 P,vec3 N,vec3 V,vec3 amb,float sunK){
  float nv=max(dot(N,V),.04),a=m.rough*m.rough,a2=a*a; vec3 F0=mix(vec3(.04),m.alb,m.metal),dif=m.alb*(1.-m.metal),o=dif*amb*m.ao;
  vec3 R=reflect(-V,N); float up=clamp(R.y*.5+.65,0.,1.); vec3 Fr=F0+(max(vec3(1.-m.rough),F0)-F0)*pow(1.-nv,5.); o+=sky(vec3(R.x,abs(R.y)*.9+.02,R.z),m.rough*7.)*Fr*m.ao*up*(.35+.65*clamp(dot(amb,vec3(.5)),0.,1.3));
  vec3 L=uSun,H=normalize(L+V); float nl=max(dot(N,L),0.); if(nl*sunK>0.){float nh=max(dot(N,H),0.),d=nh*nh*(a2-1.)+1.,k=(m.rough+1.);k=k*k*.125; float g=1./((nl*(1.-k)+k)*(nv*(1.-k)+k)*4.); o+=(dif/PI*1.0+a2/(PI*d*d)*g*(F0+(1.-F0)*pow(1.-max(dot(H,V),0.),5.)))*uSunCol*nl*sunK;}
  for(int i=0;i<6;i++){ if(uLP[i].w<=0.)continue; vec3 l=uLP[i].xyz-P; float q=length(l); if(q>uLP[i].w)continue; l/=q; float w=q/uLP[i].w; w=1.-w*w*w*w; w=w*w/(q*q+.6); float n=max(dot(N,l),0.),nh=max(dot(N,normalize(l+V)),0.),d=nh*nh*(a2-1.)+1.; o+=(dif/PI+F0*a2/(PI*d*d)*.25)*uLC[i].rgb*(n*w*mix(1.,m.ao,.5)); }
  return o;
}
// 인물용 명암: 밝은 쪽과 어두운 쪽을 또렷하게 가른다
uniform vec3 uKey; uniform vec4 uTone;
vec3 even(vec3 a){float l=dot(a,vec3(.3,.59,.11));return mix(vec3(l),a,.55);}
vec3 cel(vec3 alb,float rough,float metal,float ao,vec3 P,vec3 N,vec3 V,vec3 up,vec3 dn,float s,float soft){
  vec3 amb=even(mix(dn,up,N.y*.5+.5))+uAmb*.8; float al=dot(amb,vec3(.3,.59,.11)); amb*=max(1.,uTone.x/max(al,.001));
  float nl=dot(N,uKey)*.5+.5, w=.035+soft; float k=smoothstep(.50-w,.50+w,nl)*mix(uTone.w,1.,s); float deep=smoothstep(.20-w,.20+w,nl);
  vec3 sun=mix(uSunCol,vec3(dot(uSunCol,vec3(.33))),.35)*uTone.y; vec3 o=alb*(1.-metal*.65)*(amb*mix(.72,1.,deep)*mix(.7,1.,ao)+sun*k);
  vec3 H=normalize(uKey+V); float nh=max(dot(N,H),0.), nv=max(dot(N,V),0.);
  if(metal>.5){ vec3 R=reflect(-V,N); float band=smoothstep(.35,.55,R.y*.5+.5)*.55+smoothstep(.86,.9,R.y*.5+.5)*.35; vec3 env=mix(amb*.6,sky(vec3(R.x,abs(R.y)*.8+.1,R.z),4.5)*.9+amb*.5,band); o+=alb*env*ao*(1.15-rough*.6); o+=(alb*.7+.3)*sun*smoothstep(.965-rough*.06,.985-rough*.05,nh)*(1.6-rough)*mix(.35,1.,s); }
  else o+=sun*alb*smoothstep(.93,.99,nh)*(1.-rough)*.5*s;
  for(int i=0;i<6;i++){ if(uLP[i].w<=0.)continue; vec3 l=uLP[i].xyz-P; float q=length(l); if(q>uLP[i].w)continue; l/=q; float a=q/uLP[i].w; a=1.-a*a*a*a; a=a*a/(q*q+1.4); o+=alb*(1.-metal*.4)*uLC[i].rgb*a*.34*smoothstep(-.05,.35,dot(N,l)); }
  float rim=smoothstep(.62,.78,1.-nv)*smoothstep(-.25,.5,dot(N,normalize(vec3(uSun.x,.35,uSun.z)))); o+=rim*(uSunCol*.10+amb*.55)*uTone.z*(.35+alb*.9)*mix(.55,1.,ao);
  return o;
}
vec3 bump(vec3 N,vec3 P,vec2 uv,vec2 n){ vec3 px=dFdx(P),py=dFdy(P); vec2 a=dFdx(uv),b=dFdy(uv); vec3 q=cross(py,N),r=cross(N,px); vec3 T=q*a.x+r*b.x,B=q*a.y+r*b.y; float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12)); return normalize(N+(T*n.x+B*n.y)*k); }
`;
const VFOOT = `gl_Position=uVP*vec4(P,1.); vP=P; `;
export const WORLD_V = `
in vec4 aPos,aNrm; in vec2 aUV; in vec4 aCol,aMat; uniform mat4 uVP; uniform vec4 uBox; uniform vec2 uLine;
#ifdef SKIN
in uvec4 aJnt; in vec4 aWgt; uniform sampler2D uBones; uniform int uRow; flat out vec4 vX,vA0,vA1;
#endif
#ifdef INST
in vec4 iA,iB,iC; flat out vec4 vX,vA0,vA1;
#endif
#ifdef STATIC
in vec4 aLit; out vec3 vLit; uniform float uTime;
#endif
out vec3 vP,vN,vC; out vec4 vM; out vec2 vUV; out float vAO;
#ifdef SKIN
mat3x4 bone(uint j,int r){int x=int(j)*3;return mat3x4(texelFetch(uBones,ivec2(x,r),0),texelFetch(uBones,ivec2(x+1,r),0),texelFetch(uBones,ivec2(x+2,r),0));}
#endif
#ifdef INST
vec3 rot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
#endif
void main(){
  vec3 p=aPos.xyz*uBox.w+uBox.xyz,n=aNrm.xyz*1.008; vec3 P,N;
#ifdef SKIN
  int r=uRow+gl_InstanceID; mat3x4 m=bone(aJnt.x,r)*aWgt.x; if(aWgt.y>0.)m+=bone(aJnt.y,r)*aWgt.y; if(aWgt.z>0.)m+=bone(aJnt.z,r)*aWgt.z; if(aWgt.w>0.)m+=bone(aJnt.w,r)*aWgt.w; P=vec4(p,1.)*m; N=vec4(n,0.)*m; vX=texelFetch(uBones,ivec2(90,r),0); vA0=texelFetch(uBones,ivec2(91,r),0); vA1=texelFetch(uBones,ivec2(92,r),0);
#elif defined(INST)
  P=rot(iB,p*iA.w)+iA.xyz; N=rot(iB,n); vX=vec4(0,0,0,iC.w); vA0=vec4(iC.rgb,0.); vA1=vec4(iC.rgb*.5,0.);
#else
  P=p;N=n; vLit=aLit.rgb*aLit.rgb*(aLit.a*8.); if(aPos.w>0.){ float w=uTime*1.35+p.x*.35+p.z*.27,g=.6+.4*sin(uTime*.37+p.x*.05); P+=vec3(sin(w)+.4*sin(w*2.7+p.y),.25*sin(w*1.9+p.y*2.),.7*cos(w*.83+p.y*.6))*aPos.w*.17*g; }
#endif
#ifdef LINE
  vec4 cp=uVP*vec4(P,1.); P+=normalize(N)*min(uLine.x*cp.w,uLine.y);
#endif
  ${VFOOT}
  vN=N; vC=aCol.rgb*aCol.rgb; vAO=aCol.a; vM=aMat; vUV=aUV/512.;
}`;
export const WORLD_F = COMMON + `
in vec3 vP,vN,vC; in vec4 vM; in vec2 vUV; in float vAO; out vec4 o;
#ifdef STATIC
in vec3 vLit;
#else
flat in vec4 vX,vA0,vA1;
#endif
uniform float uWet,uSnow;
void main(){
  vec3 N=normalize(vN); vec3 V=normalize(uCam-vP); if(dot(N,V)<0.&&!gl_FrontFacing)N=-N; vec4 t=texture(uTex,vec3(vUV,floor(vM.z*255.+.5)));
  Mat m; m.alb=vC*(t.r*t.r*3.2); m.rough=clamp(vM.x*(.55+t.a*.9),.08,1.); m.metal=vM.y; m.ao=vAO; vec2 nm=(t.gb-.5019)*2.;
#ifndef STATIC
  if(vX.w<-1.5){ float ds=-vX.w-2.; vec3 Vn=normalize(uCam-vP),Nn=normalize(vN); float nv=abs(dot(Nn,Vn)),sa=texture(uTex,vec3(vP.xz*.55+vec2(0.,vP.y*.8),4.)).r; if(ds>0.&&sa<ds*1.1)discard; float rm=pow(1.-nv,2.7),u=fract(dot(vP.xz,vec2(.62,.47))-uTime*.55),w=smoothstep(.0,.05,u)*smoothstep(.42,.36,u)*smoothstep(-.2,.4,sin(vP.y*5.2+1.)); vec3 c=vec3(.006,.030,.030)+vec3(.02,.10,.095)*pow(nv,3.)*(.5+sa)+vX.rgb*(rm*1.45+w*(.12+rm*.5))+vM.w*vec3(3.,2.,.7); o=vec4(fog(c,vP),1.); return; }
  if(vX.w<0.){ float q=hash(gl_FragCoord.xy*.37); float rm=1.-abs(dot(normalize(vN),normalize(uCam-vP))); if(q>-vX.w*(.18+rm*1.1))discard; o=vec4(vX.rgb*(1.2+rm*5.),1.); return; }
  if(vX.w>0.){ float n=texture(uTex,vec3(vP.xz*.9+vP.y*.7,4.)).r+hash(floor(vP.xy*90.))*.15; if(n<vX.w*1.25)discard; if(n<vX.w*1.25+.07){o=vec4(vec3(5.,1.4,.25),1.);return;} }
#endif
#ifdef SKIN
  if(veil(vP,vN,.9))discard;
#else
  if(veil(vP,vN,.35))discard;
#endif
  // 카메라 바로 앞을 가리는 물건은 성기게 비운다
#ifndef SKIN
  { float q=distance(uCam,vP); if(q<1.7&&vN.y<.75&&hash(floor(gl_FragCoord.xy)*.71)>smoothstep(.35,1.7,q))discard; }
#else
  if(uNear>0.){ float q=distance(uCam,vP); if(q<uNear&&hash(floor(gl_FragCoord.xy)*.71)>smoothstep(.3,1.,q/uNear))discard; }
#endif
#ifndef SKIN
  // 눈: 위를 보는 면에 쌓인다. 땅은 가운데가 밟혀 군데군데 돌이 드러난다
  if(uSnow>0.){ float n=texture(uTex,vec3(vP.xz*.13,4.)).r*.6+texture(uTex,vec3(vP.xz*.7+vP.y*.4,4.)).r*.4; float k=uSnow*smoothstep(.34,.60,vN.y+(n-.5)*.7); if(vP.y<.36)k*=mix(smoothstep(.40,.60,n+.05*min(abs(vP.x),6.)),1.,.18); m.alb=mix(m.alb,vec3(.84,.89,.97)*(.88+.24*n),k); m.rough=mix(m.rough,.86,k); m.metal*=1.-k; nm*=1.-.75*k; }
#endif
  N=bump(N,vP,vUV,nm*1.15);
#ifdef STATIC
  vec3 amb=vLit; { float l=dot(amb,vec3(.3,.59,.11)); amb=mix(vec3(l),amb,.86)*vec3(.94,.97,1.06)+uAmb*vAO*(.55+.45*vN.y); } float wet=uWet*smoothstep(.75,.95,vN.y); m.rough=mix(m.rough,m.rough*.45,wet); m.alb*=1.-.25*wet;
#else
  vec3 amb=mix(vA1.rgb,vA0.rgb,N.y*.5+.5);
#endif
  float s=dot(N,uSun)>0.?shadow(vP,normalize(vN)):0.;
#ifdef SKIN
  vec3 c=cel(m.alb,m.rough,m.metal,m.ao,vP,N,V,vA0.rgb,vA1.rgb,s,.05); float rim=pow(1.-max(dot(N,V),0.),2.5); c+=vX.rgb*(.22+rim*1.5);
#else
  vec3 c=shade(m,vP,N,V,amb,s);
#endif
#ifdef INST
  c+=m.alb*(1.-m.metal*.6)*max(0.,dot(N,normalize(V+vec3(0.,.55,0.))))*(.10+.55*vA0.rgb)*.62;
#endif
  float kG=1.;
#ifdef STATIC
  if(vM.w>.15&&vM.w<.45&&vM.x<.28){ float nv=abs(dot(N,V)); vec3 q=vP-V*.55,q2=vP-V*1.6; float a=texture(uTex,vec3(q.xy*.42+q.z*.31,4.),1.).r,b=texture(uTex,vec3(q2.zy*.23+q2.x*.17,4.),2.).r; float ve=smoothstep(.05,.0,abs(a-.5))*.9; kG=.16+1.5*pow(1.-nv,2.6)+.75*smoothstep(.48,.80,b)+ve*.5; }
  else if(vM.w>=.392&&abs(vN.y)<.3){ vec2 w=vec2(vP.x+vP.z,vP.y); kG=.42+1.05*texture(uTex,vec3(w*.33,4.),1.).r+.35*(texture(uTex,vec3(w*1.7+.3,4.)).r-.5); if(vC.r>vC.b*1.3)kG*=mix(.36,1.,smoothstep(.08,.30,vC.g/max(vC.r,.01))); }
#endif
  c+=vC*vM.w*(7.+2.*sin(uTime*7.+vP.x*3.+vP.z*2.)*vM.w)*kG;
  o=vec4(fog(c,vP),1.);
}`;
// 외곽선: 살짝 부풀린 뒷면을 어둡게
export const LINE_F = COMMON + `in vec3 vP,vC; flat in vec4 vX; out vec4 o; void main(){ if(vX.w>.02||vX.w<0.||veil(vP,vec3(0.),.9))discard; o=vec4(fog(vC*vC*.05+vX.rgb*.15,vP),1.); }`;
// 얼굴·머리·옷: 그림 한 장을 입힌 몸. aCol=눈 감기 변형+흔들림, aMat=입 벌리기 변형+살갗 구분
export const TOON_V = `
in vec4 aPos,aNrm; in vec2 aUV; in vec4 aCol,aMat,aLit,iA,iB; in uvec4 aJnt; in vec4 aWgt; uniform sampler2D uBones; uniform int uRow; uniform mat4 uVP; uniform vec4 uBox; uniform vec2 uLine; flat out vec4 vX,vA0,vA1,vF; out vec3 vP,vN,vL; out vec2 vUV; out float vK;
mat3x4 bone(uint j,int r){int x=int(j)*3;return mat3x4(texelFetch(uBones,ivec2(x,r),0),texelFetch(uBones,ivec2(x+1,r),0),texelFetch(uBones,ivec2(x+2,r),0));}
void main(){ int r=uRow+gl_InstanceID; vec4 h=texelFetch(uBones,ivec2(93,r),0); vF=texelFetch(uBones,ivec2(94,r),0); vec3 p=aPos.xyz*uBox.w+uBox.xyz+aCol.xyz*.03*h.w+(aMat.xyz*vF.x+aLit.xyz*vF.y+iA.xyz*vF.z+iB.xyz*vF.w)*.03,n=aNrm.xyz;
  mat3x4 m=bone(aJnt.x,r)*aWgt.x; if(aWgt.y>0.)m+=bone(aJnt.y,r)*aWgt.y; if(aWgt.z>0.)m+=bone(aJnt.z,r)*aWgt.z; if(aWgt.w>0.)m+=bone(aJnt.w,r)*aWgt.w; vec3 P=vec4(p,1.)*m+h.xyz*aCol.w*aCol.w; vN=vec4(n,0.)*m; vK=aMat.w; vX=texelFetch(uBones,ivec2(90,r),0); vA0=texelFetch(uBones,ivec2(91,r),0); vA1=texelFetch(uBones,ivec2(92,r),0); vL=vec3(0.);
#ifdef LINE
  if(vK<.1){gl_Position=vec4(2.,2.,2.,1.);vP=P;vUV=vec2(0.);return;} vec4 cp=uVP*vec4(P,1.); P+=normalize(vN)*min(uLine.x*cp.w,uLine.y)*(vK>.9?.75:1.);
#endif
  gl_Position=uVP*vec4(P,1.); vP=P; vUV=aUV/32767.; }`;
export const TOON_F = COMMON + `
in vec3 vP,vN,vL; in vec2 vUV; in float vK; flat in vec4 vX,vA0,vA1,vF; out vec4 o; uniform sampler2D uAtlas; uniform vec3 uLining;
void main(){ vec4 t=texture(uAtlas,vUV); if(t.a<.35)discard; if(veil(vP,vN,1.))discard; if(uNear>0.){ float q=distance(uCam,vP); if(q<uNear&&hash(floor(gl_FragCoord.xy)*.71)>smoothstep(.3,1.,q/uNear))discard; } vec3 alb=t.rgb*t.rgb; vec3 N=normalize(vN),V=normalize(uCam-vP);
#ifndef LINE
  if(vX.w<-1.5){ float ds=-vX.w-2.; vec3 Vn=normalize(uCam-vP),Nn=normalize(vN); float nv=abs(dot(Nn,Vn)),sa=texture(uTex,vec3(vP.xz*.55+vec2(0.,vP.y*.8),4.)).r; if(ds>0.&&sa<ds*1.1)discard; float rm=pow(1.-nv,2.7),u=fract(dot(vP.xz,vec2(.62,.47))-uTime*.55),w=smoothstep(.0,.05,u)*smoothstep(.42,.36,u)*smoothstep(-.2,.4,sin(vP.y*5.2+1.)); vec3 c=vec3(.006,.030,.030)+vec3(.02,.10,.095)*pow(nv,3.)*(.5+sa)+vX.rgb*(rm*1.45+w*(.12+rm*.5)); o=vec4(fog(c,vP),1.); return; }
  if(vX.w<0.){ float q=hash(gl_FragCoord.xy*.37); float rm=1.-abs(dot(normalize(vN),normalize(uCam-vP))); if(q>-vX.w*(.18+rm*1.1))discard; o=vec4(vX.rgb*(1.2+rm*5.),1.); return; }
#endif
  if(vX.w>0.){ float n=texture(uTex,vec3(vP.xz*.9+vP.y*.7,4.)).r+hash(floor(vP.xy*90.))*.15; if(n<vX.w*1.25)discard; if(n<vX.w*1.25+.07){o=vec4(vec3(5.,1.4,.25),1.);return;} }
#ifdef LINE
  if(vX.w>.02||vX.w<0.)discard; o=vec4(fog(alb*alb*.10+alb*.035,vP),1.); return;
#endif
  bool back=!gl_FrontFacing; if(vK>.2&&vK<.3&&back){N=-N; alb=mix(alb*.35,uLining*uLining,.8);} else if(back)N=-N;
  if(vK<.1){ vec3 up=even(vA0.rgb); float l=dot(up,vec3(.3,.59,.11)); up*=max(1.,(uTone.x*1.35)/max(l,.001)); o=vec4(fog(alb*(up*1.05+uSunCol*uTone.y*.45)+vX.rgb*.2,vP),clamp(t.a*1.4,0.,1.)); return; }
  bool skin=vK>.9,hair=vK>.4&&vK<.6; if(skin)N=normalize(N+V*.35); float s=shadow(vP+uKey*(skin?.05:.02),normalize(vN)); if(skin)s=mix(s,1.,.25);
  vec3 c=cel(alb,hair?.45:.8,0.,1.,vP,N,V,vA0.rgb,vA1.rgb,s,skin?.03:.015);
  if(skin){ float nl=dot(N,uKey)*.5+.5; c*=mix(vec3(1.),vec3(1.10,.94,.90),1.-smoothstep(.42,.60,nl)); }
  if(hair){ vec3 T=normalize(cross(N,cross(vec3(0.,1.,0.),N))); float th=dot(T,normalize(uKey+V)); float sp=pow(max(0.,1.-th*th),40.); c+=alb*uSunCol*uTone.y*sp*.55; }
  if(skin||hair){ vec3 li=c/max(alb,vec3(.03)); float L=max(li.r,max(li.g,li.b)); if(L>.50)c*=(.50+.40*(1.-exp(-(L-.50)/.55)))/L; if(hair){ c=mix(c,alb*dot(c/max(alb,vec3(.03)),vec3(.3,.59,.11)),.5); float g=dot(alb,vec3(.333)); c*=mix(1.12,mix(.74,1.06,smoothstep(.55,.88,g)),smoothstep(.22,.45,g)); } }
  { float m=max(c.r,max(c.g,c.b)); if(m>.72)c*=(.72+.42*(1.-exp(-(m-.72)/.42)))/m; } // 밝은 불 앞에서도 살결과 머리칼이 하얗게 날아가지 않게 누른다
  float rim=pow(1.-max(dot(N,V),0.),2.5); c+=vX.rgb*(.22+rim*1.5); o=vec4(fog(c,vP),1.); }`;
export const DEPTH_F = `out vec4 o; in vec3 vP; void main(){ }`;
export const SKY_V = `uniform mat4 uIVP; out vec3 vD; void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); vec4 a=uIVP*vec4(p,1.,1.); vec4 b=uIVP*vec4(p,-1.,1.); vD=a.xyz/a.w-b.xyz/b.w; gl_Position=vec4(p,1.,1.);}`;
// 하늘. uSea 가 켜지면(종장 비행) 지평선 아래를 두 겹의 구름바다로 채운다
export const SKY_F = COMMON + `uniform float uDisc; uniform vec4 uSea,uOld; in vec3 vD; out vec4 o; float cl(vec2 p){return texture(uTex,vec3(p*.45,4.),1.5).r*.50+texture(uTex,vec3(p*1.15+.37,4.),1.).r*.32+texture(uTex,vec3(p*2.9+.11,4.),.5).r*.18;}
vec3 sea(vec3 d,vec3 c){ float y=max(-d.y,.004); vec2 s=uSun.xz/max(length(uSun.xz),.01); vec3 far=sky(normalize(vec3(d.x,.05,d.z)),5.); for(int i=0;i<2;i++){ float H=i==0?46.:24.; vec2 r=d.xz/y*H,p=(uCam.xz+vec2(0.,uSea.w)+r)*.0032+float(i)*.41; float a=smoothstep(.30,.66,cl(p)),b=smoothstep(.30,.66,cl(p+s*.030)),l=clamp(.38+(a-b)*2.2,0.,1.); float m=i==0?1.:smoothstep(.30,.62,a)*.94; vec3 q=uSea.rgb*(.08+a*.95)+(uSea.rgb*1.1+uSunCol*.040)*l*l*(.25+a); q=mix(far,q,exp(-length(r)*.0030)); c=mix(c,q,m*smoothstep(0.,.045,-d.y)); } return c; }
void main(){vec3 d=normalize(vD); vec3 c=sky(vec3(d.x,max(d.y,-.12),d.z),0.); if(d.y<-.03&&uSea.w<=0.){ vec3 h=normalize(vec3(d.x,-.05,d.z)); c=mix(c,sky(h,5.)*mix(1.,.72,smoothstep(.10,.8,-d.y)),smoothstep(.03,.13,-d.y)); } if(uOld.w>0.){ float a=acos(clamp(dot(d,uOld.xyz),-1.,1.)); if(a<.62){ vec2 e=vec2(cos(1.05),sin(1.05)); float b=max(d.y,-.12); c=mix(sky(vec3(d.x*e.x-d.z*e.y,b,d.x*e.y+d.z*e.x),0.),c,smoothstep(.34,.60,a)); } } // 그림에 박힌 해를 지운다
  float a=acos(clamp(dot(d,uSun),-1.,1.)); if(uDisc>0.){ float k=uDisc/.115,q=smoothstep(uDisc*.90,uDisc*1.02,a); c=mix(c*vec3(.35,.3,.35)*(uOld.w>0.?.08:1.),c+uSunCol*.16*exp(-a*7./k),q); c+=uSunCol*1.1*exp(-abs(a-uDisc)*46./k)*smoothstep(uDisc*.91,uDisc*1.025,a); } else c+=uSunCol*.30*exp(-a*9.); if(uSea.w>0.&&d.y<0.)c=sea(d,c); o=vec4(c,1.);}`;

// 입자: 네모 한 장을 여러 번. iA 위치+크기, iB 색(이미 곱한 투명도), iC 늘림 방향+회전, iD 그림 번호·바닥 붙임
export const PART_V = `in vec4 iA,iB,iC,iD; uniform mat4 uVP; uniform vec3 uCam,uR,uU; out vec2 q; out vec4 vC; flat out float vK; out vec3 vP; out float vS; flat out vec2 vG;
void main(){ vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; q=c; vC=iB; vK=iD.x; if(vK>1.5&&vK<3.5)vC*=smoothstep(vK>2.5?1.3:.5,vK>2.5?3.6:1.9,distance(uCam,iA.xyz)); vec3 P; float l=length(iC.xyz);
  if(iD.y>.5){ float s=sin(iC.w),k=cos(iC.w); vec2 r=vec2(c.x*k-c.y*s,c.x*s+c.y*k); P=iA.xyz+vec3(r.x,0.,r.y)*iA.w; }
  else if(l>.001){ vec3 d=iC.xyz/l; vec3 s=normalize(cross(d,uCam-iA.xyz)); P=iA.xyz+s*c.x*iA.w+d*(c.y*.5-.5)*l; }
  else { float s=sin(iC.w),k=cos(iC.w); vec2 r=vec2(c.x*k-c.y*s,c.x*s+c.y*k); P=iA.xyz+(uR*r.x+uU*r.y)*iA.w; }
  vP=P; vS=iD.z; vG=vec2(iD.w,clamp(iA.w*.7,.12,.9)); gl_Position=uVP*vec4(P,1.); }`;
export const PART_F = `in vec2 q; in vec4 vC; flat in float vK; in vec3 vP; in float vS; flat in vec2 vG; out vec4 o; uniform float uTime; uniform sampler2DArray uTex;
float n(vec2 p){return texture(uTex,vec3(p,4.)).r;}
void main(){ float r=length(q),a; vec4 c=vC; int k=int(vK+.5);
  if(k==0)a=exp(-r*r*4.)*smoothstep(1.,.7,r);                                   // 부드러운 빛
  else if(k==1)a=smoothstep(1.,0.,abs(q.x))*smoothstep(-1.,.9,q.y)*smoothstep(1.,.92,q.y); // 불똥 꼬리
  else if(k==2){a=smoothstep(1.,.15,r)*smoothstep(.12,.62,n(q*.21+vS)*1.25-r*.28)*smoothstep(0.,vG.y,vP.y-vG.x); }        // 연기
  else if(k==3){ float y=q.y*.5+.5,tm=uTime*(1.15+fract(vS*7.)*.4)+vS*9.; float sw=(n(vec2(vS*3.,y*.35-tm*.55))-.36)*1.5*y; float x=q.x+sw; float w=mix(.62,.10,pow(y,.85))*smoothstep(0.,.10,y+.02); float e=n(vec2(x*.20+vS*2.,y*.26-tm*.62))*.62+n(vec2(x*.42-vS,y*.52-tm*1.05))*.38; float f=1.-abs(x)/max(w*1.5,.01); f=f*.9+(e-.36)*1.9-y*.42; f*=smoothstep(1.,.86,abs(q.x)); float a1=smoothstep(.0,.07,f),a2=smoothstep(.26,.36,f),a3=smoothstep(.58,.70,f+(1.-y)*.10); vec3 h=mix(vec3(.62,.045,.006),vec3(1.05,.24,.025),a2); h=mix(h,vec3(1.25,.62,.13),a3); if(c.b>c.r*1.6)h=h.bgr; else if(c.g>c.r*1.4)h=h.grb; else if(c.b>c.g*1.9)h=vec3(h.r*.72,h.g*.5+h.b*.4,h.r*.95); else if(c.r>c.g*2.2)h=vec3(h.r,h.g*.28,h.g*.34); a=a1*smoothstep(0.,.10,y-.22*q.x*q.x); o=vec4(h*c.rgb*a,a*min(max(c.a,.30),c.a*4.)); return; } // 불꽃
  else if(k==9){ float an=atan(q.y,q.x),sw=an+uTime*.8-log(r+.06)*2.8; vec2 p2=vec2(cos(sw),sin(sw))*r; float n1=n(p2*.42+vec2(uTime*.02,vS)),n2=n(p2*.95-vec2(uTime*.05,vS)),edge=.80+(n1-.5)*.22+.03*sin(an*5.+uTime*2.6); float ins=smoothstep(edge,edge-.10,r),rim=smoothstep(.13,.0,abs(r-edge+.03)); vec3 deep=mix(vec3(.010,.022,.030),c.rgb*.34,smoothstep(.44,.86,n1)*(.2+r))+c.rgb*.10*smoothstep(.55,.8,n2)+vec3(1.,.86,.55)*(smoothstep(.060,.0,length(q-vec2(-.13,-.10)))+smoothstep(.060,.0,length(q-vec2(.13,-.10))))*(.8+.2*sin(uTime*3.)); vec3 cc=deep*ins+c.rgb*2.0*rim*(.45+n2)+vec3(.8,.85,1.)*rim*rim*.7; float hal=exp(-max(r-edge,0.)*9.)*.30*(1.-ins)*smoothstep(1.,.9,r); o=vec4((cc+c.rgb*hal)*c.a,max(ins*.97,rim)*c.a); return; } // 게이트의 소용돌이
  else if(k==4){a=smoothstep(.08,0.,abs(r-.88))+.05*smoothstep(1.,.2,r)*step(r,.9);}         // 충격 고리
  else if(k==5){ float g=n(q*.16+vS); a=smoothstep(.06,0.,abs(g-.33))*smoothstep(1.,.5,r)*1.3; }  // 땅 갈라짐
  else if(k==6){a=smoothstep(1.,.1,r)*.75;}
  else if(k==8){ float x=abs(q.y),w=1.-x*x; float d=abs(q.x)/max(w*.9,.001); a=smoothstep(1.,.0,d)*smoothstep(1.,.75,x); float core=smoothstep(.45,.0,d); o=vec4(mix(c.rgb,vec3(max(c.r,max(c.g,c.b))*1.1),core)*a*(1.+core*1.5),0.); return; }                                              // 발밑 그림자
  else {float y=fract(vS); a=smoothstep(1.,.96,r)*(smoothstep(.93,.97,r)*1.4+.28*step(r,y)+.05);} // 위험 표시
  o=vec4(c.rgb*a,c.a*a); }`;
// 띠: 검 궤적, 목도리, 사슬
export const RIB_V = `in vec4 aPos; in vec2 aUV; in vec4 aCol; uniform mat4 uVP; out vec2 u; out vec4 c; void main(){u=aUV;c=aCol;gl_Position=uVP*vec4(aPos.xyz,1.);}`;
export const RIB_F = `in vec2 u; in vec4 c; out vec4 o; uniform sampler2DArray uTex; uniform float uTime; void main(){ float x=clamp(u.x,0.,1.),y=u.y; if(c.a>=10.){ float a=c.a-10.,n=texture(uTex,vec3(x*.9-uTime*.75,y*.55+uTime*.05,4.)).r*.55+texture(uTex,vec3(x*2.1-uTime*1.5,y*1.2,4.)).r*.45; float e=smoothstep(1.02,.58,x+(n-.5)*.75),sp=pow(abs(y*2.-1.),5.); float b=(smoothstep(.30,.74,n)*.85+.12+sp*.55)*e; o=vec4(mix(c.rgb,c.rgb*vec3(.95,.42,.25),x)*b*a,b*a*.42); return; } if(c.a<0.){ float a=-c.a; o=vec4(c.rgb*a,a*.6); return; } float st=texture(uTex,vec3(x*.22+.1,y*1.7,11.)).r; float body=pow(x,1.15)*smoothstep(.02,.55,y)*smoothstep(1.02,.97,y); float streak=.45+1.1*smoothstep(.42,.72,st)*(1.-x*.3); float edge=smoothstep(.80,.93,y)*smoothstep(1.02,.98,y)*smoothstep(.05,.5,x); float hot=smoothstep(.82,1.,x)*smoothstep(.2,.9,y); vec3 col=c.rgb*body*streak*.85+mix(c.rgb,vec3(max(c.r,max(c.g,c.b))),.65)*(edge*1.5+hot*.5)*x; o=vec4(col*c.a,(body*.30+edge*.25)*c.a); }`;

export const POST_V = `out vec2 u; void main(){u=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(u*2.-1.,0.,1.);}`;
export const DOWN_F = `in vec2 u; out vec4 o; uniform sampler2D uT; uniform vec2 uPx; uniform float uK; vec3 s(float x,float y){return min(texture(uT,u+vec2(x,y)*uPx).rgb,vec3(40.));}
void main(){ vec3 c=(s(0.,0.)*4.+s(-1.,-1.)*2.+s(1.,-1.)*2.+s(-1.,1.)*2.+s(1.,1.)*2.+s(-2.,0.)+s(2.,0.)+s(0.,-2.)+s(0.,2.))/16.; if(uK>0.){float l=max(c.r,max(c.g,c.b)); c*=max(0.,l-uK)/max(l,.001); c/=1.+l*.06;} o=vec4(c,1.);}`;
export const UP_F = `in vec2 u; out vec4 o; uniform sampler2D uT; uniform vec2 uPx; uniform float uK; vec3 s(float x,float y){return texture(uT,u+vec2(x,y)*uPx).rgb;} void main(){o=vec4((s(0.,0.)*4.+(s(-1.,0.)+s(1.,0.)+s(0.,-1.)+s(0.,1.))*2.+s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.))/16.*uK,1.);}`;
export const FINAL_F = `in vec2 u; out vec4 o; uniform sampler2D uT,uB,uD; uniform vec2 uPx,uDof; uniform vec4 uFlash; uniform float uTime,uBloom,uAA,uHurt,uSlow,uRad,uSharp; uniform vec2 uSunS; uniform float uRays; uniform vec4 uGrade; uniform vec3 uTint;
vec3 tone(vec3 x){ x*=.72*uGrade.x; mat3 A=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=A*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(B*x,0.,1.);}
vec3 get(vec2 p){return texture(uT,p).rgb;}
float zd(vec2 p){ float d=texture(uD,p).r; return 100.8/(420.12-(d*2.-1.)*419.88); }
float coc(float z){ return clamp((abs(1./uDof.y-1./z)-.05)*uDof.x,0.,13.); }
// 초점: 황금각 나선으로 서른여섯 곳을 섞는다. 초점이 맞은 곳의 색이 번지지 않게 제 흐림만큼만 섞인다
vec3 blur(vec2 p){ float z=zd(p),c0=coc(z); vec3 s=get(p); float w=1.,n=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))*6.283; float R=c0; for(int i=0;i<6;i++){ float a=float(i)*1.0472+n; float zz=zd(p+vec2(cos(a),sin(a))*9.*uPx); if(zz<z)R=max(R,coc(zz)); } if(R<.6)return s; R=min(13.,R+1.2); /* 흐린 만큼만 넓게 본다 */ for(int i=0;i<36;i++){ float a=float(i)*2.39996+n,r=sqrt((float(i)+.5)/36.)*R; vec2 q=p+vec2(cos(a),sin(a))*r*uPx; float zz=zd(q),c1=coc(zz); if(zz>z)c1=min(c1,c0*1.3); float k=smoothstep(r-1.5,r+1.5,c1); s+=min(get(q),vec3(9.))*k; w+=k; } return s/w; }
float lm(vec3 c){return dot(sqrt(c/(1.+c)),vec3(.3,.59,.11));}
void main(){ vec2 p=u; vec2 d=p-.5; if(uSlow>0.)p-=d*dot(d,d)*.06*uSlow; vec3 c=uDof.x>0.?blur(p):get(p); float foc=uDof.x>0.?coc(zd(p)):0.; // 흐린 곳에는 원본을 다시 섞지 않는다
  if(uAA>0.&&foc<1.){ float a=lm(c),n=lm(get(p+vec2(0,-uPx.y))),s=lm(get(p+vec2(0,uPx.y))),w=lm(get(p+vec2(-uPx.x,0))),e=lm(get(p+vec2(uPx.x,0))),mx=max(a,max(max(n,s),max(w,e))),mn=min(a,min(min(n,s),min(w,e))); if(mx-mn>max(.03,mx*.1)){ vec2 g=vec2((n+s)-2.*a,(w+e)-2.*a); vec2 r=abs(n-s)>abs(w-e)?vec2(1.,(w-e)/max(abs(n-s),.001)*.0):vec2(0.,1.); vec2 q=abs(n+s-2.*a)>abs(w+e-2.*a)?vec2(0.,uPx.y*sign(abs(n-a)>abs(s-a)?-1.:1.)):vec2(uPx.x*sign(abs(w-a)>abs(e-a)?-1.:1.),0.); c=mix(c,get(p+q*.5),.75); } }
  if(uSharp>0.&&foc<1.){ vec3 b=get(p+vec2(uPx.x,0))+get(p-vec2(uPx.x,0))+get(p+vec2(0,uPx.y))+get(p-vec2(0,uPx.y)); c=max(vec3(0.),mix(c,c*2.-b*.25,uSharp)); }
  if(uRad>0.){ vec3 s=c; for(int i=1;i<6;i++)s+=get(p-d*float(i)*.018*uRad); c=s/6.; }
  if(uRays>0.){ vec2 v=(uSunS-p); float l=length(v); vec2 st=v/12.; float w=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); vec3 s=vec3(0.); float k=1.; for(int i=0;i<12;i++){vec2 q=p+st*(float(i)+w); vec3 t=texture(uB,q).rgb; s+=t*k; k*=.88;} c+=s/12.*uRays*exp(-l*1.8); }
  c+=texture(uB,p).rgb*uBloom; c=mix(c,uFlash.rgb*3.,uFlash.a);
  c=tone(c); float g=dot(c,vec3(.3,.59,.11)); c=mix(vec3(g),c,uGrade.y-.55*uSlow); c=mix(c,c*c*(3.-2.*c),uGrade.z); c*=mix(uTint,vec3(1.04,1.,.96),smoothstep(.0,.55,g));
  float vg=smoothstep(.95,.25,length(d*vec2(1.05,.95))); c*=mix(uGrade.w,1.,vg); c=mix(c,vec3(.5,.02,.0),uHurt*(1.-vg)*.85);
  c=pow(clamp(c,0.,1.),vec3(1./2.2)); o=vec4(c+(fract(sin(dot(gl_FragCoord.xy+fract(uTime)*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.012,1.); }`;
