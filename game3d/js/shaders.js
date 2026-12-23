// 셰이더. 세상 전체가 질감 묶음 하나(uTex)와 정점 색을 함께 쓴다.
const COMMON = `
const float PI=3.14159265;
uniform vec3 uCam,uSun,uSunCol; uniform float uTime;
uniform sampler2D uSky; uniform sampler2DArray uTex; uniform sampler2DShadow uSh0,uSh1; uniform mat4 uM0,uM1;
uniform vec4 uLP[6]; uniform vec4 uLC[6]; uniform vec3 uFog; uniform vec2 uShPx; uniform float uFx;
vec2 dir2uv(vec3 d){return vec2(atan(d.x,d.z)/(2.*PI)+.5, acos(clamp(d.y,-1.,1.))/PI);}
vec3 sky(vec3 d,float lod){vec3 c=textureLod(uSky,dir2uv(d),lod).rgb;return c*c*4.;}
float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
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
vec3 bump(vec3 N,vec3 P,vec2 uv,vec2 n){ vec3 px=dFdx(P),py=dFdy(P); vec2 a=dFdx(uv),b=dFdy(uv); vec3 q=cross(py,N),r=cross(N,px); vec3 T=q*a.x+r*b.x,B=q*a.y+r*b.y; float k=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-12)); return normalize(N+(T*n.x+B*n.y)*k); }
`;
const VFOOT = `gl_Position=uVP*vec4(P,1.); vP=P; `;
export const WORLD_V = `
in vec4 aPos,aNrm; in vec2 aUV; in vec4 aCol,aMat; uniform mat4 uVP; uniform vec4 uBox;
#ifdef SKIN
in uvec4 aJnt; in vec4 aWgt; uniform sampler2D uBones; uniform int uRow; flat out vec4 vX,vA0,vA1;
#endif
#ifdef INST
in vec4 iA,iB,iC; flat out vec4 vX,vA0,vA1;
#endif
#ifdef STATIC
in vec4 aLit; out vec3 vLit;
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
  P=p;N=n; vLit=aLit.rgb*aLit.rgb*(aLit.a*8.);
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
uniform float uWet;
void main(){
  vec3 N=normalize(vN); vec3 V=normalize(uCam-vP); if(dot(N,V)<0.&&!gl_FrontFacing)N=-N; vec4 t=texture(uTex,vec3(vUV,floor(vM.z*255.+.5)));
  Mat m; m.alb=vC*(t.r*t.r*3.2); m.rough=clamp(vM.x*(.55+t.a*.9),.08,1.); m.metal=vM.y; m.ao=vAO; vec2 nm=(t.gb-.5019)*2.;
#ifndef STATIC
  if(vX.w>0.){ float n=texture(uTex,vec3(vP.xz*.9+vP.y*.7,4.)).r+hash(floor(vP.xy*90.))*.15; if(n<vX.w*1.25)discard; if(n<vX.w*1.25+.07){o=vec4(vec3(5.,1.4,.25),1.);return;} }
#endif
  N=bump(N,vP,vUV,nm*1.15);
#ifdef STATIC
  vec3 amb=vLit; float wet=uWet*smoothstep(.75,.95,vN.y); m.rough=mix(m.rough,m.rough*.45,wet); m.alb*=1.-.25*wet;
#else
  vec3 amb=mix(vA1.rgb,vA0.rgb,N.y*.5+.5);
#endif
  float s=dot(N,uSun)>0.?shadow(vP,normalize(vN)):0.;
  vec3 c=shade(m,vP,N,V,amb,s);
#ifndef STATIC
  c+=m.alb*(1.-m.metal*.6)*max(0.,dot(N,normalize(V+vec3(0.,.55,0.))))*(.10+.55*vA0.rgb)*.62;
  float rim=pow(1.-max(dot(N,V),0.),3.); c+=rim*vA0.w*mix(vA0.rgb,uSunCol*.35,max(0.,dot(N,uSun)*.5+.5))*(.35+m.alb); c=mix(c,vX.rgb,rim*.0); c+=vX.rgb*(.25+rim*1.6);
#endif
  c+=vC*vM.w*(7.+2.*sin(uTime*7.+vP.x*3.+vP.z*2.)*vM.w);
  o=vec4(fog(c,vP),1.);
}`;
export const DEPTH_F = `out vec4 o; in vec3 vP; void main(){ }`;
export const SKY_V = `uniform mat4 uIVP; out vec3 vD; void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.); vec4 a=uIVP*vec4(p,1.,1.); vec4 b=uIVP*vec4(p,-1.,1.); vD=a.xyz/a.w-b.xyz/b.w; gl_Position=vec4(p,1.,1.);}`;
export const SKY_F = COMMON + `in vec3 vD; out vec4 o; void main(){vec3 d=normalize(vD); vec3 c=sky(vec3(d.x,max(d.y,-.12),d.z),0.); float s=dot(d,uSun); float a=acos(clamp(s,-1.,1.)); c+=uSunCol*(.16*exp(-a*7.)+1.1*exp(-abs(a-.115)*46.)*smoothstep(.105,.118,a)); o=vec4(c,1.);}`;

// 입자: 네모 한 장을 여러 번. iA 위치+크기, iB 색(이미 곱한 투명도), iC 늘림 방향+회전, iD 그림 번호·바닥 붙임
export const PART_V = `in vec4 iA,iB,iC,iD; uniform mat4 uVP; uniform vec3 uCam,uR,uU; out vec2 q; out vec4 vC; flat out float vK; out vec3 vP; out float vS;
void main(){ vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; q=c; vC=iB; vK=iD.x; vec3 P; float l=length(iC.xyz);
  if(iD.y>.5){ float s=sin(iC.w),k=cos(iC.w); vec2 r=vec2(c.x*k-c.y*s,c.x*s+c.y*k); P=iA.xyz+vec3(r.x,0.,r.y)*iA.w; }
  else if(l>.001){ vec3 d=iC.xyz/l; vec3 s=normalize(cross(d,uCam-iA.xyz)); P=iA.xyz+s*c.x*iA.w+d*(c.y*.5-.5)*l; }
  else { float s=sin(iC.w),k=cos(iC.w); vec2 r=vec2(c.x*k-c.y*s,c.x*s+c.y*k); P=iA.xyz+(uR*r.x+uU*r.y)*iA.w; }
  vP=P; vS=iD.z; gl_Position=uVP*vec4(P,1.); }`;
export const PART_F = `in vec2 q; in vec4 vC; flat in float vK; in vec3 vP; in float vS; out vec4 o; uniform float uTime; uniform sampler2DArray uTex;
float n(vec2 p){return texture(uTex,vec3(p,4.)).r;}
void main(){ float r=length(q),a; vec4 c=vC; int k=int(vK+.5);
  if(k==0)a=exp(-r*r*4.)*smoothstep(1.,.7,r);                                   // 부드러운 빛
  else if(k==1)a=smoothstep(1.,0.,abs(q.x))*smoothstep(-1.,.9,q.y)*smoothstep(1.,.92,q.y); // 불똥 꼬리
  else if(k==2){a=smoothstep(1.,.15,r)*smoothstep(.12,.62,n(q*.21+vS)*1.25-r*.28); }        // 연기
  else if(k==3){ float y=q.y*.5+.5; vec2 u=vec2(q.x*.24+vS,q.y*.2-uTime*.42+vS*3.); float w=n(u)*.65+n(u*2.1+.3)*.35; float f=1.-abs(q.x)*(1.05+y*1.35); f=f*(1.15-y)+w*.95-.78+(1.-y)*.12; a=smoothstep(0.,.42,f)*smoothstep(0.,.1,y); f*=smoothstep(0.,.22,y); a=smoothstep(0.,.42,f); vec3 h=mix(vec3(.62,.05,.004),vec3(1.,.34,.05),smoothstep(.05,.5,f)); h=mix(h,vec3(1.,.72,.26),smoothstep(.5,1.05,f)); o=vec4(h*c.rgb*a,a*c.a); return; } // 불꽃
  else if(k==4){a=smoothstep(.08,0.,abs(r-.88))+.05*smoothstep(1.,.2,r)*step(r,.9);}         // 충격 고리
  else if(k==5){ float g=n(q*.16+vS); a=smoothstep(.06,0.,abs(g-.33))*smoothstep(1.,.5,r)*1.3; }  // 땅 갈라짐
  else if(k==6){a=smoothstep(1.,.1,r)*.75;}                                              // 발밑 그림자
  else {float y=fract(vS); a=smoothstep(1.,.96,r)*(smoothstep(.93,.97,r)*1.4+.28*step(r,y)+.05);} // 위험 표시
  o=vec4(c.rgb*a,c.a*a); }`;
// 띠: 검 궤적, 목도리, 사슬
export const RIB_V = `in vec4 aPos; in vec2 aUV; in vec4 aCol; uniform mat4 uVP; out vec2 u; out vec4 c; void main(){u=aUV;c=aCol;gl_Position=uVP*vec4(aPos.xyz,1.);}`;
export const RIB_F = `in vec2 u; in vec4 c; out vec4 o; uniform sampler2DArray uTex; uniform float uTime; void main(){ float w=texture(uTex,vec3(u*vec2(.7,.25),4.)).r; float e=smoothstep(0.,.25,u.y)*smoothstep(1.02,.8,u.y); float a=pow(u.x,1.6)*mix(.35,1.,smoothstep(.55,.98,u.y))*(e*.9+.1)*(.55+w*.8); o=vec4(c.rgb*a*c.a,a*c.a*.25); }`;

export const POST_V = `out vec2 u; void main(){u=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(u*2.-1.,0.,1.);}`;
export const DOWN_F = `in vec2 u; out vec4 o; uniform sampler2D uT; uniform vec2 uPx; uniform float uK; vec3 s(float x,float y){return min(texture(uT,u+vec2(x,y)*uPx).rgb,vec3(40.));}
void main(){ vec3 c=(s(0.,0.)*4.+s(-1.,-1.)*2.+s(1.,-1.)*2.+s(-1.,1.)*2.+s(1.,1.)*2.+s(-2.,0.)+s(2.,0.)+s(0.,-2.)+s(0.,2.))/16.; if(uK>0.){float l=max(c.r,max(c.g,c.b)); c*=max(0.,l-uK)/max(l,.001); c/=1.+l*.06;} o=vec4(c,1.);}`;
export const UP_F = `in vec2 u; out vec4 o; uniform sampler2D uT; uniform vec2 uPx; uniform float uK; vec3 s(float x,float y){return texture(uT,u+vec2(x,y)*uPx).rgb;} void main(){o=vec4((s(0.,0.)*4.+(s(-1.,0.)+s(1.,0.)+s(0.,-1.)+s(0.,1.))*2.+s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.))/16.*uK,1.);}`;
export const FINAL_F = `in vec2 u; out vec4 o; uniform sampler2D uT,uB; uniform vec2 uPx; uniform vec4 uFlash; uniform float uTime,uBloom,uAA,uHurt,uSlow,uRad,uSharp; uniform vec2 uSunS; uniform float uRays;
vec3 tone(vec3 x){ x*=.72; mat3 A=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=A*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(B*x,0.,1.);}
vec3 get(vec2 p){return texture(uT,p).rgb;}
float lm(vec3 c){return dot(sqrt(c/(1.+c)),vec3(.3,.59,.11));}
void main(){ vec2 p=u; vec2 d=p-.5; if(uSlow>0.)p-=d*dot(d,d)*.06*uSlow; vec3 c=get(p);
  if(uAA>0.){ float a=lm(c),n=lm(get(p+vec2(0,-uPx.y))),s=lm(get(p+vec2(0,uPx.y))),w=lm(get(p+vec2(-uPx.x,0))),e=lm(get(p+vec2(uPx.x,0))),mx=max(a,max(max(n,s),max(w,e))),mn=min(a,min(min(n,s),min(w,e))); if(mx-mn>max(.03,mx*.1)){ vec2 g=vec2((n+s)-2.*a,(w+e)-2.*a); vec2 r=abs(n-s)>abs(w-e)?vec2(1.,(w-e)/max(abs(n-s),.001)*.0):vec2(0.,1.); vec2 q=abs(n+s-2.*a)>abs(w+e-2.*a)?vec2(0.,uPx.y*sign(abs(n-a)>abs(s-a)?-1.:1.)):vec2(uPx.x*sign(abs(w-a)>abs(e-a)?-1.:1.),0.); c=mix(c,get(p+q*.5),.75); } }
  if(uSharp>0.){ vec3 b=get(p+vec2(uPx.x,0))+get(p-vec2(uPx.x,0))+get(p+vec2(0,uPx.y))+get(p-vec2(0,uPx.y)); c=max(vec3(0.),mix(c,c*2.-b*.25,uSharp)); }
  if(uRad>0.){ vec3 s=c; for(int i=1;i<6;i++)s+=get(p-d*float(i)*.018*uRad); c=s/6.; }
  if(uRays>0.){ vec2 v=(uSunS-p); float l=length(v); vec2 st=v/12.; float w=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); vec3 s=vec3(0.); float k=1.; for(int i=0;i<12;i++){vec2 q=p+st*(float(i)+w); vec3 t=texture(uB,q).rgb; s+=t*k; k*=.88;} c+=s/12.*uRays*exp(-l*1.8); }
  c+=texture(uB,p).rgb*uBloom; c=mix(c,uFlash.rgb*3.,uFlash.a);
  c=tone(c); float g=dot(c,vec3(.3,.59,.11)); c=mix(vec3(g),c,1.1-.55*uSlow); c=mix(c,c*c*(3.-2.*c),.22); c*=mix(vec3(.80,.93,1.26),vec3(1.05,1.,.94),smoothstep(.0,.55,g));
  float vg=smoothstep(.95,.25,length(d*vec2(1.05,.95))); c*=mix(.52,1.,vg); c=mix(c,vec3(.5,.02,.0),uHurt*(1.-vg)*.85);
  c=pow(clamp(c,0.,1.),vec3(1./2.2)); o=vec4(c+(fract(sin(dot(gl_FragCoord.xy+fract(uTime)*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.012,1.); }`;
