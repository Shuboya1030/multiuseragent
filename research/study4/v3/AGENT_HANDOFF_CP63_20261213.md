# Study4 v3 跨电脑 / 下一位 AI 执行交接

**恢复审计时点：2026-12-13；材料于2026-12-14 00:16:49 UTC完成GitHub重新下载核验。目标是恢复并完成真实训练，不是重做计划，也不是保证学到的策略胜出。**

**统一下载入口：[Study4 v3 CP63 完整迁移 Release](https://github.com/Shuboya1030/multiuseragent/releases/tag/study4-v3-cp63-handoff-20261213)。**
原三个ZIP、恢复源码、后续完整实现/资源、真实诊断、移植验收、Qwen许可、manifest与SHA256SUMS共10项资产均已上传，
并已实际从GitHub逐项重新下载、核对字节数和SHA。**63步没有丢，不需要回旧电脑找checkpoint。**
下一位AI先看[跨平台最短操作与覆盖矩阵](CP63_RELEASE_QUICKSTART.md)，再按本文核对研究协议。

> **先读这个结论：** 最高已验证、完整持久化的恢复点是 **sanity / seed41 / CP63**，
> 保存状态为 `epoch=9, next_index=0, updates=63`。**没有 sanity RESULT，没有通过训练门，
> 三 seed 正式 SFT、GRPO 和最终对比均未完成。** 12/13 新 Colab 已恢复 CP63 和固定 base，
> 但因三个依赖版本漂移及可选 torchao 阻塞，**本轮新增 0 updates**。
> 下一位 AI 的第一项任务是确认材料可达且来源合规，再恢复精确依赖；不是直接 Run all。

本文件与 [`CP63_HANDOFF_MANIFEST_20261213.json`](CP63_HANDOFF_MANIFEST_20261213.json)
配套。manifest 提供可机读的大小、SHA256、冻结身份及位置类别；不包含私有 capability、
账户凭据、内部镜像地址或个人绝对路径。完整材料在上述Release资产中，不在这两份文档本身。

### 接手前 10 分钟：先做这 5 项

1. **下载Release而不只clone仓库**：第6节列出原三个ZIP及独立恢复/完整源码包；
   按SHA256SUMS核验，再运行已验证的portable helper；无需向旧电脑另索checkpoint或源码。
2. **只读核验身份**：按manifest核CP63/INPUTS/TOOLS整包及成员SHA、state9/0/63，
   并检查有无更高完整点。hash不符、同step多attempt未裁定时停止，见步骤A。
3. **确认合规依赖来源**：下一电脑也不能绕公司PyPI禁令；没有获准mirror或精确离线wheel
   就停在环境恢复，不访问替代公共源、不改版本，见步骤A-B。
4. **检查当前runtime，不开训练**：原生BF16、实际包版本、base8件、磁盘；
   任何blocker都保存新审计并停。旧审计不能证明新runtime合格，见步骤B-D。
5. **规划新电脑桥与新身份**：不复制旧cap/localhost假地址，不Run all；
   只有新audit/source/receipt完整持久ACK且准入通过，才从精确CP63继续，见步骤C-D。

## 1. 权威入口与项目身份

| 项目 | 应以什么为准 |
|---|---|
| 实际 GitHub 仓库 | `Shuboya1030/multiuseragent`，不是旧记忆中的另一个仓库；发布前实查为 **PUBLIC**，不能沿用旧“private”假设 |
| 当前工作分支 | `shuyazong-microsoft-study4-controller` |
| 已批准 spec 提交 | `2c70abf6de9d6ce2b0e507d32b055651d2ccc56c` |
| 冻结 spec | [精确提交中的 CONTROLLER_TRAINING_SPEC_v3.md](https://github.com/Shuboya1030/multiuseragent/blob/2c70abf6de9d6ce2b0e507d32b055651d2ccc56c/research/study4/v3/CONTROLLER_TRAINING_SPEC_v3.md)，Git blob为14,873 B / LF；冻结Windows快照15,124 B / CRLF，两个SHA分别列manifest |
| 训练代码身份 | **不是一个已发布的训练实现 commit**；以 CP63 的 `BINDING.json`、INPUTS 的 `CODE_MANIFEST.json` 和兼容证明为准 |
| Release tag 身份 | 指向前次文档提交 `42e4e7242d4706f4d467e185b6c1fd3c4b0b822e`；后加实现以资产逐文件manifest标识，不冒充该commit的源码 |
| 当前未提交内容 | 大量本地实现/结果及无关变更；不得 `git add .`、整体推送或清理这些变更 |

**源码分层非常重要：** 远端 spec 提交只跟踪 v3 的 spec、ASK audit 等早期文件；
仅clone分支不能替代下载Release。冻结 SFT core 在原字节 **INPUTS ZIP** 中，
receiver/preparer全闭包在独立 **PORTABLE_RECOVERY_SOURCE_V2.zip** 中；后加的
`controller/grpo.py`、`final_runtime.py`、`final_executor.py`、`final_npc.py`、
`prompted_controller.py` 等在 **IMPLEMENTATION_SNAPSHOT_20261213_V2.zip** 中，
共135份Python源码及所需资源，含各自逐文件manifest。两种新增源码包与冻结INPUTS保持分离；
**不要自己猜写“等价训练器”，也不要覆盖冻结core。**
源码包内文档是发布前的历史快照；最终交付状态以本GitHub文档和实际Release为准。

## 2. 研究目的、版本与信息边界

研究假设：在固定任务执行能力下，学习联合 **when + whom**，完整 v3 再学习 **what**，
能否比 prompting、固定规则、分解策略改善质量—成本权衡。
“能改善”是待检验假设，不是验收时必须做出来的正结果。

**不要混淆两个研究：**

| 研究 | 现有材料用途 | 不能怎么用 |
|---|---|---|
| Study2.1 R1 | [R1 入口](https://github.com/Shuboya1030/multiuseragent/blob/2c70abf6de9d6ce2b0e507d32b055651d2ccc56c/research/study2/results/r1_2026_11_02/README.md)：原 180 slots、总 243 heterogeneous attempts，含 repair；诊断/历史研究证据 | 不重写原结果，不混合 original 与 repair，不当作已随机采样且有行为概率的 offline RL 数据，不动其余额/账本 |
| Study4 v3 | 本交接的 Qwen LoRA 三头控制器；生成任务、oracle SFT、随后**新采样 on-policy GRPO** | 不把它描述成已完成真实企业任务训练，也不称其使用 R1 轨迹完成了有效 offline RL |

早期 Study4 的旧方案、旧模型/LoRA 配置和未签署奖励提议不覆盖当前 v3 spec。
尤其 `prepare_launch.py` 中旧 pilot 的 rank8/FP32/短上下文等**不是**本次训练条件。

### 各人物 / 组件的职责

| 人物 / 组件 | 能做什么 | 绝不能做什么 |
|---|---|---|
| 用户 / researcher | 决定研究协议变更、独立预算、存储/网络来源、资源授权 | 不能把“换电脑继续”解读为绕过公司政策的授权 |
| 下一位 AI / 执行 owner | 核验材料、恢复环境、运行既定门、保留失败证据、报告数字；在当前环境按政策执行 | 不擅自改精度、模型、seed、奖励、gate、split 或预算来让测试通过 |
| Controller（训练对象） | 只看公开 observation，输出 action、候选人索引、已确认 FACT 的 include bits | 不生成最终业务答案，不读 gold DAG、私有 NPC record、`required_context`、任务 help class、evaluator feedback |
| Executor（固定） | 读文件、执行工具、按 controller 决定处理联系、写交付物及提交 | 不训练它，不让它绕 controller 自选联系人；不编造事实或审批 |
| Rule NPC（训练/开发固定） | 持有私有任务记录，满足真实前置和消息上下文才释放；拒绝时指出缺项 | 不把私有字段直接放入 controller observation；不是人类业务知识已被完整模拟的证据 |
| LLM NPC（最终拟用） | 冻结 R1 scenario / protocol 下作答，所有 arms 相同 | 未批准 API 预算前不调用；语义释放不能靠字符串出现就伪认定 |
| Oracle（仅监督/上界） | 用私有 DAG 产生 SFT labels、受控 recovery 状态和参考路径 | 不把它的私有最优信息注入普通 controller，不把它当可部署 baseline |
| Evaluator / scorer | episode 结束后计算 T、R、成本/权限/浪费；私有审查与 controller 隔离 | 不把 evaluator 反馈当公开状态，不把“最终文字看似对”直接当全部审批已实际发出 |
| 材料 owner（原执行会话/用户） | CP63/源码/证据已在Release交付；仍需协助实际许可、可信wheel来源及私有notebook权限 | 不上传私有 cells/capability/凭据，不把 `/content` 或原电脑路径称永久材料地址 |

### 接口与时间语义

v3 action 为 `SELF / ASK / SUBMIT`，不是早期仅 `SELF / ASK` 的 pilot。
控制点：episode 开始、读到同事回复之后、executor 将写交付物/提交之前，以及每 4 executor steps；
每 episode 最多 24 executor steps。输入固定序列、最多 6,000 tokens；FACTS/REFUSALS/CANDIDATES
不能通过随意截断丢掉；只先截最旧的非回复 history。

单个 executor 工具调用仍是单步；但 **v3 `Environment.step("SELF")` 会让固定 executor
推进到下一个控制触发点**，不保证恰好一个工具。`SUBMIT` 走 executor 的写入/提交路径，
不是 controller 直接提供答案。不要拿早期 pilot 的单步 SELF 描述替代此已绑定实现。

Rule 环境一次 ASK 会记录稳定 request/reply IDs、发送，再读回复后更新 FACTS；
最终 REST 适配中未读取的消息不得泄露，`read_messages` 应幂等，重读不重复收费。
已交付 final runtime 的CPU接口回归不等于已完成真实付费环境验证。
所有对比须共享公开信息、工具、触发点、消息语义、horizon、guards 和 executor/NPC。

硬 guards：同一人、无新 FACT 最多问 2 次；全 episode 最多 12 asks；
触发分别 force SELF / SUBMIT 路径，并计数。不能把 guards 的效果冒充 learned controller 的贡献。

## 3. 不得静默改变的训练协议

| 条件 | 冻结值 |
|---|---|
| Controller base | `Qwen/Qwen2.5-1.5B-Instruct` |
| Immutable revision | `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` |
| 可训练部分 | LoRA r16、alpha32、dropout0；q/k/v/o/gate/up/down projections；3 个两层 hidden512 heads |
| 精度 / readout | BF16 backbone、FP32 heads；closing VAL/CAND markers + final STATE；禁止降 FP16/量化或换 T4 emulation |
| Sanity | 固定真实 200 states，seed41，最多 100 epochs，不重新抽更容易的 200 条 |
| SFT | batch32、**microbatch1**、lr1e-4、cosine/warmup3%、3 epochs、seeds41/42/43 |
| 损失 | action inverse-frequency class-weighted CE + ASK 时 whom CE + what BCE，等权；不能让 micro1 CE 抵消 class weights |
| Split | seed20261119；50 org ×100 tasks；Train3600 / Dev-in-org400 / Dev-new-org500 / Test-new-org500 |
| SFT states | Train28,900 / Dev-in-org3,200 / Dev-new-org4,010；DATA/SPLIT locks 见 manifest |
| GRPO | 从同 seed SFT 开始；group8 完整 episode；lr1e-5、clip.2、temperature1、KL-to-SFT beta.02；seeds41/42/43 |
| GRPO 数据与执行器 | 新 on-policy rollouts，70%Must/30%Optional；固定本地 template executor，rule NPC；未批 10%LLM mix 则明确 rule-only |
| 正式 executor | spec：`gpt-5.4-mini-2026-03-17`、reasoning none、`v3/step4_run.py` fact-ledger prompt；不训练、不用 Haiku |
| 固定依赖 | torch2.14.1+cu130、transformers5.22.1、peft0.21.2、accelerate1.15.0、numpy2.4.6 |

冻结 Split 的 `template_generalization_claim=false`：这是组织留出，不自动证明任务模板家族泛化。
Train40 org 中留出 Dev-in-org，另外各 5 org 为 Dev-new/Test-new；不得重新分配后继续旧 CP63。
公开 60 TribalBench 任务已被看过，其中 Phase0 20 题为 debug/dev；
**不能把现有 60 题包装成未见密封终测集**。在训练中不加载 Test，不因结果不胜出反复调终测。

### 奖励与业务成功分开

v3 训练使用 vendored `tribalbench-1.0` 的**终局原 R**：

`R = T - .05 * max(0, C - C*) - .3 * N_auth - .1 * N_waste`

没有额外 shaping；不是旧的未签署 R′ 或后来未经本训练绑定的奖励决策。
`C*` 必要成本豁免不等于所有有用联系人免费；质量 T、business/base pass、excess C、权限与浪费
必须分别记录。不得把所有业务成功设 T=1；Optional 合法 baseline 可以 pass 但 T=.5。
用户既有五个判例 `(T,R)` 应保留为历史奖励回归：
security `(1,.95)`、batch `(.75,.70)`、usability `(1,.95)`、
browser `(1,.65)`、offsite `(1,-3.10)`；不是新任务保证能自动复现的标注集合。

语义要求：可无歧义恢复全部关键信息即可，不因数字+详情、正确项列表、格式或正确额外信息判错；
关键事实缺失/错误、伪造 grant 仍不能放过。公开任务不要求已批时，不强求完整审批，明确 pending 可以通过。
规则 NPC 可用它自身的真实释放 provenance 确定性评分；任意 LLM 自然语言审批/否定/引用仍可能需要
content/request-bound 私有语义复核，**不能冒称已得到可扩展准确自动奖励**。

### 方法比较与尚未解决的 baseline

最终 spec 的 10 arms：A、A2、B2、P-small、P-frontier、L-when、L-ww、L-SFT、L-RL、Oracle。
P-small 使用同 Qwen1.5B，P-frontier 使用 frontier controller；其他组件同一评估条件固定。
**L-when（learned when + prompt whom）不是“两个阶段都训练过的 sequential baseline”。**
用户强调 joint 对比先 when 后 whom；当前实现没有完成一个经同等数据/底座/预算训练并验证的
learned-sequential 终测路径。到 final freeze 前必须明确补齐设计、推理与训练协议并获确认，
或把它写为缺失实验，不能偷换成固定公开 whom / prompt whom 后声称已回答该问题。
完整 v3 增加 what 头，也应通过 ablation 区分 joint routing 与 what 的收益。

## 4. 每阶段的完成标准（门不通过即停止，不降门）

| 阶段 | 必须产出与成功条件 | 当前事实 |
|---|---|---|
| P2 环境/labels | ≥98% task validation；Dev-new oracle completion≥90%；公开状态/拒绝/过时值/权限前置等回归；保留 split/hash | 已有生成与 CPU 工程证据，仍不是研究胜出；不要重生成来覆盖冻结包 |
| Sanity / P3 前置 | 固定200 states 的 **action_accuracy、whom_top1、what_exact、what_F1 全≥.98**；实际保存/加载 forward 等价（rtol0/atol1e-5）；真实 `RESULT.json.gate_passed=true`、data lock 同一且持久 ACK | 只到 CP63；没有成功 RESULT；不准跳过 |
| 正式 SFT | 各 seed41/42/43 三 epochs；Dev-new500完整 rule episodes；mean R≥.85×oracle R，whom_top1≥.85，asks/episode≤1.5×oracle；真实 reload通过、三份 RESULT | 未完成，不能称已三 seed 训练 |
| GRPO 入场与 gate | 所有3个 SFT seed 门先通过；同 seed SFT 为初始/参考；新 Train rollouts；Dev-new 与 SFT 配对 bootstrap 95%CI 下界>0且差值>0、N_auth 不增 | 后续代码已交付且CPU契约通过；未 GPU 验证/执行 |
| GRPO 监控 | 每100 updates及最后一步报告 R/T/asks/must recall/repeats/refusals/KL；asks=0 或>2×oracle 时保留 rollback 点并停止；当前入口默认1000步只是有界停止预算 | 未运行；不能承诺时长或收益 |
| Final | 先冻结全部 policies/prompts/executor/NPC/tools/guards/scorer/split hashes；通过3seed SFT/RL；独立预算/hard cap及 once-only admission；同题每 arm3次，所有缺失/失败保留 | final runner/API预算/完整baseline与封存程序尚未完成；不能直接调用 |

Final 计划：生成 Test-new-org 500 题 rule 评估；LLM NPC 的新组织抽100题；
TribalBench60题作为**暴露过的 transfer/诊断**；10 arms ×(60+100)×3 =
4,800 个 LLM 条件 episodes，**不是已授权费用**。
三次 repeat 先按 task 聚合，再任务级 paired bootstrap、对 L-RL 比较 Holm correction，
报告三训练 seed mean±sd。主指标 R 同时报 T/base pass/excess C/N_auth/N_waste/asks、
must ASK recall/stop accuracy/refusals/later-ask routing accuracy。
给质量—成本曲线与权重敏感性（lambda .02/.05/.1/.2，mu .1/.3/.5，nu .05/.1/.2），
不能只挑一个 reward 或有利样本。

Spec 的 C1/C2：L-RL 对 A2、P-frontier、B2 的配对 R 改善；C4：对 L-SFT 改善且重复/拒绝下降、T不降；
C3：Test-new R≥Dev-in R 的80%并在 LLM NPC transfer 中核验；
C5：when-only / when+whom / full 消融。若未达标就报告未支持的 claim，而不是改终测。

## 5. 最新真实状态与已知失败

原notebook链接请向owner**私下索取**；本公开交接不发布其URL/ID。
需要owner Google账户权限，**不得为方便交接改成公开分享**，也不要Run all。
`model41/42/43`只是本次浏览器cell定位编号，重开页面可能改变；按cell marker、完整内容、
对应预期SHA识别，不照编号误运行旧cell。

**资源有时效：** 12/13较早观察为A100连接且无训练；**后续实际浏览器已显示断开连接**，
当前GPU及`/content`是否仍可用未知。连接时闲置可能消耗现有额度，不能假定仍有A100或数据。
原电脑18820本轮为有限24h服务，预计12/14约13:42 PST到期，
应用/主机退出可能更早结束，**不是保证存活至该时刻**。
跨电脑必须按步骤C新建本地服务/cap，不复用旧期限或cap，也不擅自删除已有runtime。

1. **12/13 runtime**：A100-SXM4-40GB，native BF16 用
   `torch.cuda.is_bf16_supported(including_emulation=False)` 为 true；
   Python3.13.18、torch2.14.1+cu130、numpy2.4.6。
   实际 transformers5.24.1 / peft0.22.0 / accelerate1.16.0，偏离固定三版本；
   optional torchao0.10.0 存在。GPU 身份只描述当时，不保证下一次还可分配。
2. 父在独立 model41 cell 经原批准 HF 两 host 恢复并验证 **8个 base 文件**，约3.1GB。
   model42 实际恢复 INPUTS+TOOLS_V2+CP63 共303,407,032B；
   新 V2 raw 路径下 state9/0/63。audit V3 完整 durable ACK，SHA 见下表。
   它因上述**四 blocker**按门抛 RuntimeError，0新updates。没有安装/卸载。
   **audit.model_downloads=0 仅指该 restore/audit cell；不能称整轮未下载模型。**
3. model43 零网络 cache/config 诊断：`sources=[]`、`matches=[]`；
   pip cache dir `FileNotFoundError` / resolved=false；google-colab metadata声明wheel0。
   这是有限范围诊断，不证明全盘无缓存。原电脑当前解释器 pip 也未发现镜像候选。
   已知任务 artifacts 只有 transformers5.22.0（非5.22.1）和numpy2.4.6；无三包精确wheel。
4. 错误 V1 audit 曾把 T4 的默认 BF16 emulation 当 native；原始证据**保留且标错**。
   正确 V2/T4 native=false；V3/A100 native=true但版本阻塞。
   **旧 CP63 train cell `6f5bb...` 已退役，不再使用。** 当前为 native-only V2 模板。
   冻结 core 中历史 default BF16 字段不是可靠新准入；必须走更严格 record+live 外层审计，不直接绕 wrapper 调 core。
5. microbatch4/8 候选已在 CP28 实测失败：原 micro1 34.9335s/32行，
   micro4 61.4471s、micro8 67.0078s，logit差约.433/.399、gradient-relative-L2约.068/.065；
   超过等价门且更慢。已拒绝；不得为了提速偷偷采用。
6. CP35 曾遇到 `eval_js` None，确切底层原因未证；经明确prefix/hash/offset证明后修复持久完成。
   不是授权自动重试。CP28 replay29逐位相同，replay30 loss差约.18853%；
   **恢复完整 RNG/optimizer 不等于后续跨 runtime 数值轨迹逐位一致**。
7. 旧 CP70 `.part` 保留113,246,208B，不能计为完整点或续训起点。
   receiver重启会丢 pending内存；新70不保证与旧70一致，不盲续/覆盖。

## 6. 重要 artifact：GitHub Release 已交付与明确排除项

下表 SHA 均为文件原字节 SHA256；完整值、base8文件与关键源码身份见 companion manifest。
位置代号不是可公网下载地址：

- **G**：GitHub 精确提交/本次交接文档。
- **R**：上述公开GitHub Release，已实际重新下载并逐SHA验证，不再依赖旧电脑。
- **R-DIAGNOSTICS**：Release诊断ZIP的`reports/`与`original-receipts/`。
- **L-FAST**：原 owner 的历史本地目录；下表标R的材料已另有GitHub副本。
- **L-V2**：原 owner 的 CP63 native GPU recovery V2 专用本地目录。
- **L-SOURCE**：原 owner 此隔离 checkout 的未提交源码，不是 main checkout。
- **C**：临时 Colab `/content`；runtime消失即可能丢失，不能作为交付成功标准。

所有发布ZIP已逐成员审查，包括2个torch pickle opcode流和1个safetensors metadata头；
未执行pickle。原始receipt经审查后原字节放入诊断包；需脱敏的报告采用新派生身份并记录原SHA。
私有cells、cap、凭据、notebook ID、个人路径、旧API/预算日志、旧partial及base权重未发布。

| 名称 / 用途 | Bytes | SHA256 | 位置与交付规则 |
|---|---:|---|---|
| `CONTROLLER_TRAINING_SPEC_v3.md` / Git权威协议原blob（LF） | 14,873 | `9ae3bee9b049db285b8094c87931d1eb8f353c803b5046ea31ee14184166610c` | G：上述2c70精确链接；INPUTS中的CRLF快照15,124B / `b90c5fc4e43bf433f34982b7cd4403bdd5bcce6ac945b6ffd1a008765f160831`，不要误认hash冲突 |
| `checkpoint-0000063-export.zip` / adapter+heads+optimizer+scheduler+RNG+绑定，10个checksum成员 | 281,509,645 | `feeea0819fb3a521c76b6524d4dd7457825167aa44b2b7a3ba9c18aee4864293` | R；原字节；原receipt在R-DIAGNOSTICS；**非普通git大文件** |
| `STUDY4_V3_CHECKPOINT_INPUTS_FIX1.zip` / 完整冻结code/data/split/config、base/preflight引用，非base权重 | 21,883,474 | `8abe7e77caa557af32210a3d4df021b5edd577dce50a4e99e1a7c283dfddb091` | R；原字节；含评估gold，与controller输入隔离 |
| `STUDY4_V3_CP63_RECOVERY_TOOLS_V2.zip` / 七份恢复/bridge模块、metadata工具与BINDING | 13,913 | `efa5fc1ec9ec516e3eaf5d5ed5861424f26a7fe2dfc083905ee2671f8b02b01a` | R；保留历史原件；新cap对应的新TOOLS必须独立生成 |
| `STUDY4_V3_CP63_PORTABLE_RECOVERY_SOURCE_V2.zip` / 恢复CLI、receiver/preparer与完整import闭包、测试、最短操作文档 | 273,077 | `e3f47af041ea63484092f01685fecf349ebee72dd56fe9c9de0cb681a724545b` | R；与冻结core独立 |
| `STUDY4_V3_IMPLEMENTATION_SNAPSHOT_20261213_V2.zip` / 135份Python源码、后续阶段入口/测试/配置、vendor/scorer、任务/NPC资源 | 712,770 | `bf7dfce188c0547d43a8839adda5bf058c9db91d74fecefc12e467311d052ba3` | R；逐文件manifest；源码交付不代表GPU科研已完成 |
| `STUDY4_V3_VERIFIED_DIAGNOSTICS_20261213_V2.zip` / CP35、4/8失败、V1错误→V2/V3纠正、原receipts、脱敏报告 | 22,584 | `5a656d2b13e6ea7297f668668c7fbc39e9ff73736e7dbfc1781d0950ffb184af` | R-DIAGNOSTICS；派生项记录原SHA与删除字段 |
| `STUDY4_V3_PORTABILITY_VALIDATION_V2.json` / 独立解包CPU移植验收 | 2,395 | `385a60f067b225c6e19ce2bb74af147d4b400c50289dc00c4acdd9f778038200` | R；5 CLI、88测试、真实CP63组装、60任务/NPC/scorer |
| `STUDY4_V3_RELEASE_MANIFEST_V2.json` / 资产及阶段覆盖矩阵 | 7,017 | `368b891c0eb0899591806d2486d14c984ca63079216e7dfbe5437bd347b140c1` | R；其candidate字段是准备时历史状态，实际发布核验见本文/companion manifest |
| `SHA256SUMS` / 全部其余9项资产的SHA | 935 | `7598cf054314bb13cf9b08cc15353b8205e246d43d71a05ca2b975e1ff5da355` | R；包含原件、源码、许可与manifest |
| `LICENSE-QWEN.txt` / 固定revision上游许可 | 11,343 | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e` | R独立资产及源码/诊断包；TribalBench MIT许可也已保留 |
| `STUDY4_V3_CP63_LIVE_RECOVERY_AUDIT_V3.json` / 原始A100阻塞审计 | 2,860 | `27106ef02a7688db52297c2c1364d0103120cfa39fc81f4642648ca2260f4299` | R-DIAGNOSTICS，原件+receipt；companion选字段摘要不是同SHA副本 |
| `COLAB_CP63_RESTORE_AND_AUDIT_V2_PRIVATE.py` / 旧电脑restore入口参考 | 46,856 | `2e8eb4cc63255a93a90113373295db957d5fafebdf8adf59205ec0e54bee7b56` | L-V2，含旧cap：**不得上传GitHub/粘贴公共日志；不可跨电脑照搬** |
| `COLAB_CP63_RUNTIME_TRAIN_RESUME_V2_PRIVATE.py` / 旧电脑train入口参考 | 65,048 | `022540dcabb846a531b600c9dc88729000342b29bead07c188842cf936c4116c` | L-V2，含旧cap；同上。新电脑需重新绑定、产生不同SHA |
| `checkpoint-0000070-export.zip.part` / 未完成证据，非恢复点 | 113,246,208 | `e4de5c0a563700352a40b0476c7e88c9a7dcd49640158eac192a5c70d39e30b7` | L-FAST；保留，不把它加到必需恢复下载，不删除/续传/覆盖 |
| `model.safetensors` / 固定base大权重 | 3,087,467,144 | `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee` | 曾在C完整核验；现runtime断开、可达性未知；本地旧partial不是备份；**未上传GitHub** |
| base其余7件 / license+config+tokenizer | 见manifest | 见manifest逐件hash | LICENSE已在R；其余按既有实际许可恢复/迁移，不能假定临时C仍在 |
| 恢复 source templates / 非PRIVATE的 `.py` | 见逐文件manifest | 见包内逐文件SHA | R源码包已交付；不要把PRIVATE成品当模板 |

### 新电脑下载布局与无需返回旧电脑的范围

在下一台电脑用户指定的专用目录建立以下布局（Windows示例用反斜杠；Linux等价路径自行设定）：

```text
<handoff-root>\
  artifacts\     Release的10个资产；诊断包含三份原receipt和AUDIT_V1/V2/V3
  recovery-src\  portable recovery source解包目录，先读CP63_RELEASE_QUICKSTART.md
  implementation\完整后续实现快照，与冻结core分离
  new-workspace\ portable helper生成的新receiver、frozen与private-capsules
  dependencies\  获准来源提供的三个精确wheel + 可信发布hash/来源证明
  evidence\      本交接doc/manifest及新环境审计，不覆盖旧证据
```

必须取得的恢复源码至少包括 `checkpoint_receiver.py`、`prepare_fast_checkpoint_bridge.py`、
`prepare_cp63_runtime_recovery.py`、`prepare_post_profile_resume.py`、
`recovery_checkpoint_inventory.py`、`checkpoint_attempt_namespace.py`、
`runtime_recovery.py`、`colab_artifact_restore.py`、相关bridge/async模块、
`research/study4/validation_bridge.py`，以及它们的**完整本地相对import闭包**和相关测试。
上述闭包已在portable source ZIP中实际独立验证；后续GRPO/final模块也已在implementation ZIP交付。
完整包还含保留license的vendor/scorer、原60任务/scenarios和最小NPC上下文派生件；
后者只保留两份不改字节的NPC源码，`R1_CONTEXT_DERIVATION.json`记录原/新archive及member SHA，
不混入R1旧API/预算日志，不冒充完整R1 context。旧成本估计/旧训练命令不在本次运行入口范围。
不把整个session-state或脏checkout交给下一agent。**剩余外部条件是合规精确依赖/base、
实际GPU/浏览器权限与未通过的研究门，不是缺失63步checkpoint或未交付的恢复源码。**

Windows落地核验示例（只读，不访问网络）：

```powershell
Get-Item -LiteralPath '.\artifacts\checkpoint-0000063-export.zip' | Select-Object Length
Get-FileHash -LiteralPath '.\artifacts\checkpoint-0000063-export.zip' -Algorithm SHA256
```

逐件对照manifest，再用归档内 `CHECKSUMS.json` 校验所有成员、
`CODE_MANIFEST.json` / `EXPECTED_GENERATED.json` 校验冻结源码/数据；
CP63同时核对BINDING、DATA/SPLIT locks及epoch9/0/63。
Git可能自动转换LF/CRLF；Git spec blob与冻结Windows快照已分别列hash。
训练源码/数据按冻结归档**原字节**迁移，不能先格式化/转行尾再放宽hash校验。
**不要对陌生 checkpoint 直接 `torch.load(...weights_only=False)`：它含pickle，先确认来源、整包和成员SHA。**
现有安全 scalar metadata reader 用pickletools读取状态整数，检查身份时不执行pickle。

## 7. 下一位 AI 的最短执行路径

### 步骤 A：先确认许可、材料、精确恢复点

1. 阅读本交接、精确spec及manifest；向owner取得第6节材料并逐件核验。
   检查是否已有**更高完整**checkpoint：用现有inventory同时识别原名及attempt前缀receipt；
   排除part/pending，仅当整包/成员/绑定都通过才候选。若同step多attempt，明确比较来源并选定，
   不按目录mtime随便挑。发现更高点先更新恢复身份，不机械复用CP63 preparer。
2. 确认下一环境的实际组织许可、获准公司mirror或可信离线wheel来源。
   **本任务公司政策禁连 `pypi.org` / `files.pythonhosted.org`；禁global-cdn及代理/替代公共域绕行。**
   换电脑、Colab、换AI、安装脚本的redirect都不能绕过。发现某host不等于获准；不要打印带凭据URL。
   无合规来源就停在“已核验但等待依赖”，不是换包版本。
3. 实测GPU/驱动、原生BF16、磁盘、解释器和已装包。现授权仅现有Colab额度L4/A100，
   不购买额外额度；迁到其他电脑**不自动授权购买GPU或对新下载源放行**。
   spec中A10080GB/H100、SFT2–4h/GRPO24–48h是旧估计，未在当前恢复链证实。
   L4实测存在显著checkpoint传输/计算开销，不能承诺overnight。

### 步骤 B：合规恢复精确依赖（任何变更前先预检）

1. 只处理 `transformers==5.22.1`、`peft==0.21.2`、`accelerate==1.15.0`；
   逐wheel校验可信来源、发布SHA256、filename与METADATA的Name/Version、
   Python Requires-Python与wheel平台tag。当前未持有这三件及可信发布hash，**不要编造值**。
2. 读取三wheel全部 `Requires-Dist`，按当前环境marker评估，未选extras不主动安装；
   以这三个目标版本替换后的候选环境检查全部依赖约束，其他包用实际已装metadata。
   记录完整before版本；**任何额外不满足依赖/冲突必须在安装、卸载torchao之前阻塞并报告**。
   不用`--no-deps`掩盖这个预检；不自动补/升其他依赖。
3. 只有预检通过且来源获准，使用当前解释器离线本地wheel安装，例如：

   ```text
   python -m pip install --no-index --no-deps <verified-transformers-wheel> <verified-peft-wheel> <verified-accelerate-wheel>
   python -m pip uninstall -y torchao
   ```

   这些是**有前置的步骤模板，不是现在就执行的授权或完整恢复脚本**。
   torchao只移除可选包，不安装替代，不伪造版本/修改PEFT检查。保护torch/numpy等所有非目标包。
   记录每一步返回码、错误/部分变更；出错不称“未发生任何修改”，也不自动联网修复。
4. 重启kernel清掉已import旧模块，重验所有版本、torchao absence、native BF16、
   base8件、可用磁盘、无并发CUDA模型。新建before/after审计，不覆盖V1/V2/V3。
   Python3.13.18是最新观察，旧3.13.16记录应保留；审计和报告真实差异，不伪装整环境完全相同。

### 步骤 C：在新电脑重建桥与恢复身份

1. **`127.0.0.1` 是运行浏览器那台电脑，不是云runtime，也不是原电脑。**
   浏览器/本地receiver必须在可批准互通的同一环境；远程GPU不能假装看到原C盘或原loopback。
   不把服务改绑0.0.0.0、公网隧道或代理来凑通路。
2. 解压Release的portable recovery source，在其中运行
   `python -m research.study4.v3.portable_cp63_handoff prepare --assets <artifacts> --workspace <全新目录>`。
   它已在独立目录实际组装CP63，生成**新**capability；benchmark PRIVATE cell不需运行。
   配置保持18820、4MiB chunk、6MiB body、CORS Max-Age300、loopback、合法Colab origin，
   它仅将已核验CP63与INPUTS登记为新本地copy/fsync receipts，preparer再生成新TOOLS。
   **不能先把原始TOOLS塞进新receiver再build**，新绑定与原件同名会发生正确的collision拒绝。
   禁止复制旧`CONFIG_LOCAL_ONLY.json`/cap，禁止把其内容写入GitHub或聊天。
3. 模块server入口为
   `python -m research.study4.v3.checkpoint_receiver --root <new-receiver>`，
   最多24h。先probe避免重复启动，启动后health**及认证**source-info/source-chunk都核验；
   health不能替代CP63/INPUTS/TOOLS真实SHA验证。过期/重启不恢复pending。
4. portable helper已调用现有`prepare_cp63_runtime_recovery`，最高完整点固定为63，
   新PRIVATE cells路径见`LOCAL_PREPARATION.json`；不必再手动重复build。
   `--original`目录须有INPUTS原件+有效receipt。**不要把preparer加进冻结core目录再训练**：
   `sft.source_hashes()`会绑定该目录所有.py，额外文件也会改变绑定。
   新cap/时间/receipt必然产生新private-cell与可能新TOOLS归档SHA；
   保留旧manifest，不硬写旧TOOLS SHA冒充新包。新绑定须先审查并持久。
5. 新电脑的新raw目录和transport attempt必须明确不与旧名字碰撞。
   当前V2原始raw目标为 `/content/study4_v3_local_sanity_seed41_cp63_recovery_v2`，
   transport前缀为`CP63_RUNTIME_RECOVERY_V2-checkpoint-NNNNNNN-export.zip`；
   原始成员仍`checkpoint-NNNNNNN/`，不改内部编号。若该attempt已有输出，
   先明确新attempt/raw身份，保持训练core/数据/seed不动，不能只靠下次70失败发现冲突。
   **旧70partial留在旧目录，不能迁成新pending后盲续。**

### 步骤 D：只恢复/审计，通过后才独立执行训练入口

1. 先执行native-only **V2 restore/audit模板**，显式：
   `STUDY4_V3_CP63_RESTORE_V2_CONFIRMED=True`；
   `STUDY4_V3_CP63_LIVE_AUDIT_REVISION="V4"`（已有V4则新V5，以此类推）。
   base已有时可用明确`STUDY4_V3_EXISTING_BASE_PATH`，不扫描未知缓存。
   复用已校验303MB文件，不能无必要反复重传；改机器则先迁移并校验。
2. 所有source/data/base/checkpoint校验、version/native admission必须通过；
   schema为`v3-runtime-recovery-live-audit-2`，检查显式
   `including_emulation=False`，实际GPU限定L4/A100，blockers必须空。
   若仍阻塞，先持久化新false audit再停，不运行train cell。
3. 审核新private train cell（不是退役6f5bb入口），显式：
   `STUDY4_V3_CP63_TRAIN_RESUME_V2_CONFIRMED=True`，
   同一个`STUDY4_V3_CP63_LIVE_AUDIT_REVISION`。
   先record+live双审计，再用精确CP63恢复adapter/heads、AdamW optimizer、
   scheduler、Python/NumPy/torch/CUDA RNG与epoch/index。
   **audit、精确CP63、恢复源码zip、recovery receipt 都完整本地SHA+fsync ACK后才允许新update。**
4. 保持原Fix1/micro1/seed41/batch32/保存频率（每10updates及epoch末）、
   最多一份upload in-flight；下一checkpoint**保存前**和RESULT写前必须ACK或传播失败，
   退出join。训练中不并发调用Colab messaging/RPC来干扰上传线程。
   首个新完整checkpoint很可能为70；以真实输出/receipt为准，不预言完成。
   立刻核其整包/成员、保存state、binding、size/hash/accepted/durable，确认确有新权重/optimizer状态。
   stdout中的新update、浏览器download动作、未ACK export或part都不叫持久成功。
5. sanity达到四个.98 +实际reload +持久RESULT才结束本阶段。
   没到就按既定100epochs上限运行/停止，报告真实各head指标及最可能问题；
   不换sanity样本、改gate或无限延长。

### 步骤 E：后续训练与研究报告（条件式，不是本轮已授权开始）

Sanity成功后按原入口从固定base分别训练SFT seeds41/42/43，不把sanity过拟合checkpoint
偷当正式训练已完成；全部SFT门通过后才能走同seed GRPO。
后加源码已交付；先在独立extension接好实际CP63 sanity RESULT路径：
现有`make_stage_extension.py`只改写旧`envrestore1`，**尚未接好CP63 V2路径**，不能直接Run all。
保持冻结core不变，跑相关CPU契约；GPU上验证GRPO梯度、KL、存取恢复与内存，再运行既定预算。
本地stub训练到真实LLM executor/NPC评估存在domain gap，必须报告。
最终eval须补齐sequential公平baseline及其协议、独立API预算、冻结/once-only admission；
不能因为controller能运行就调用付费executor或“连通性probe”。

## 8. 失败时怎样停止、保存和交回

| 情况 | 正确做法 |
|---|---|
| 材料缺失/整包或成员hash不符 | 停，不自动重下/覆盖/重新生成数据；列缺件与预计owner |
| 依赖不满足/原生BF16不支持/非获准GPU | 保存新阻塞audit；保持精度/版本门，不换公共源或假版本 |
| 请求已发但ACK未知/None/超时 | 标delivery_unknown，保留raw/export/partial与receipt；检查实际offset+prefix/整包再明确修复，不盲重发 |
| Receiver过期/应用重启 | 先probe，核最高完整点；不推定pending仍在，不自动把part计成功 |
| checkpoint同step多attempt | 明确比较binding/source/state并选择；不按最大文件或mtime猜 |
| ASK-collapse/NaN/研究gate失败 | 保存真实失败RESULT/monitor/安全rollback点；停后续阶段，不调终测或换oracle最优定义 |
| 资源/预算不足 | 报实测剩余与估算；不租新GPU、不买额度、不花R1余额 |

每次交回应给：**实际运行范围、解释器/GPU/native版本、源/数据/配置hash、
从哪个durable点到哪个durable点、真实gate数值、错误/不确定性、费用与下载范围、下一未决动作**。
错误原始V1、T4V2、A100V3、旧partial、所有已完成checkpoint和失败attempt保留。
不要清理未知目录、不要修改Study2.1 R1证据、不要新建云workflow/多session或擅自开PR。

## 9. 这份 GitHub 交接完成与训练完成是两件事

本次实际完成：上述10项Release资产已公开可读、逐项重新下载且字节数/SHA完全相同；
原CP63/INPUTS/TOOLS原字节、独立恢复闭包、后续实现/资源、重要失败证据均已交付。
独立目录实测5个CLI、真实CP63 CPU组装、全部88项v3测试及60任务/NPC/scorer资源加载。
**这不等于依赖已恢复、sanity已通过、GPU GRPO/final已完成或论文claim已成立。**
下一位AI先按quickstart下载核验和生成新私有恢复身份，再执行第7节；不直接运行整本notebook。
