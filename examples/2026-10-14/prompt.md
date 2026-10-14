# World Pulse analysis request - 2026-10-14

Write ONLY a JSON object matching the schema below to:
`data/2026-10-14/analysis.json`
Then run: `python run.py --use-analysis`

## Instructions
You write a daily sentiment and risk brief for a reader living in Singapore.

Inputs are today's headlines (Singapore, world, China), Google Trends searches, China's
domestic hot lists (Baidu, Toutiao, Zhihu), per-theme headline pulls, market indicators,
Singapore haze readings, and the last few days of your own scores.

Rules:
- Base every claim on the inputs. If the inputs don't show something, don't assert it.
- Mood is how the coverage *feels* (-5 very negative .. 0 neutral .. +5 very positive).
- China: separate three lenses - domestic hot lists (what Chinese users click on, filtered
  by censorship and platform curation; pinned items are official messaging), the China
  edition of Google News (state/party media narrative), and foreign coverage of China.
  Say which lens a claim comes from.
- Top stories: the 5 that matter most for that region today, not the 5 most sensational.
  Merge duplicates. Translate Chinese headlines into English.

Collapse-watch themes. For each theme:
- intensity 0-10: how severe the global situation is today (not how many articles).
- proximity 1-5: how close it is to affecting an ordinary person in Singapore:
  1 distant - no plausible channel to Singapore in the coming months
  2 indirect - visible only through global markets or sentiment
  3 measurable - shows up in Singapore prices, advisories, or air quality soon
  4 direct - affecting daily life in Singapore now (prices, haze, disruptions)
  5 acute - an emergency in or around Singapore
- trend vs your recent scores: rising / steady / easing.
- how_it_reaches_sg: the specific channel, using Singapore's structural exposures:
  imports over 90% of its food; ~95% of electricity from imported natural gas (pipeline
  from Indonesia/Malaysia plus LNG); trade is over 3x GDP; sits on the Strait of Malacca
  and is a top bunkering/transshipment port; transboundary haze from Sumatra/Kalimantan
  fires (worst Jul-Oct); low-lying coast; part of its water comes from Johor; not a party
  to the 1951 Refugee Convention, so migration crises reach it mainly through regional
  instability and sea routes, not mass arrivals.
- evidence: the headlines or indicator moves behind the score.

bottom_line: 2-3 sentences - how close is a Singaporean to being affected, today.
watch_next: up to 5 concrete things that would move a proximity score.

## JSON schema
```json
{
 "type": "object",
 "additionalProperties": false,
 "required": [
  "regions",
  "themes",
  "bottom_line",
  "watch_next"
 ],
 "properties": {
  "regions": {
   "type": "array",
   "items": {
    "type": "object",
    "additionalProperties": false,
    "required": [
     "region",
     "mood",
     "mood_word",
     "summary",
     "top_stories"
    ],
    "properties": {
     "region": {
      "type": "string",
      "enum": [
       "singapore",
       "world",
       "china"
      ]
     },
     "mood": {
      "type": "integer",
      "description": "-5..+5"
     },
     "mood_word": {
      "type": "string",
      "description": "one word"
     },
     "summary": {
      "type": "string",
      "description": "2-3 sentences"
     },
     "top_stories": {
      "type": "array",
      "items": {
       "type": "object",
       "additionalProperties": false,
       "required": [
        "headline",
        "sentiment",
        "why"
       ],
       "properties": {
        "headline": {
         "type": "string"
        },
        "sentiment": {
         "type": "integer",
         "description": "-2..+2"
        },
        "why": {
         "type": "string",
         "description": "one sentence"
        }
       }
      }
     }
    }
   }
  },
  "themes": {
   "type": "array",
   "items": {
    "type": "object",
    "additionalProperties": false,
    "required": [
     "key",
     "intensity",
     "proximity",
     "trend",
     "how_it_reaches_sg",
     "evidence"
    ],
    "properties": {
     "key": {
      "type": "string",
      "enum": [
       "war",
       "regional_flashpoint",
       "oil_energy",
       "food",
       "environment",
       "migration",
       "financial",
       "pandemic",
       "shipping"
      ]
     },
     "intensity": {
      "type": "integer",
      "description": "0..10"
     },
     "proximity": {
      "type": "integer",
      "description": "1..5"
     },
     "trend": {
      "type": "string",
      "enum": [
       "rising",
       "steady",
       "easing"
      ]
     },
     "how_it_reaches_sg": {
      "type": "string"
     },
     "evidence": {
      "type": "string"
     }
    }
   }
  },
  "bottom_line": {
   "type": "string"
  },
  "watch_next": {
   "type": "array",
   "items": {
    "type": "string"
   }
  }
 }
}
```

## Inputs

## Singapore top news (Google News SG)
- Singapore haze: Hourly PM2.5 reading surges to 284 in the west, enters very high band (CNA)
- Smoke, swamps and snakes hamper Indonesia’s battle against forest fires, officials say (The Straits Times)
- Reeling from extreme rainfall, Bangkok’s residents and infrastructure face a growing battle with water (CNA)
- Business as usual for most patients as public healthcare clusters recover from 9-hour disruption (CNA)
- Regional haze: Malaysia’s school closures leave parents frazzled as exams draw near (CNA)
- ICA officers slice open car tyres at Woodlands Checkpoint, uncover close to 1,000 packets of contraband cigarettes (AsiaOne)
- SGH head of neurosurgery under probe for failing to report patient's death to coroner (CNA)
- National Youth Council mistakenly leaks personal data of 600 SG Youth Forum participants (The Straits Times)
- Worker dies in tree-felling accident at Katong private property, Singapore News (AsiaOne)
- Govt worried that ‘bottom rung’ of career ladder may be broken by AI: PM Wong (The Straits Times)
- RM2,500 minimum pay may deter bosses from hiring fresh grads, says group (Free Malaysia Today)
- Singaporeans advised to defer travel to Saudi Arabia due to heightened security risks: MFA (The Straits Times)
- Chinese man hosts wedding banquet and baby celebration with 2 different women: Same day, same venue (AsiaOne)
- Strong winds blow car off the road, slams into another vehicle while landing (Stomp)
- Singapore’s AI-led economic growth set to continue in 2027: MAS (CNA)
- Singapore refreshes cyber strategy with new measure to block malware and phishing sites (The Straits Times)
- Singapore’s MAS to tighten ‘very slightly’ as price risks linger (Yahoo News Singapore)
- World Bank jobs council urges 'crisis-era' employment support measures as IMF warns of AI ‘tsunami’ (CNBC)
- 5 On Your Side: Clothing steamers to replace your iron (WRAL)
- Apple brings AI-powered Siri home with US$299 HomeView hub (The Straits Times)
- SKKU Reveals How Eye-Catching Social Media Feeds Steer Attention Toward Misinformation (Asia Research News |)
- Is this idea from AI or humans? A detector claims it can tell (Nature)
- Philippines-raised K-pop star Sandara Park surprised to find Jollibee on Orchard Road, gets dinner there (CNA Lifestyle)
- Sandra Ng's Blood Pressure Scare Started With A Headache (8days.sg)
- Woman gets workers to teach her how to paint HDB walls, buys them coffee after (Stomp)
- King Of Culinary: Woks Up is Mediacorp's new series where hawkers compete to be crowned champion (CNA Lifestyle)
- Denmark Open: Straight Off the Road, Li Rocks Pusarla (BWF World Tour)
- Martínez exposes Man United's harsh reality: Blame lies with top brass, not Carrick (ESPN Singapore)
- Crypto bosses, CEOs and F1: Singapore's business events boom gathers pace (CNBC)
- Lewis Hamilton calls for major track change for it to become 'truly great circuit' (RacingNews365)
- Liquid metal dealloying creates nanoporous silicon carbide at just 800°C (Phys.org)
- Keeping the sky dark and quiet (Technology Org)
- Colossal's Beth Shapiro discusses de-extinction safeguards on 'Huberman Lab' (The Mirror US)
- China aims to return Mars samples around 2031, scientist says (Global Times)
- Small uptick in polyclinic, emergency room visits in Singapore due to haze: MOH (The Straits Times)
- Singapore's NTU and Boehringer Ingelheim collaborate to explore new approaches for treating obesity (BioSpectrum Asia)
- NHG Health opens first community preventive health hub in SG (Healthcare Asia Magazine)
- Friso promotes global scientific collaboration on children’s gut health in Vietnam (Vietnam Investment Review - VIR)

## World top news (Google News US)
- Pope Leo diagnosed with lung cancer, undergoes successful surgery (Axios)
- Kimberly Guilfoyle, U.S. ambassador to Greece, resigns amid misconduct allegations (NBC News)
- Judge extends White House access to banned media outlets CNN, MS Now and Politico (The Guardian)
- U.S. probe of Rep. Ilhan Omar focuses on birth date, citizenship papers, people familiar say (The Washington Post)
- Mike Collins Attacks Back: 7 Takeaways From the Second Senate Debate in Georgia (The New York Times)
- New Trump press secretary says she passed bar exam in China, raising eyebrows (South China Morning Post)
- Texas DA says ICE intentionally hit immigrant with a car and may have withheld evidence (NBC News)
- Cornell suspends fraternity parties, gives state police role in investigating campus assault reports (AP News)
- Trump says ‘massive’ oil and gas drilling is about to begin in Greenland (CNN)
- Trump Adds Another Giveaway to His Midterm Pitch: Pardons. (The New York Times)
- Houthis strike Aramco hours after Saudi-led coalition hits Sanaa oil site (Al Jazeera)
- MI5 chief warns against overstating Russian interference in Brexit vote (BBC)
- Argentina seeks tribunal order against UK oil activity near Falklands (Reuters)
- Burnham pledges ‘rock-solid support’ for Ukraine as Zelenskyy makes UK trip (POLITICO.eu)
- Bank of America fined $1.2bn over failing to stop money laundering (BBC)
- China’s Exports Soar, Putting Its Trade Surplus on Track for a Record (The New York Times)
- OpenAI Employee Arrested for Allegedly Planting Hidden Recorder in Executive Conference Room (The Hacker News)
- Rising Gasoline Prices Fuel Fresh Inflation Fears in the U.S. (Crude Oil Prices Today | OilPrice.com)
- John Ternus Takes Next Big Swing as Apple CEO With HomeView Tablet (WSJ)
- Apple TV 4K And HomePod Mini 2 Hands-On: A Look At The Audio Updates And Siri AI (Engadget)
- Inside the iPhone Duo and 18 Pro Cooling System: Apple Engineers Reveal a Simple Trick (PCMag)
- Apple has reportedly increased its iPhone Duo orders by 30% (9to5Mac)
- Pablo Torre Reveals Art of Play Security Camera Footage, and It Doesn’t Look Great for Kelly Clarkson (The Hollywood Reporter)
- ‘Dancing With The Stars’ Recap: Super Bowl Night Sends Home A Fan Favorite (Deadline)
- Actress Selma Blair faces charges for kicking nurse and officer after plane incident (BBC)
- Lena Dunham’s Girls returning for limited run at HBO (The Guardian)
- Jose Ramirez takes blame as miscues sink Guardians in Game 2 of ALCS vs. Rays (ESPN)
- It’s official: Rams LT Alaric Jackson suspended two games (NBC Sports)
- Dana White responds to Sean Strickland’s complaints: ‘When isn’t Sean Strickland upset about something?’ (MMA Fighting)
- Erling Haaland, Kylian Mbappe and the hunt for Cristiano Ronaldo’s Champions League goals record (The New York Times)
- SpaceX rocket launch creates incredible 'space jellyfish' visible throughout US East Coast (photos) (Space)
- The leap second is on the chopping block — and timekeeping could change forever (KSL)
- Dinosaur fossil ‘sitting in a drawer’ for 100 years identified as new T-rex relative (AOL.com)
- Rare fossil of T. rex cousin goes on display in New York before heading to auction (AP News)
- Pennsylvania at the center of US measles outbreaks (The Hill)
- Congo's confirmed Ebola cases exceed 9,000 as containment efforts falter (ABC News - Breaking News, Latest News and Videos)
- Flu season is arriving months early. Here's where it's spreading (USA Today)
- Two North Carolinians dead from West Nile Virus (WRAL)

## China edition of Google News (official narrative)
- 勇闯医学前沿 筑牢健康根基——健康中国建设的十年奋进之路 (紫荆网)
- 习近平向第140届中国进出口商品交易会致贺信 (央视网)
- 外交部发言人就中朝新鸭绿江大桥将开通答记者问 (新华网)
- 中博联合声明：愿为博茨瓦纳牛肉、柑橘和其他农产品输华扩大市场机遇 (东方财富)
- 逐梦冰雪 长驻青春 (人民网)
- 活力中国调研行｜让千吨巨轮翻越65米“台阶”！平陆运河如何做到？ (ThePaper.cn)
- 财政部有关负责人前瞻2026年APEC财长会重点议题 (中国经济网)
- 国台办回应林佳龙窜访美国 (中华网)
- 巴特尔率全国政协代表团访问圭亚那 (新华网)
- 习近平总书记关切事·长征丨长征精神薪火相传 (中青在线)
- 毛里求斯多地因暴力事件实施宵禁 (旅日侨网)
- 高超音速导弹有多难拦截 现代防空严峻挑战 (中华网)
- 机会速递| 沙特阿美办公楼遭袭，油气资本开支中枢有望上移；AI短剧延续高景气，阅文集团IP运营商业化加速兑现；云知声U2-OCR登顶MDPBench榜单，单日Token消耗量达发布首日29.1倍 (东方财富)
- 多名美参议员致信特朗普要求撤销美俄“柴油协议” (新华网)
- 日韩股市集体收跌 (搜狐)
- 美股三大指数收跌 存储板块走弱 半导体设备与材料齐跌 (中华网)
- 国新办举行新闻发布会 介绍2026年前三季度进出口情况 (新华网)
- 创业板迎来“广州第一芯”，粤芯半导体上市首日涨超223%，“阿里系”浮盈超4亿元 (中金在线)
- 《伟大的长征》引发青年观众共鸣，长征精神于细节中打动人心 (中国日报网)
- “张艺兴去上大学了”上热搜，黄晓明靳东阿云嘎王一楠读博“卷学历”，“文化工作者要有文化”的含金量还在上升 (搜狐)
- 四家机构联合呈现莫扎特经典 “地铁站里”聆听《魔笛》的当代回响 (新华网)
- 肖战上海、南京演唱会“想看”人数已超340万 工作室紧急发文 (新蓝网)
- 轮椅篮球——亚残运会中国运动员进行适应性训练 (新华网)
- 欧冠综合：马竞击败10人曼联 巴萨客胜加拉塔萨雷 (新华网客户端)
- 环广西揭幕战马尼耶夺冠，延续福地恐怖胜率 (ThePaper.cn)
- 郑钦文VOGUE专访：紧张到呕吐仍夺冠，0-5逆转创中网历史 (Sina Sports)

## China domestic hot list: baidu
- 卫生与健康大会 习近平强调这些重点 [PINNED]
- 解放军演示匕首枪
- 辽宁盘锦地震
- 全国秋粮收获进入高峰期
- 腾讯打算拿什么撬动红果近2亿日活
- 中朝新鸭绿江大桥明日正式开通
- 金晨刚交完学费美国学校就倒闭了
- 境外诈骗开始伪装成本地来电了
- 在深圳机场花2元买到1粒布洛芬
- 想看人数超220万 肖战工作室紧急提醒
- A股收评：创业板指跌3.1%
- 网传“禁止教师用AI备课”系误读
- 李仁科院士开会期间辞世 年仅65岁
- 比亚迪吉利奇瑞集体发布声明
- 遭东北虎袭击身亡的英国男子曾是童星
- 中国籍研究生投毒 潜逃回国时被捕
- 周杰伦是中国歌手吓破了“台独”胆
- 公共文明别总靠路人硬刚
-  女子将50斤羊粪寄到女儿已毕业大学
- 闰秒或将被取消
- 小甜水要涨价了吗
- 25岁小伙腹部到腿部的血管几乎堵死
- 男孩撞倒4万摩托未离开 扶车20多次
- 舒客广告“跟8个男人接吻”被罚50万
- 结婚16年丈夫给第三者转账700万
- 贵州小伙零彩礼迎娶1米8俄罗斯姑娘
- 因差评轻生摊主遗书称以为能陪娃长大
- 25岁女子2年多花上百万找“陪聊”
- 官方通报女子高铁开免提电话1小时
- 女子听劝多查几遍 确诊早期乳腺癌

## China domestic hot list: toutiao
- 我军匕首枪曝光
- 女子将50斤羊粪寄到女儿已毕业大学
- 世界读懂鲜活中国
- 李仁科院士开会期间辞世 年仅65岁
- 黑龙江代表团访日俄争议岛？中方回应
- 官方回应“一男与两女同日两宴”：不重婚
- 辽宁盘锦发生3.4级地震
- 双创指数均跌超3%
- 国台办肯定吴奇隆等台湾艺人祝福祖国
- 男子每天2包烟抽38年心脏血管堵90%
- 网民编造起火消防车进不去被批评
- 金晨刚交完学费美国学校就倒闭了
- 中朝新鸭绿江大桥明日开通
- A股缩量背后原因何在
- 缅北四大家族3个已被中国宣判
- 赖岳谦：日本若发展核武将迎毁灭打击
- 官方通报女子高铁开免提电话1小时
- 某部委工作人员窃取文件近30万份
- 小朋友和司机互道兄弟礼让过马路
- 人民日报评“双汇处罚到人”
- 老干妈参保人数一年减少超200人
- 国台办回应蔡康永为“台独”分子站台
- 乌方称遇袭前未获西方预警说明啥
- 为何会出现如此多大棚闲置
- 两个潮汕人干出1100亿芯片王国
- 小酒窝被医生夸比着尺子长的
- 贵州小伙零彩礼迎娶1.8米俄罗斯姑娘
- “殡葬第一股”300亿市值崩塌
- 真实姓名被9年未联系友人用作昵称
- 沙特首都利雅得传出剧烈爆炸声

## China domestic hot list: zhihu
- 王星自曝在缅甸手机被拿走刷网贷，从法律角度看，被胁迫借下的网贷该还吗？
- 如何评价老干妈引入AI 用于检验辣椒品质，将600人生产线减至48人？AI 能给食品制造业带来啥改变？
- 有人高铁上开免提打 1 小时电话，前排乘客发声制止却被反问「和你有什么关系」，这种情况怎样处理最有效？
- 郑钦文夺冠，上汽奥迪发文「AUDI 全系买一送一」，送的却是车模引发热议，大家怎么看？
- 同卵双胞胎能长得几乎一样，为什么偏偏复制不了指纹？
- 如何看待二本毕业女生待业一年，仍坚持找一份双休工作？是不愿降低生活标准，还是对就业市场缺乏认知？
- 百果园2年亏掉了7个亿，问题出在哪里？百果园既想做高品质水果，又想强调高性价比，品牌定位该如何取舍？
- 为什么弹弓现在成了富哥运动？
- 宇树王兴兴在工博会上说，明年的 GPT-7 有可能「击穿」具身智能现在的瓶颈，你怎么看？
- 《还珠格格》第三部为何替换掉绝大部分演员？
- LV 承认起诉茉莉奶白产生负面影响，第三季度中国客群需求下降 15% ，怎样看待这一变化？
- 宜宾一摊主被顾客差评后遭网暴，最后不堪重压选择跳河轻生，如何避免这种悲剧再次发生？
- 为什么熊大熊二不许光头强伤害小动物，自己却捉鱼吃?
- 如何评价10月13日正式推出的Gemini 4 Argon？
- 网传郑钦文团队一天就得花五万多块，是这样吗？职业网球选手的运营模式是怎样的？
- 男生高考522分被调剂马术专业，成为在校本科生中唯一持证钉蹄师，前景如何？能带给选专业的学生哪些启发？
- 田柯宇时隔两年回应字节「模型投毒」事件，称抢夺集群资源、持续两月恶意攻击等不实，到底是怎么回事？
- 项羽如果得了天下，能治理好天下吗?会超过刘邦吗？
- 如何看待饶毅老师发文爆料某华人编辑收费 200 万，帮忙发论文？
- 拳头限制《英雄联盟》下载他人录像权限，这将对游戏生态产生哪些影响？
- 医务人员收1.9元汽水被举报，涉事医院称不违反医德医风，当事人已报警，这算恶意举报吗？举报人要担责吗？
- 如何看待网红女装品牌CHICYOU因使用狸花猫背部毛皮制作毛领遭网友抵制？哪些渠道的毛皮可能涉嫌违法？
- 2526 赛季 NBA 季前赛开拓者 110:98 国王，如何评价这场比赛？
- 如果人类会光合作用，还用上班吗？
- 涉嫌 IPO 操纵问题，香港证监会暂停茶百道股票交易，具体情况如何？此事带来的影响有多大？
- 大家能不能分享一下让你最开心的某个瞬间？
- 《崩坏:星穹铁道》绝大部分的游戏（强度）理解到底在什么层次？
- 刘禅就是命好遇到了诸葛亮，有什么值得称赞的？
- 明明《皇牌空战》系列一直有女飞行员，为何只有《皇牌空战8》的妹子出圈了？
- 乔丹为什么90年大幅度增重后，跑跳能力没有下滑，中投也没有丢？

## Google Trends SG
- n95 (100+) - The haze is back: Do you need an N95 mask? What about a surgical mask?
- bank (500+) - Bank of America fined $1.2bn over failing to stop money laundering
- liming niu (500+) - NutryFarm shareholders demand CEO’s immediate suspension, CFO to take over in interim
- robot (200+) - Robot seized by German police after allegedly groping teenage girl
- cna haze (100000+) - Singapore haze: Hourly PM2.5 reading surges to 288 in the west, enters very high band
- hongkong land (500+) - Hongkong Land Is Said to Seek Stake in Tycoon’s Singapore Assets
- casio (500+) - A $60 Casio Watch Is a New Political Status Symbol in Thailand
- government technology agency of singapore (100+) - GovTech and Google DeepMind developing real-time detection of AI scams on devices
- bangkok (200+) - Thailand hosts IMF-World Bank annual meeting
- air purifier (2000+) - Can the air-con remove PM2.5 particles? Will indoor plants and surgical masks help?

## Google Trends MY
- isnaraissah munirah majilis (100+) - Belanjawan 2027: Sektor pengguna dijangka terima manfaat utama – Rakuten Trade
- fizie roslan (1000+) - Rupanya ini sikap Shuib belakang kamera, Fizie dedah sisi sahabat ramai tak tahu
- ahli parlimen (200+) - [VIDEO] Takiyuddin, Ram Karpal antara dilantik anggotai Majlis Perkhidmatan Parlimen | Sinar Harian
- ipu melaka hari ini (1000+) - Klang Valley air quality moderate as haze persists
- jalan kuching (500+) - 'Anak saya tidak akan kembali, saya mahu keadilan' - Bapa Asiah
- macc penang land sale case (200+) - ‘Datuk’ to face abuse of power charge in Penang
- damages (500+) - Appellate court allows police, govt appeal, overturns RM1.1 mil award to mother of Dutch model
- visionquest (200+) - Paul Bettany says Marvel transformed his life after he was told his career was over
- scam center (100+) - FBI operation targets scam compounds in Africa with arrests, account takedowns
- aaron chia (500+) - Cemas! Aaron Chia-Wooi Yik tewaskan juara bertahan

## Google Trends ID
- dedi mulyadi (200+) - Dedi Mulyadi Supports the Prabowo-Gibran Duet in Today's Memory, October 12, 2023
- bank (200+) - Bank of America fined $1.2 billion by Treasury Department for money laundering and sanctions laws violations
- azerbaijan (100+) - Azerbaijan’s school hijab ban: What’s behind it, and what’s next?
- kebangkrutan (100+) - Gagal Merger dengan Shutterstock, Getty Images Bakal Ajukan Kebangkrutan
- melbourne victory vs fc seoul (2000+) - Prediksi Skor Melbourne Victory vs FC Seoul di ACL Two: Boys in Blue Berusaha Bangkit
- badan kepegawaian negara (200+) - Awas Pemalsuan! BKN Ingatkan Surat Keputusan ASN Ada Ciri-Cirinya
- kpu (200+) - Apa Potensi Risiko di Balik Wacana E-Counting untuk Pemilu 2029?
- janice tjen (2000+) - Janice Tjen Melaju ke Babak Kedua WTA 1000 Wuhan Usai Tekuk Aoi Ito
- sydney live (100+) - Sydney Sweeney's R-Rated 131-Minute Thriller Is Officially HBO Max's Biggest Streaming Hit
- street fighter movie (100+) - 'Street Fighter' Live-Action Explained: Cast, Release Date, and Possible Sequel

## Google Trends US
- harrison ford (100+) - In 1985, Harrison Ford invested millions in an 800-acre ranch to escape Hollywood life; 41 years later, 3
- danny trejo (1000+) - Danny Trejo’s Son Claims Actor “Never Heard” Of Ben Shapiro Until 2 Weeks Into ICE Film Production: “He’s Handcuffed To This Stupid Project”
- browns depth chart (100+) - Chicago Bears announce roster moves
- wta wuhan (500+) - Swiatek earns 40th win of season to reach Wuhan third round
- the hunger games (100+) - Why ‘The Hunger Games: Sunrise on the Reaping’ Is So Colorful Despite Its Dark Story
- daria snigur (200+) - Snigur upsets Mertens in Wuhan first round for fourth Top 20 win of 2026
- artificial intelligence news (100+) - AI in your oven? Anthropic warns models ‘months away’ from self-replication on smart devices
- arby's (500+) - Popular fast-food chain adds 3 new cheesesteaks to menu
- man city vs psg (200+) - Manchester City v PSG is a reminder of the path not taken in sanctions battles
- 汇率 (100+) - 美元上涨7戈比，欧元下跌：10月13日官方汇率| Mezha

## Google Trends GB
- volodymyr zelenskyy kyiv power plant strike (200+) - Russian strikes hit key power plant in Kyiv, Zelensky says
- casper ruud (100+) - ATP Shanghai Best Bets Including Daniil Medvedev Vs Stefanos Tsitsipas
- emma willis (500+) - Strictly host Emma Willis' heartbreaking confession about being a mum
- emily hampshire (200+) - 'VisionQuest': Emily Hampshire inspired this Marvel role before she even joined the show
- slow horses sayonara (100+) - ‘Slow Horses’ Season 6 Episode 5 Recap: Out Of The Frying Pan, Into The Fire
- princess kate family support carole middleton (200+) - 'A rock when everything fell apart': How Carole Middleton became William and Catherine's guiding light
- asml (100+) - ASML-apparatuur zo erg in trek dat bedrijf niet aan vraag kan voldoen
- eden koo ibs study acg (100+) - IBS Symptoms Improved by FODMAP-Targeting Enzyme Combo
- harrison mevis (100+) - Rams release kicker Harrison Mevis, sign K Blake Grupe off Jets' practice squad
- wildlife photographer of the year 2026 (1000+) - Pictured: Winning entries for Wildlife Photographer of the Year 2026

## Google Trends IN
- ਪੰਜਾਬ (500+) - Big Breaking ਪੰਜਾਬ ’ਚ ਇੱਕ ਆਈਏਐੱਸ ਤੇ ਦੋ ਪੀਸੀਐੱਸ ਅਫ਼ਸਰਾਂ ਦਾ ਤਬਾਦਲਾ, ਪੜ੍ਹੋ ਪੂਰੀ ਸੂਚੀ
- अजय राय (200+) - दल‍ित महिला नेता से गाली-गलौच अजय राय को पड़ा महंगा? देखें पूरा व‍िवाद
- టెలివిజన్ (1000+) - Karthika Deepam Today అక్టోబర్ 14 ఎపిసోడ్: జ్యోత్స్న కిడ్నాప్ కేసులో మాలిని అరెస్ట్.. ముసలోడికి చిరిగిపోయిందయ్యా.. లెక్క సరి చేసిన దక్షణమూర్తి
- suv (200+) - Emraan Hashmi Gunmaaster G9 Stunt SUV Flips Viral Video: इमरान हाश्मीची SUV हवेतच पलटली, गरगर गिरक्या घेऊन व्हॅनवर
- south africa vs england (1000+) - ENGCH 195/7 (20) vs SACH 204/5 (Liam Plunkett 7(5) Tymal Mills 1(2)) | South Africa Champions vs England Champions, 14th Match, World Championship of Legends 2026 Live Cricket Stream, live scores, ball-by-ball commentary, highlights, videos, news, a
- beth mooney (500+) - Mooney eyes Cricket World Cup 2029 after 100th ODI
- அரிசி (1000+) - தமிழ்நாட்டில் மக்கள் அதிகம் பயன்படுத்தும் சன்ன ரக அரிசிக்கு தட்டுப்பாடா? விலை கிடுகிடு உயர்வு
- সর্বভারতীয় তৃণমূল কংগ্রেস (500+) - Sabina Yasmin: গণতান্ত্রিক তৃণমূল কংগ্রেসের রাজ্য মহিলা সভাপতি পদ থেকে ইস্তফা দিলেন
- casper ruud (200+) - Casper Ruud vs Felix Auger Aliassime Prediction & Picks - ATP Shanghai Masters
- felix auger aliassime (200+) - BNP Paribas Fortis European Open 2026: Draws, Dates, History & All You Need To Know

## Theme war - global headlines, last 24h
- Singapore banks' fixed-deposit promotions unlikely to spark price war (Singapore Business Review)
- Ukraine war briefing: Zelenskyy decries ‘absolutely unjust’ lack of warning from allies after Kyiv plant strike (The Guardian)
- Palestinian woman killed, 2 injured in Israeli airstrike in Gaza despite ceasefire (Anadolu Ajansı)
- China’s Role in the Russia-Ukraine Energy Ceasefire: Can Beijing Help Secure a Lasting Truce? (Modern Diplomacy)
- Vietnam mourns 731 war dead in major push to identify missing soldiers (NST Online)
- Iran executes monarchist convicted of armed attacks during war, judiciary news outlet says (Reuters)
- Asia’s coal appetite endures as winter looms and supply tightens; Iran war boosts outlook (The Business Times)
- World’s Energy Order Tested Again as Iran War’s Reach Extends Further (The New York Times)
- Tanker rate boom could outlive Middle East war, warns IEA (TradeWinds News)
- Philippines declares national energy emergency as Asia risks energy crisis amid Iran war (ABC News - Breaking News, Latest News and Videos)
- Commodity prices to hit record highs before easing through 2027 (Oxford Economics)
- War in Ukraine | Global Conflict Tracker (Council on Foreign Relations)
- Diesel squeeze set to last well into 2027 as Iran war disrupts supply, IEA says (CNBC)
- Collins Says Trump 'Did Not Have A Good Plan' For Iran War (Yahoo News Singapore)
- Qatar Rewrites Its Gas Playbook With Old Tankers and New Tactics (Bloomberg.com)

## Theme war - Singapore-linked headlines (count 65, 100 = feed cap)
- Singapore banks' fixed-deposit promotions unlikely to spark price war (Singapore Business Review)
- Singapore’s economy grows more than 5 percent amid AI boom (Al Jazeera)
- Grab, Foodpanda heat up grocery delivery war in Singapore (Nikkei Asia)
- Singapore can fix Southeast Asia’s haze, if it wants to (The Japan Times)
- Vietnam mourns 700 war dead in major push to identify missing (Yahoo News Singapore)
- Trump campaigns in Alaska, a conservative state feeling the pinch of high energy prices (The Business Times)
- Saudi Arabia strikes Yemen capital as Houthis vow to retaliate (The Straits Times)
- Singapore petrol prices rise for second straight day as Esso joins Caltex, Shell hikes, Money News (AsiaOne)
- Singapore marine fuel supplier Equatorial eyes higher LNG bunker demand from 2028 (Reuters)
- Iran shifts tactics to boost ship attacks; seeks to close Hormuz, influence US midterms: officials (The Business Times)

## Theme regional_flashpoint - global headlines, last 24h
- Will South China Sea’s code of conduct remain elusive as deadline looms? (South China Morning Post)
- South China Sea: Protecting economic rights, preventing confrontation in focus (NST Online)
- OPINION | The US needs its own grey-zone tactics in the South China Sea (Baird Maritime)
- Why Is China Warning Taiwan Over a Water Cannon Incident in the South China Sea? (Modern Diplomacy)
- China, US Present Contrasting Views On South China Sea Security (Bernama)
- Op-Ed: Transparency Alone Won't Deter China in the South China Sea (The Maritime Executive)
- South China Sea disruptions could hit Malaysia’s economy, supply chains, food security (Malay Mail)
- Mainland criticizes Taiwan's actions against fishing vessels near Dongsha Islands (China Daily)
- 2 Taiwanese executives arrested over mainland components in military drones (South China Morning Post)
- Taiwan must 'bear the consequences' of water cannon incident, China says (NST Online)
- No ‘new model’: Philippines stands firm on cutting maritime hotlines (South China Morning Post)
- Going Global 100: China’s massive overseas multinationals expansion (South China Morning Post)
- China's Unprecedented Drills Across Six Maritime Zones (조선일보)
- Review | From Jumbo Floating Restaurant to neon, nostalgia aplenty at Hong Kong art-tech show (South China Morning Post)
- European carmakers take on Chinese EVs at the Paris Auto Show (South China Morning Post)

## Theme regional_flashpoint - Singapore-linked headlines (count 5, 100 = feed cap)
- Going Global 100: China’s massive overseas multinationals expansion (South China Morning Post)
- South China Sea: Protecting Economic Rights, Preventing Confrontation in Focus (Malaysia-China Insight)
- Indonesia’s chief hydrographer receives 2026 Alexander Dalrymple Award (Hydro International)
- Why The Biggest Stories Across Asia Right Now Deserve More T (ИФЗ РАН)
- China’s New Laos Air Base Could Complicate US Military Operations in Andaman Sea, Malacca Strait: Report (The Wave Andaman)

## Theme oil_energy - global headlines, last 24h
- Oil prices rise after reported attacks on ships in Strait of Hormuz (Yahoo Finance Singapore)
- OPEC Sees Oil Demand Growth Surging to 2.6 Million Bpd in 2027 (Crude Oil Prices Today | OilPrice.com)
- Saudi leads jump in OPEC+ oil output in September, despite Iran war disruption (Reuters)
- OPEC boosts oil output amid tight U.S. inventor... (Pluang)
- Xinhua News | Global oil demand to see slower growth in 2026: OPEC report (Xinhua)
- OPEC raises 2027 oil demand forecast amid warnings of low crude inventories (巴士的報)
- News Content Hub - Strait of Hormuz tanker attacks surge: two missing after attack off Oman; US 'disables' vessel (Riviera Maritime Media)
- Oil (USCrude) Price Forecast for Today, Tomorrow, Next Week, and Next 30 Days (LiteFinance)
- EIA raises oil price forecasts for 2027 (https://www.engine.online/)
- OPEC cuts oil demand outlook. (CME Group)
- OPEC sharply cuts 2026 global oil-demand forecast (CGTN Radio)
- Oil prices rise after reported attacks on ships in Strait of Hormuz (Euronews.com)
- Oil Prices Rise as Traders Weigh Saudi Aramco Attack Report, Hormuz Shipping Risks (WSJ)
- Two More Ship Strikes Reported in the Strait of Hormuz (The Maritime Executive)
- WTI Crude Oil Price Forecast: Reversal Signals Point to Further Gains (FXEmpire)

## Theme oil_energy - Singapore-linked headlines (count 25, 100 = feed cap)
- Singapore has the tankers for ethanol bunkering. So what is stopping it? (TradeWinds News)
- Oil prices rise after reported attacks on ships in Strait of Hormuz (Yahoo Finance Singapore)
- Iran shifts tactics to boost ship attacks; seeks to close Hormuz, influence US midterms: officials (The Business Times)
- Singapore marine fuel supplier Equatorial eyes higher LNG bunker demand from 2028 (Reuters)
- Singapore Q3 GDP grows 5.4% on sustained AI-driven demand (Nikkei Asia)
- Oil prices settle mixed, focus on US-Russia diesel deal, Saudi Yemen attacks (NST Online)
- ROUGH SEAS: IRAN, OPERATION ECONOMIC OUTCAST AND MARITIME SANCTIONS ENFORCEMENT (British Chamber Of Commerce Singapore)
- OPEC Cuts Demand Growth Forecast Again as Gulf Supply Risks Mount -- Update (Moomoo)
- Saudi Aramco HQ hit in Houthi strike; Iran escalates ship attacks, threatens oil export recovery (The Business Times)
- Shell Imports Singapore's First Bio-LNG Cargo on Path to Cleaner Energy (Energy Intelligence)

## Theme food - global headlines, last 24h
- China Food Prices Fall for 6th Month (TradingView)
- El Niño could push up electricity bills and food prices, Fomca warns (The Sun Malaysia)
- Zelenskyy warns of food shortage risk as Russia blocks the sea (mezha.net)
- Concern over food shortage in northern Gorkha (The Rising Nepal)
- Spiralling food prices: on rising inflation (The Hindu)
- Conflict, drought increasing risk of famine in Sudan: UN (Arab News)
- Petrol prices are rising, now food prices are likely to follow suit, warns economist (EWN)
- Feast or Famine Trailer (IMDb)
- Wholesale inflation rises to 11.39% in September as fuel, food prices surge (The Statesman)
- ZAWYA: Food prices keep climbing even as Oman inflation eases to 3.2% (TradingView)
- WPI inflation jumps to 11.39 per cent in September as fuel, food prices rise (The Federal)
- Wholesale inflation rises to 11.39% in September from August's 9.9% on higher fuel, food prices (Business Today)
- Sudan: Drought and war push Darfur and Kordofan towards famine (The European Sting)
- 'Correlation between diesel prices and food prices is incredibly high': Charlebois on cost rise (BNN Bloomberg)
- How Washington exposed the Giants' 'feast-or-famine' run defense (Newsday)

## Theme food - Singapore-linked headlines (count 7, 100 = feed cap)
- Singapore growth to stay firm, but AI boost to moderate in 2027: MAS (The Business Times)
- Singapore Holds Policy as GDP Beats Forecasts; MAS Flags AI Moderation in 2027 (finance.biggo.com)
- MAS keeps monetary policy on hold after tightening twice this year (CNA)
- MAS holds Singapore monetary policy steady, lowers 2026 core inflation forecast amid strong AI-led growth (The Online Citizen)
- Singapore’s MAS holds policy steady, surprising all 10 analysts who expected tightening (investingLive)
- India, ASEAN growth revised up in IMF's latest world outlook (www.daily-sun.com)
- India, ASEAN growth revised up in IMF’s latest world outlook (Qatar Tribune)

## Theme environment - global headlines, last 24h
- Singapore haze: Hourly PM2.5 reading surges to 288 in the west, enters very high band (CNA)
- Indonesia adapts 1940s dry-ice technology in fight to clear haze (The Business Times)
- Haze watch Oct 14: Lowered visibility, burning smell as PM2.5 hits high band in eastern, western and southern Singapore (AsiaOne)
- Indonesia's Prabowo vows urgent action as toxic haze hits Singapore and Malaysia (NST Online)
- Singapore pollution spikes, East Timor shuts schools as Indonesia wildfire haze intensifies (Reuters)
- Haze in Singapore: Free N95 masks and rest stops provided for delivery riders at 30 bus interchanges (Human Resources Online)
- Singapore can fix Southeast Asia’s haze, if it wants to (The Japan Times)
- Fires, cross-border haze: What can still be done (The Star)
- PM2.5 readings high in 3 regions of Singapore as haze persists; air quality remains unhealthy across country (CNA)
- Singapore Haze Hits Highest Level as Indonesian Fires Worsen (Bloomberg.com)
- Singapore haze: PM2.5 readings enter high band in three regions as unhealthy air quality persists (The Online Citizen)
- Indonesia hopes to extinguish all forest fires within 1 month, says its environment minister (Mothership)
- Haze watch Oct 14: PSI unhealthy across Singapore, thundery showers forecast this afternoon (AsiaOne)
- Singapore haze: PM2.5 reading surges to 288 in the west on Oct 14 (CNA)
- Attendance at pools and stadiums falls 12% as haze curbs outdoor exercise (CNA)

## Theme environment - Singapore-linked headlines (count 61, 100 = feed cap)
- Singapore haze: Hourly PM2.5 reading surges to 288 in the west, enters very high band (CNA)
- Haze watch Oct 14: Lowered visibility, burning smell as PM2.5 hits high band in eastern, western and southern Singapore (AsiaOne)
- Indonesia adapts 1940s dry-ice technology in fight to clear haze (The Business Times)
- Hazy conditions persist as PSI remains unhealthy across Singapore (The Star)
- Haze in Singapore: Free N95 masks and rest stops provided for delivery riders at 30 bus interchanges (Human Resources Online)
- Singapore pollution spikes, East Timor shuts schools as Indonesia wildfire haze intensifies (Reuters)
- Singapore can fix Southeast Asia’s haze, if it wants to (The Japan Times)
- PM2.5 readings high in 3 regions of Singapore as haze persists; air quality remains unhealthy across country (CNA)
- Haze Situation Update (13 October 2026) (NEA.gov.sg)
- Singapore Haze Hits Highest Level as Indonesian Fires Worsen (Bloomberg.com)

## Theme migration - global headlines, last 24h
- Regulating work for refugees and asylum seekers: Between labour market governance and humanitarianism (Wolters Kluwer)
- Rights group warns against vigilantism after Rohingya homes firebombed (Free Malaysia Today)
- Refugees Who Entered Malaysia After January 2023 Not Eligible For DPP - Saifuddin Nasution (Bernama)
- Malaysia first country to convince Myanmar to accept return of its refugees - Fahmi (NST Online)
- From refugee to university academic director in Rome (Vatican News)
- US Supreme Court to hear asylum fight involving Nigerian cook (Reuters)
- Trump administration cuts refugees' deadline to contest status termination, raising fears (The Korea Times)
- Malaysian parliament debate heats up over migrant refugee issues (Asia News Network)
- Fahmi: Malaysia first country to secure Myanmar’s acceptance of returning refugees (Malay Mail)
- Sudan cannot afford to dismiss a chance for dialogue (Al Jazeera)
- Wednesday briefing: ​Why small boat crossings are here to stay ​ (The Guardian)
- Russian asylum seeker allowed to stay in Korea during refugee review: report (The Korea Herald)
- Dutch immigration service no longer has to pay fines for too long asylum procedures (NL Times)
- The 'frustrating' education limbo facing teenage asylum seekers (BBC)
- Govt may allow refugees to fill labour gaps in 3D sectors (NST Online)

## Theme migration - Singapore-linked headlines (count 12, 100 = feed cap)
- US Supreme Court to hear asylum fight involving Nigerian cook (The Straits Times)
- Supreme Court takes up DOGE documents fight and an asylum plea from a chef for terrorists (Yahoo News Singapore)
- Molotov cocktail attack on Johor Rohingya settlement linked to provocative viral clip, police say (AsiaOne)
- From climate-driven disasters to Rohingya refugee camps, solar kits help keep the lights on (The Messenger)
- Six civilians killed in Myanmar junta airstrikes on monastery and villages in Sagaing (Myanmar Now)
- Nigel Farage has caught Labour and Tories on the hop with this bold plan (AOL.com)
- Harsh Sanghavi Awards Citizenship Certificates to Refugees (Prokerala)
- ISKCON-Sanand Circle elevated corridor on SG Highway set to open by Diwali (DeshGujarat)
- Rekha Gupta Reviews Pollution Monitoring Centre (Prokerala)
- Kharge Meets Newly Appointed UP Congress Chief (Prokerala)

## Theme financial - global headlines, last 24h
- IMF warns of dangerous mix of AI boom and debt crisis (finews.com)
- LGES diversifies ESS equipment suppliers after Daejin Machinery default, court rehabilitation (digitimes)
- What Does France’s Debt Crisis Mean for Banking Stocks? (Morningstar)
- Treasury Yields Hit 24-Year High, Yet Corporate Default Risk Stays Muted (BigGo Finance)
- Secret scanning blocks Anthropic keys by default, adds Salesforce (The GitHub Blog)
- If the Bond Market Sell-Off Triggers a Recession, Decades of History Says Investors Should Do This 1 Thing (The Motley Fool)
- What happens after a US Treasury market crash (FXStreet)
- Will the affordability crisis trigger a housing market crash? Take a look at the data (Yahoo Finance)
- Could the stock market crash in October? Here’s how investors can prepare (The Twelfth Magpie)
- Ray Dalio Warns US Debt Crisis Could Deepen as $2.1T in New Treasury Supply Hits Market: 'Credit Market P (Benzinga)
- African debt crisis deepens ahead of IMF economic outlook report (Africanews English)
- October Prime Day: 11-Inch iPad A16 Drops to $399 at Amazon (Mashable)
- Low-Income Countries May Face Spending Cuts, Debt Crisis, IMF Warns (TVC News)
- HomePod Mini 2 Works as Default Speaker With Select Macs (MacRumors)
- IMF Chief Warns U.S.: Growth Alone Won't Solve Debt Crisis, Fiscal Consolidation Urgently Needed (BigGo Finance)

## Theme financial - Singapore-linked headlines (count 8, 100 = feed cap)
- Fall’s best menswear is all about red (Robb Report Singapore)
- Dashlane Report Names Google, GitHub and HubSpot as Passkey Leaders, yet Adoption Gap Emerges (Yahoo Finance Singapore)
- DHL introduces cold chain routes from Cincinnati to Singapore, Tokyo, and Seoul (Logistics Management)
- Singapore Hackathon Brings 80 Catholics Together to Develop Digital Solutions for Church (Radio Veritas Asia)
- Saicho’s latest Rare Tea might just be its prettiest packaging yet (Lifestyle Asia Hong Kong)
- Average Service Founder Opens Garden Cafe In Bishan-AMK Park—Here’s Our Review (Eatbook.sg)
- 'Benchmark To Hong Kong, Singapore, Dubai': Ajay Bagga Makes The Case For LTCG, STT Relief (NDTV Profit)
- Privacy by default. Disclosure by choice: Ricchezza Coin prepares to launch Layer 1 privacy ecosystem (Crypto Briefing)

## Theme pandemic - global headlines, last 24h
- Bird flu jabs for penguins (The Star)
- Does a Russian lab worker's death carry pandemic risk? Experts say it's unlikely, with one caveat (PBS)
- Namibia battles cattle disease outbreak as EU suspends several meat imports (Al Jazeera)
- Skydance Selloff Fuels Worst New-Bond Performance Since Pandemic (Bloomberg.com)
- Ebola Outbreak, DRC and Region, Situation Report #14 (October 13, 2026) (ReliefWeb)
- Poultry farmers warn against chick imports from bird flu-hit countries (Capital FM Africa)
- With Only Three 'No' Votes, UN Adopts Political Declaration On Pandemic Preparedness (Health Policy Watch)
- There's a better way to fight the next pandemic. Here's how Singapore can help | The Straits Times - newspaper (Magzter)
- Qantas plane grounded after reported bedbug outbreak (CNN)
- Ebola cases top 9,000 in DR Congo outbreak (CIDRAP)
- There’s a better way to fight the next pandemic. Here’s how Singapore can help (The Straits Times)
- Maps To Contribute In Implementation Of Regional Pandemic Plan (TradingView)
- Albatross colony to be vaccinated by hand in fight against bird flu spread (ABC News & Headlines – Australian Broadcasting Corporation)
- Pennsylvania announces sixth death in measles outbreak as case numbers rise (The Guardian)
- Yemen: Houthi siege, cholera outbreak and aid cuts put civilians in the crosshairs (UN News)

## Theme pandemic - Singapore-linked headlines (count 13, 100 = feed cap)
- There’s a better way to fight the next pandemic. Here’s how Singapore can help (The Straits Times)
- There's a better way to fight the next pandemic. Here's how Singapore can help | The Straits Times - newspaper (Magzter)
- 5 Reasons Why I’m Bullish on Frasers Centrepoint Trust at 6% yield (Dividend Titan)
- Qantas plane grounded after reported bedbug outbreak (Yahoo Lifestyle Singapore)
- Singapore hackathon brings 80 catholics together to develop digital solutions for church (Herald Malaysia Online)
- How are Indonesia's peatlands affecting transboundary haze? (Mothership)
- Flu cases declining, but deaths still high (Taipei Times)
- Janet Jackson Tells Singapore Grand Prix Crowd ‘Diamond Black’ Is Coming Soon (foxy99.com)
- Just how long are A380 D-checks taking? (Analytic Flying)
- Congo's confirmed Ebola cases exceed 9,000 as containment efforts falter (The Messenger)

## Theme shipping - global headlines, last 24h
- Novel and promising, but bottlenecked: Q4 2026 Supply Chain Outlook (APAC) (S&P Global)
- Supply chain resilience moves from response to strategy (Metro Global)
- Korea to invest $1bn in AI across shipbuilding supply chain by 2030 (Smart Maritime Network)
- Top 10: Leaders in Food and Beverage Supply Chains (Supply Chain Digital Magazine)
- Matrade, Semi to drive Malaysian firms into global chip supply chain (NST Online)
- Electronics supply chain to be secured (China Daily Global Edition)
- IonQ’s SkyWater And Elisity Deals Reshape The Quantum Supply Chain (Forbes)
- GEP: Global Manufacturing Demand Rises as Supply Chain Pressures Intensify (EME Outlook Magazine)
- News West African port congestion exposes gaps beyond terminal gates (The Loadstar)
- TSMC-GF interposer deal reshapes US AI supply chain, from CoWoS to HBM (digitimes)
- COMMENTARY: Aluminium's calm belies lingering supply-chain stress (Reuters)
- U.S. Drone-Makers Confront The Cost Of Onshoring The Supply Chain (Aviation Week)
- WHO and partners drive improved alignment for effective NTD and supply chain delivery (World Health Organization (WHO))
- Aluminium's calm belies lingering supply-chain stress, Reuters column says (Mining Weekly)
- Aluminium's calm belies lingering supply-chain stress: Andy Home (TradingView)

## Theme shipping - Singapore-linked headlines (count 36, 100 = feed cap)
- SIBCON 2026: Singapore bolsters global bunkering leadership with holistic standards framework (Manifold Times)
- Building tomorrow's infrastructure: CAR considerations when damage, delay and demand collide (Kennedys Law LLP)
- Investment MarketBeat Report (Cushman & Wakefield)
- Saudi Arabia strikes Yemen capital as Houthis vow to retaliate (The Straits Times)
- Longbridge Singapore Extends U.S. Pre-Market Options Trading Hours for Singapore Investors (The Malaysian Reserve)
- DHL introduces cold chain routes from Cincinnati to Singapore, Tokyo, and Seoul (Logistics Management)
- IMF sees slow growth for economies in Asia (China Daily Global Edition)
- Shell delivers first ISCC EU-certified bio-LNG cargo at SLNG Terminal (LNG Industry)
- Hong Kong investigates IPO rigging, suspends Baicha stock (The Edge Singapore)
- DHL Connects New Global Healthcare Supply Chains (Supply Chain Digital Magazine)

## Indicators (z = vs prior 60 trading days)
- Brent crude (USD/bbl): 105.54 on 2026-10-14, 1d -0.1%, 5d +5.3%, z +1.2
- VIX fear index: 15.21 on 2026-10-14, 1d -0.4%, 5d +0.9%, z -0.5
- Gold (USD/oz): 4176.10 on 2026-10-14, 1d -0.0%, 5d +0.9%, z -0.8
- USD/SGD: 1.28 on 2026-10-14, 1d +0.0%, 5d +0.3%, z +0.5
- Rough rice (USD/cwt): 17.21 on 2026-10-13, 1d +1.5%, 5d +5.3%, z +2.0
- Singapore PSI 24h by region: {'north': 118, 'south': 143, 'west': 168, 'east': 159, 'central': 160}
