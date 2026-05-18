早上好，今天是 5 月 18 日，周一。本周有两个关键 catalyst 要先放在桌面上。

第一是 5 月 19 日，也就是明天，Fitbit app 会切换成 Google Health，配套发售 Google Fitbit Air 99.99 美元的无屏 24 小时手环。第二是 5 月 20 日周三，Nvidia 公布财报，是这一周判 AI 算力链条估值的真正锚点。一个判可穿戴行业格局，一个判 AI 算力估值，两件事都决定我们后面 6 个月怎么看这两条赛道。

今天市场低开。开盘标普 500 跌 0.48%，纳斯达克跌 0.97%，罗素 2000 跌 0.79%，科技板块整体跌将近 2%。10 年期美债收益率突破 4.60%，是一年里的高点。布伦特原油破 110 美元一桶，原因是 UAE 一个核电站被无人机袭击，加上美伊和谈没有进展。利率、油价、地缘三重压力同时压上来，市场就开始 reposition。

接下来聊三个昨天和今天最值得记的事。

第一，Hacker News 上的 AI 怀疑论又上头条，而且这次是带成本论据的。第一名是「我不觉得 AI 会让你的流程变快」，641 分；第二名是「AI 订阅是企业的定时炸弹」，406 分；还有一篇「AI 是技术，不是产品」，445 分；以及一篇「Apple Silicon 比 OpenRouter 贵」，329 分。这是连续第二个周末，HN 投票把「AI 反思类」文章顶到 400 分以上的档位。前一周还在比谁的情绪贴更狠，这周已经在算订阅成本和单位经济。注意这种「会算账」的反弹，比情绪反弹更难被「等模型变好」消解。

第二，Cursor 把交付逻辑从「diffs」改成「demos」。Cursor 的 agent 现在能实际去用自己写的软件，然后把使用录像发给你看。这是 AI 编码工具第一次真的把「我做完了」从「我写完代码」改成「我跑通了产品」。同一时点，Devin 2.2 也上了，Devin Review 自动闭环回 Devin runs。Cognition 的企业客户名单这次公开了，包括 Goldman Sachs、Citi 和 NASA，企业用量一年长了 80 倍。AI 编码工具的天花板，比一年前估的要高得多。

第三，Parag Agrawal 的 Parallel Web Systems 拿了 1 亿美元，Sequoia 领投，累计融资 2.3 亿美元。这家公司做的是「AI agent 用的搜索和研究基础设施」。注意这个赛道叫法的变化：以前我们说「搜索」是给人用的，现在「agent 用的搜索」是单独的 infra layer。这跟 LangChain 上周 Interrupt 大会发的 LangSmith Engine、SmithDB、Managed Deep Agents 是同一条主线——agent 时代第一波 platform layer 正在固化。

好，这是今天的重点。下面一条一条往下看。

AI 论文层面，alphaXiv 这周有几篇值得记一下。最有意思的一篇标题就是「Small Language Models are the Future of Agentic AI」。它的论点是 2024 年 LLM API 市场规模 56 亿美元，但同一年用在 hosting infra 上的投资是 570 亿美元，结构性失衡。结论是小模型加专用 fine-tune 才是 agent 经济上更合理的路径。这个看法跟 r/LocalLLaMA 那边「换本地」的讨论是合上的。另外几篇：一篇讲多 agent LLM 共识系统里的内部叛徒攻击，把「恶意 agent 想拖延或阻止共识」的问题正式化成 sequential decision 任务，是 multi-agent 安全方向的第一篇可引用基线。还有一篇 AgentForge 框架，把「感知、计划、行动」显式拆开，对应 GraphBit 和 LangChain Engine 这一波「agent infra 编译器化」的潮流。

融资这边再补几个。上周尾巴 GovWell 拿了 2500 万美元 A 轮，做政府部门的 AI operating system；Wirestock 拿了 2300 万美元 A 轮，连接创作社区跟 AI 前沿；Anomaly Insights 拿了 1700 万美元，Sound Ventures 领投，做 AI payer intelligence，也就是医疗保险方向的 AI。大背景是 Crunchbase 数据显示 2026 年 Q1 全球 VC 投了 3000 亿美元到大约 6000 家公司，环比和同比都涨了 150%。Dealroom 数据则说 2025 年以来 AI startup 已经吸了 188 亿美元。投资风格也比较清楚：钱在投 frontier research、agent infra、国防、和受监管行业里的垂直工具，不投 thin trend-chasing。

Watchlist 这边逐个过。Anthropic 周末相对安静，今天早晨 Claude Haiku 4.5 一次小规模 elevated error，已经在 UTC 8 点 07 分修复。本周二大节点：5 月 20 日 21 日 Code w/ Claude 在伦敦开，6 月 5 日 6 日还有东京场。再过两周多，6 月 15 日 Agent SDK 和 Claude Code CLI 的单独 credit 制度正式生效，第三方开发者圈这一周都在写影响分析。OpenAI 这边路透消息说他们在探索一款「AI-first device」，取消传统 app 界面，做 always-on AI layer，直接跟 Apple 硬件对线；ChatGPT 个人理财加 Plaid 集成正在扩展。Cursor 这边「demos, not diffs」上面已经讲了，年化经常性收入预计冲 60 亿美元，估值仍指向 500 亿美元。Devin 和 Cognition 2.2 也讲过了。LangChain 已经正式发布了 Interrupt 2026 的复盘文章，LangSmith Engine 是 public beta，Cogent 和 Campfire 用它处理过数千条 trace 的问题；SmithDB 用 Rust 加 DataFusion 加 Vortex 重写，是 agent observability 专用数据库；Managed Deep Agents 是 API 优先的 hosted runtime。

接下来是建筑工程施工 AEC 这一块。Autodesk Forma 在 3 月已经放出 70 多个施工产品更新，最重要的是 Forma Board，把建筑信息模型 BIM 的内容当成 visual workspace，可以把 Revit 视图和设计变体直接放进去当协作板，再加 markup、批注、实时协作。AEC 的「统一 UI」越来越像 Figma。Hypar 这边，Ian Keough，也就是 Autodesk Dynamo 原作者，在 NXT BLD 立的主张是 agentic AI 不新，2026 的新点是让 agent 跑在对话级 latency 之内。行业实战层面，Bechtel 用 Detect Technologies 在 1 万 8 千名工人队伍里识别 PPE 不合规，Skanska 用 Hakimo AI 做工地安防——这两个 case 把「AI 用在工地」从 PoC 真正推到 SOP。2026 的另一条主线叫「Local AI in AEC」，AI 要跑在更靠近设计师、项目数据、和实际生产环境的地方，背后是成本、控制权、和专业责任三个驱动力。最后一个数字记一下：24% 的美国建筑公司在用 AI 做造价估算，自动化估算精度 85% 到 90%，原来半天的工作现在几分钟搞定。

最后是可穿戴这一块。明天，5 月 19 日，Google Health app 正式上线。Fitbit app 通过 OTA 升级直接变成 Google Health，四个 tab——Today、Fitness、Sleep、Health——整合 wearable、Health Connect、Apple Health、加病历。Google Health Coach 是 Gemini 驱动的，开放给所有 Premium 用户，年订阅从 79.99 美元涨到 99.99 美元。同一天，Fitbit Air 也开售，99.99 美元，无屏 24 小时形态。LinkedIn 上有一句话已经传开：「Don't sell the wristband. Own the health data layer.」这是上周 Leonard Rinser 写的，一句话点破 Google 的策略。Ultrahuman Ring Pro 这周开始在美国发货，479 美元，早鸟 349 美元，45 天续航，本地存 250 天数据，加 PRO Charger 全年。它接入 120 多个 Blood Vision 生物标记物、M1 连续血糖监测 CGM、还有家庭环境数据，同步发布了一个叫 Jade 的产品，号称世界第一个 real-time biointelligence AI。Oura 这边新功能叫 Cumulative Stress，是一个长期 biomarker，混合心率、睡眠连续性、体温变化、运动数据，看身体怎么累积和清除压力，同时还有一个 investigational 血压 profile。Whoop 这边的 My Memory 和 Proactive Check-Ins 加 Navigator Band 加 HealthEx 电子健康档案加夏季要上的真人医生服务，Abbott 入股 5.75 亿美元那一轮之后估值到了 101 亿美元，正式从精英运动员品牌往大众市场加临床方向转。

讲完今天的内容，留四条想法。

第一，Hacker News 的 AI 怀疑论已经从「情绪」升级到「成本论证」。这周顶到首页的不是「AI 让我变傻」那种情绪贴，是「AI 订阅是企业的定时炸弹」、「AI 是技术不是产品」、「Apple Silicon 比 OpenRouter 贵」。这种带可计算论据的怀疑，比情绪贴更难被「等模型变好」一句话消解。配合 Anthropic 6 月 15 日的计费切换和 Cursor 的 demos-not-diffs，接下来三个月，AI 公司的销售对话会变成单位经济和 ROI 主导。

第二，Cognition 的真客户是 Goldman Sachs、Citi、NASA，企业使用量一年 80 倍。注意，这不是「vibe coding」叙事，是大公司用 Devin 当软件工程师 workforce。Cursor 走「IDE 极致体验加 60 亿年化经常性收入」，Cognition 走「无人化任务执行加顶级金融政府客户」，两条路第一次同时跑通。AI 编码的天花板，比一年前估高得多。

第三，明天 Google Health 一上线，可穿戴的中间地带就消失了。Leonard Rinser 那句「Don't sell the wristband. Own the health data layer」是产业级精确判词。接下来 6 个月看三件事：Whoop 加 Abbott 能不能把 CGM 加真人医生加电子健康档案做成医疗器械产品；Oura 加 Dexcom 能不能拿到 FDA 认证；Apple Ring 的传闻什么时候落地。中间小品牌没活路，要么走医疗器械，要么被 Google Health 标准吞掉。

第四，本周判 AI 估值的真正 catalyst 是周三 Nvidia 财报。Sarah Friar 上周说 2026 算力不够，加上 Iceotope 液冷融资、Anthropic 跟 SpaceX 的 300 兆瓦合作、Anduril 50 亿美元 H 轮，整个市场都押在「算力是真稀缺」这个判断上。如果 Nvidia 数据中心业务收入或者指引不及预期，OpenAI Deployment Company、Anthropic 的 6 月 15 日计费、各家 frontier 模型公司估值，都要重新 reprice。这是这周最大的单点风险。

好，今天的早报就到这里。明天见。
