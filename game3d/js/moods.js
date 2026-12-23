// 대사마다의 표정. 대사의 첫머리로 찾는다. [말하는 이의 표정, 듣는 렌의 표정]
export const FACE = { calm: [0, 0, 0], sad: [0, 0.9, 0], cry: [0.15, 1, 0], angry: [1, 0, 0], hard: [0.6, 0, 0], smile: [0, 0, 0.42], joy: [0, 0, 1], soft: [0, 0.4, 0.28], fear: [0.2, 0.75, 0], wry: [0.3, 0, 0.3] };
const L = `
렌! 일어나라|hard|sad
단장님… 성문은|fear
안에서 열어 줬다|angry|hard
왕께서 석상|hard|hard
총기사인가… 가까이|soft|sad
해가 죽어|sad|sad
이걸 가져가게|sad|sad
총이… 말을 했다|fear
…아껴 쓸게|soft
단장님. 총은 마지막|sad
…잘했다. 이제|smile|soft
같이 가요|sad
문은 누군가|soft|sad
총은 마지막에|smile|cry
조용하다. 새도|calm
오지 마! 난|fear|calm
…살았다. 고마|smile|calm
할아버지가 그랬|sad|soft
방금 총이|fear|smile
익숙해질|smile
여기예요. 종을|sad
와요! 사방|fear|hard
봐요, 마을|joy|smile
이거, 촌장님|smile|smile
…알겠어요. 기사님도|sad|sad
숲의 주인이|sad|hard
나도 갈래|hard|soft
거긴 지금|sad
그러니까 종을|smile|smile
총기사가 하나|hard|calm
다리 끝에는|hard
발로크의 하늘|hard|hard
전 기병, 앞|angry|hard
저기다. 하늘|angry|hard
…총기사. 아직|hard|hard
비켜. 북쪽|angry
(가면에 금이 갔다. 그 틈으로 보이|fear
…이안?|cry
(가면에 금이 갔다. 그 틈으로 눈|fear
…날 보고도|sad|calm
전함에서 포로|hard|calm
집이 어디|soft
후회할 거다|wry|soft
(이럴 때 누군|sad
저 하얀 산맥|smile|calm
아슈카. 해는|calm
그럼, 네가|fear
왜 이제야|sad
아는 용이야|fear
(불러야 할|cry
아슈카…|cry
넌 그때 내가|smile
들려요? 마을|joy|soft
쏘지 마시오|calm|calm
이안. 이제|sad
알아야 하나|hard
…거짓말쟁이|cry|cry
늦었어. 미안|cry
……|sad
사과꽃, 아직|soft|smile
이 검, 가져|soft|soft
아는 사람이|calm
왕은 진실|hard|hard
백만의 영혼|hard|angry
사람은 장작|angry
총기사가 할|wry|hard
아직이다… 밤|angry|hard
무서워?|soft
아슈카.|soft
왕도엔 종이|joy|smile
기억 하나로|smile|smile
이번엔 같이 가|smile|smile
응. 이번엔|smile
다른 방법을|cry
네가 남잖|smile
총이… 말을|calm
응. 시간은|smile
누군가는 다스|hard
……높다|fear
아마도?|fear
……없지|soft
이게 천|joy
약속, 지|joy
…갔군. 뒤도|smile
눈 오는 날 혼자|soft
자, 문은|hard
사람을 먼저 봤|soft
이제 마지막이|hard
금방이라고|smile
발자국이 눈|sad
손이 시|sad
……렌|cry
혹시, 길|fear
꼬마. 누|hard
…렌.|cry
온다고 했|cry
세상은 온|hard
그 얼굴은|hard
불 좀 빌릴|smile|calm
너한테서 빛|smile|calm
…방금 총이|fear|smile
난 렌이야|smile
♪ 음|smile|soft
그 노래, 어디|calm
할아버지요|smile|soft
우리 어머니|soft
예쁜 노래네|smile
기사님… 울|sad|cry
응? 아니|cry
근데 기사님은|smile|calm
동생이 있었|sad
있었던 것|sad
괜찮아요. 저도|soft|soft
죽은 줄|cry
왜, 아는|calm
북쪽은 춥|wry|calm
아슈카. 미안|cry
마을 사람들이|joy|smile
왕도의 종은|sad|calm
내일이면|soft
근데 기사님, 이름|calm|sad
마지막이니까|smile|smile`.trim().split('\n').map(s => s.split('|'));
export const moodOf = t => { let b = null; for (const q of L) if (t.startsWith(q[0]) && (!b || q[0].length > b[0].length)) b = q; return b; };
