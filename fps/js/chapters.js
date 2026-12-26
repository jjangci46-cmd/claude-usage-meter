// 이야기의 각본. 장마다 대목(parts)이 있고, 대목의 처음이 저장되는 자리다. 도구 t 는 tale.js 의 api 를 본다
import { C1 } from './ch1.js'; import { C2 } from './ch2.js'; import { C3 } from './ch3.js'; import { C4 } from './ch4.js'; import { C5 } from './ch5.js'; import { C6 } from './ch6.js'; import { C7 } from './ch7.js'; import { C8 } from './ch8.js'; import { C9 } from './ch9.js'; 
export const CHAPTERS = [C1, C2, C3, C4, C5, C6, C7, C8, C9];
['침투', '저격', '박격포', '돌입', '공중 지원', '드론', '헬기 기관총', '혼자', '마지막'].forEach((s, i) => (CHAPTERS[i].tag = s));
