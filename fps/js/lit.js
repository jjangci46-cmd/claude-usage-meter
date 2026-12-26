// 손과 총은 세상과 따로 그리므로, 서 있는 자리의 빛을 넘겨받아야 같은 곳에 있는 것처럼 보인다
import * as T from 'three';
export const LIT = { uAC: { value: Array.from({ length: 6 }, () => new T.Color(0.3, 0.3, 0.3)) }, uG2W: { value: new T.Matrix3() }, uOn: { value: 0 }, uRef: { value: 0.30 }, uGain: { value: 1.6 }, uNight: { value: 0 }, uEx: { value: 1 } };
// 손가락과 손바닥을 굵은 선분으로 본 자리(총 좌표). 총이 손에 닿은 곳에 그늘을 진다. 왼손 0~10, 오른손 11~21
export const HAND = { uHa: { value: Array.from({ length: 22 }, () => new T.Vector4(0, 99, 0, 0.01)) }, uHb: { value: Array.from({ length: 22 }, () => new T.Vector4(0, 99, 1, 0)) } };
// 거친 면(천, 콘크리트, 무광 플라스틱)은 비스듬히 보아도 거울이 되지 않는다. 그대로 두면 모서리마다 하늘이 비쳐 흰 점으로 반짝인다. 눈을 등진 법선은 눈 쪽으로 살짝 세운다
T.ShaderChunk.lights_physical_fragment = '{ vec3 vd = normalize(vViewPosition); normal = normalize(normal + vd * max(0., .07 - dot(normal, vd))); }\n' + T.ShaderChunk.lights_physical_fragment + '\nmaterial.specularF90 *= mix(1., .22, smoothstep(.28, .82, roughnessFactor) * (1. - metalnessFactor * .8));';
const CH = T.ShaderChunk, rep = (s, a, b) => { if (!s.includes(a)) throw Error('셰이더에서 못 찾음: ' + a.slice(0, 60)); return s.replace(a, b); };
const MAPS = rep(rep(CH.lights_fragment_maps, 'irradiance += getIBLIrradiance( geometryNormal );', 'vec3 aIrr = acubeG(uG2W * geometryNormal) * uGain; irradiance += mix(getIBLIrradiance( geometryNormal ), aIrr, uOn);'), 'radiance += iblRadiance;', 'radiance += iblRadiance * mix(1., clamp(dot(aIrr, vec3(.3, .6, .1)) / uRef, .04, 2.5), uOn);');
const ENV = rep(CH.envmap_physical_pars_fragment, 'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );\n\t\t\tvec4', 'reflectVec = mix( transformDirectionByInverseViewMatrix( reflectVec, viewMatrix ), uG2W * reflectVec, uOn );\n\t\t\tvec4');
const PARS = 'uniform vec3 uAC[6]; uniform mat3 uG2W; uniform float uOn, uRef, uGain;\nvec3 acubeG(vec3 n){ vec3 s = n * n; return s.x * (n.x < 0. ? uAC[1] : uAC[0]) + s.y * (n.y < 0. ? uAC[3] : uAC[2]) + s.z * (n.z < 0. ? uAC[5] : uAC[4]); }\n';
export function lit(s) { for (const k of ['uAC', 'uG2W', 'uOn', 'uRef', 'uGain']) s.uniforms[k] = LIT[k]; s.fragmentShader = rep(rep(rep(s.fragmentShader, '#include <common>', PARS + '#include <common>'), '#include <envmap_physical_pars_fragment>', ENV), '#include <lights_fragment_maps>', MAPS); }
export const plain = m => { m.onBeforeCompile = lit; return m; };
