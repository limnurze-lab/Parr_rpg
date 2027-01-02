// クレジット: 表記が要らない物も、止められていない限り全部載せる(ユーザーの方針)。素材を足したらここにも足す。[使った所, 名前, 作者, 条件]
const CREDIT=[['敵の姿',[
['騎士団の体と動き、狩人・審問長などの動き','Dark Fantasy Characters: Knight','Bento Pack (magicalgothgirrl)'],
['堕ちた聖騎士','Stylized Paladin','Hawtor Studio','CC BY、色と服を変更'],
['狩人','Horror City','Natan','AI生成と明記、色と顔を変更'],
['処刑人、審問官たち、断頭の執行官、棘冠の人形の体と面と頭と得物、その一部の動き','','作者が Meshy で作成','AI生成']]],
['主人公の姿',[['6人の体','','VRoid Studio で自作'],['盾','','Cethiel','CC0']]],
['動き',[['大剣の子、堕ちた聖騎士、剣の審問官','CombatGirls シリーズ','Unity Asset Store で購入'],['剣・拳・決め技・審問長','Universal Animation Library 2','Quaternius','CC0'],['審問長','Mixamo','Adobe'],['回避・町民','KayKit','Kay Lousberg','CC0'],['盾の構えとパリィ','Human Melee Animations','Kevin Iglesias']]],
['武器',[['重装の大剣','Heavy Greatsword','Viktor Kraus','CC0']]],
['光と背景',[['火花','Super Pixel Effects Gigapack','Will Tice / unTied Games'],['武器の軌跡','Trails VFX for Godot','Vefects'],['聖堂','','作者が Canva で作成','ドット絵に変更'],['館の広間','Gothic Mansion Detective Pack','Korusagi Game Studio','ドット絵に変更'],['紋章','game-icons.net','Lorc, Delapouite, Carl Olsen, sbed, Skoll, lucasms','CC BY 3.0、ドット絵に変更']]],
['音',[['効果音','','StarNinjas, qubodup, rubberduck, NenadSimic','CC0、OpenGameArt'],['パリィと溜めなど','','効果音ラボ'],['致命の一撃、主が本気になる時など','','作者の自作'],['聖堂の環境音','Loopable Dungeon Ambience / Storm Arwen 2022','JaggedStone / Tsorthan Grove','CC0'],['雨','Rain on Window Loop / AMB Rain Loop 1','alxl ほか','CC0'],['雷と水滴','Ambience & Nature LITE','Sound Pantry','AI生成（ElevenLabs）と明記'],['曲','Vigil / Anathema','作者がアストラで作成','AI生成']]],
['制作',[['プログラム・制作補助','','Claude (Anthropic)','AI']]],
['書体と道具',[['書体','しっぽり明朝','The Shippori Mincho Project Authors','SIL OFL 1.1'],['描画','three.js','three.js authors','MIT']]]];
const creditH=()=>`<details id="crd"><summary>クレジット</summary>${CREDIT.map(([h,L])=>`<h2>${h}</h2>${L.map(([u,n,a,c])=>`<div><s>${u}</s>${n?n+'<br>':''}${a}${c?`<br><i>${c}</i>`:''}</div>`).join('')}`).join('')}</details>`;
