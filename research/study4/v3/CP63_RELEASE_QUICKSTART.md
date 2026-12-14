# Study4 v3：跨电脑恢复 CP63

这是**已持久保存的 sanity 第 63 步**，不是正式 SFT 模型或成功的研究结果。原始状态为 seed=41、epoch=9、next_index=0、updates=63；sanity 四项 ≥0.98 和 reload/RESULT 门尚未通过。没有必要因为换电脑而从零训练。

**[完整迁移材料已在GitHub Release发布](https://github.com/Shuboya1030/multiuseragent/releases/tag/study4-v3-cp63-handoff-20261213)，10项资产均已实际重新下载、逐SHA相同。** 权威协议为 commit `2c70abf6de9d6ce2b0e507d32b055651d2ccc56c` 的 `CONTROLLER_TRAINING_SPEC_v3.md`。完整角色、奖励、预算、验收解释见同目录 `AGENT_HANDOFF_CP63_20261213.md`；ZIP内文档是发布前历史快照，最终交付状态以本仓库文档为准。

## 开始前的五个停止条件

1. 收齐原始三个 ZIP，并通过下述只读 verify。缺失或 SHA 不同即停，不以重训代替找回材料。
2. 确认新电脑和 Colab 的实际组织许可。换电脑、代理、公共镜像不能规避公司软件源限制；发布包不授权 PyPI、付费 API、GPU 购买或新模型下载。
3. 不复制旧电脑的 capability、私有 cell、localhost 地址有效期或 notebook ID。向 owner 私下索取 notebook Google 权限，不能公开分享、不能 Run all；按 marker/内容和 SHA 识别 cell，不能依赖易变的 model 编号。
4. 最后观察的 Colab 已断开连接，`/content` 是否仍存在未知；不能假定 A100、额度或文件仍可用。不要为检查材料擅自分配 GPU或删除旧 runtime。
5. 不把 implementation snapshot 覆盖到冻结 INPUTS。冻结训练器会校验源码、模型 revision、数据、精度、seed、batch 和 checkpoint binding。

## 下载与只读核验

Release 中必须有：

| 资产 | 作用 |
|---|---|
| `checkpoint-0000063-export.zip` | 原字节 adapter、三个 head、optimizer/scheduler/RNG、state、binding/checksums |
| `STUDY4_V3_CHECKPOINT_INPUTS_FIX1.zip` | 原字节冻结源码、数据、split、锁、base 文件引用 |
| `STUDY4_V3_CP63_RECOVERY_TOOLS_V2.zip` | 原字节历史恢复工具及绑定；保留原件，不直接复制到新 receiver |
| `STUDY4_V3_CP63_PORTABLE_RECOVERY_SOURCE_V*.zip` | 无 secret 的恢复源码及完整本地 import 闭包 |
| `STUDY4_V3_IMPLEMENTATION_SNAPSHOT_20261213_V*.zip` | 后续 SFT/GRPO/final 实现、测试、配置、scorer/vendor 和必要 NPC/task 资源 |
| `STUDY4_V3_VERIFIED_DIAGNOSTICS_20261213_V*.zip` | 原始或显式脱敏派生的真实审计、失败和 receipt 证据 |

通过 GitHub Release 页面下载到 `cp63-assets`。源码 ZIP 的 `BUNDLE_MANIFEST.json` 列出每个文件的字节数和 SHA；发布资产清单应列出每个 ZIP 的 SHA。校验 SHA，不依靠文件名、下载成功提示或旧 receipt 推断正确性。

先将 **portable recovery source** 解压到 `recovery-code`，不要解压到旧 checkout 上。在其中运行：

Windows PowerShell：

```powershell
python -m research.study4.v3.portable_cp63_handoff verify --assets ..\cp63-assets
python -m research.study4.v3.portable_cp63_handoff prepare --assets ..\cp63-assets --workspace ..\new-cp63-workspace
python -m research.study4.v3.recovery_checkpoint_inventory --root ..\new-cp63-workspace\receiver
```

Mac/Linux：

```sh
python3 -m research.study4.v3.portable_cp63_handoff verify --assets ../cp63-assets
python3 -m research.study4.v3.portable_cp63_handoff prepare --assets ../cp63-assets --workspace ../new-cp63-workspace
python3 -m research.study4.v3.recovery_checkpoint_inventory --root ../new-cp63-workspace/receiver
```

以上操作仅需 Python 标准库，零安装、零外网、零 GPU、零训练；静态读取 pickle opcode，不执行 `.pt` pickle。Windows helper 使用扩展路径处理深层冻结数据目录。

`prepare` 必须使用不存在的新 workspace；已有目录、旧 partial 或同一步多 attempt 不得盲目复用。它生成新 capability 和私有 capsule、新本地 fsync/SHA receipt（不是伪造历史 ACK），重新生成新 TOOLS binding，并保持发布的原始 TOOLS ZIP 不变。`LOCAL_PREPARATION.json` 给出新 receiver、冻结目录和两个私有 capsule 的位置。

## 本地接收和 Colab 审计

在同一 recovery-code 目录启动 receiver；它仅绑定 loopback，24 小时是进程上限而非可用性保证：

```powershell
python -m research.study4.v3.checkpoint_receiver --root ..\new-cp63-workspace\receiver
```

Mac/Linux 使用 `python3` 和 `../new-cp63-workspace/receiver`。端口 18820 被占用即停，不连接旧服务或擅改绑定。保持该终端运行；接收必须是新电脑浏览器可达的新 loopback 服务，不能照搬旧电脑的地址/capability。

只在 owner 授权的浏览器/Colab 里私下载入新生成的 `COLAB_CP63_RESTORE_AND_AUDIT_V2_PRIVATE.py`，**先设置**：

```python
STUDY4_V3_CP63_LIVE_AUDIT_REVISION = "V4"
STUDY4_V3_CP63_RESTORE_V2_CONFIRMED = True
```

同一新 revision 必须供审计和恢复训练 cell 使用；若 V4 已存在，采用后续 revision，不覆盖 V1/V2/V3 或既有 V4。先 restore/audit，不先执行 train cell。没有通过审计，不得训练。

当前依赖阻塞为 transformers **5.22.1**、peft **0.21.2**、accelerate **1.15.0**；原实际环境已漂移到 5.24.1/0.22.0/1.16.0，另有可选 torchao 0.10.0。恢复前解析精确 wheel 的 METADATA、依赖/marker、官方来源与 SHA；任何额外不满足依赖即在安装/卸载前停。经实际许可后才能本地 wheel `--no-index --no-deps` 安装三包，torchao 只卸载，不装替代；不自动改变 torch/numpy。重启 kernel 后重新做真实 native BF16、base8文件、固定源码/数据/checkpoint 审计；必须 `including_emulation=False`，T4 仿真结果不能冒充 native。

base 权重不在发布包。固定 Qwen revision 和八文件 SHA 在原 INPUTS 的 base reference 中；只走实际已获准的原 HF 路径或 owner 合规离线迁移，迁移包不新增下载许可。附带 Qwen LICENSE 与 TribalBench MIT LICENSE，不修改原 checkpoint。

## 真正恢复训练及后续阶段

只有 native 审计、精确依赖/base/source/data binding 和新 receiver 实际接收均通过后，才可显式设置 `STUDY4_V3_CP63_TRAIN_RESUME_V2_CONFIRMED=True` 并执行新生成的 `COLAB_CP63_RUNTIME_TRAIN_RESUME_V2_PRIVATE.py`。它恢复 optimizer、scheduler、RNG 和 cursor，不是只载入 adapter 重开。

第一项验收是**首个新完整 checkpoint 及其本地 durable ACK、整包 SHA、成员 checksum、状态推进**。随后始终只允许一个 in-flight 上传，ACK/error barrier 在下一次 checkpoint 保存/RESULT 写入前结束，退出前 join。不得跳过上传失败继续训练。新的 attempt checkpoint 用当前 `recovery_checkpoint_inventory`；旧 PowerShell observer 只认识原始命名，不能可靠监控新前缀。同一步多个候选必须显式选定。

通过真实 sanity gate + durable RESULT 后，才依协议推进 seeds 41/42/43 SFT，再 GRPO，再 final。后续源码快照不等于阶段已跑通：

| 能力/材料 | 包内位置 | 仍需满足 |
|---|---|---|
| CP63 精确恢复 | portable recovery source + 三原始 ZIP | 合规精确依赖、native GPU、base、浏览器接收和 V4 审计 |
| 正式三 seed SFT | 冻结 INPUTS + snapshot `v3/controller/sft.py`、`colab_local_stages.py` | sanity 实测通过；每 seed Dev 与 reload 门 |
| GRPO | snapshot `v3/controller/grpo.py`、`statistics.py`、stage entry/tests | 三 SFT 均通过；同 seed 起点、on-policy group8、Dev CI/安全停止条件 |
| Final executor/NPC/prompted controller | snapshot `v3/final_*.py`、`prompted_controller.py`、evaluation/modules；必要 R1 tasks/NPC resources | 固定真实执行器和 NPC 的获准运行预算、正式 gate/held-out 纪律；完整 learned sequential baseline 尚非完成状态 |
| 真实失败/纠正链 | diagnostics ZIP 的 `reports/`、`original-receipts/` | 按原始/脱敏派生身份区分；不是本次新训练或新 live audit |

`make_stage_extension.py` 现有路径改写只覆盖旧 `envrestore1`，**未完成 CP63 V2 sanity RESULT 路径接线**。推进后续 stage 前在独立 extension 适配实际 RESULT，保持冻结 core 不变，重新跑相应 CPU 契约测试；不能直接 Run all。

snapshot 内 `research/study2/results/r1_2026_11_02/archives/context.zip` 是显式派生的最小 NPC 上下文，只保留两个未改的公开源码 member；其新 archive SHA、原 archive SHA 和逐 member SHA 在 `R1_CONTEXT_DERIVATION.json`。它不是完整 R1 历史档案。原 R1 API 日志、预算、旧命令的成本估计输入未复制；不要运行这些历史命令作为新训练入口。

## 明确不上传的内容

capability、credential、私有 cell、私人 notebook ID/账号信息、个人绝对路径；重复旧 checkpoint、CP70 partial；3GB base；错误版本 wheel；旧 API/预算日志、无关会话。它们不是恢复 CP63 所需的缺失源码。所有科研结论仍未完成；R1 异质旧轨迹不能冒充有 behavior probability 的随机 offline-RL 数据，查看过的 toy/60题不能冒充密封终测集。
