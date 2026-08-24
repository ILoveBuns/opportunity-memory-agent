# GOAI 半决赛候选演示脚本（目标 3:50）

> 状态边界：本脚本是提前准备的候选材料，不表示已经入围。全程只使用明确标注的
> 合成数据，不展示邮箱、Cookie、Token、身份资料或未经授权的真实业务数据。

## 0:00–0:25｜问题与诚实边界

打开零凭据仪表盘，先指向 `SYNTHETIC DEMO · IN-MEMORY`。

> 竞赛、赏金、资助和销售机会会持续数周。真正困难的不是生成一句建议，而是记住
> 每次审核、阻塞和截止变化，避免遗漏或重复动作。这个演示证明控制平面行为，不
> 冒充客户、收入、生产部署或外部消息送达。

## 0:25–0:55｜长期记忆与可解释排序

先展示 `assets/goai-semifinal-architecture.svg`，指出 Gemini 只生成 advisory brief，
确定性排序、人工审批和 SHA-256 verifier 掌握权威边界。随后展示两个合成机会和
ranked action queue；指出六小时截止项排在更高奖金但更远的
事项之前。追加 blocker，再追加 progress 解除阻塞，打开 timeline。

> 每次状态变化只追加事件，不覆盖旧事实。排序由截止压力、奖励、置信度和状态共同
> 决定；阻塞解除后，机会回到 active 并立即恢复下一步，而不是丢失上下文。

## 0:55–1:50｜计划、人工审批、执行、验证、回写

在 `Approval-gated execution loop` 中使用合成 evidence：

1. 点击 `Plan check`，展示 receipt 中只有 SHA-256 和字节数，没有 evidence 原文。
2. 再次提交同一输入，说明稳定幂等键返回同一 execution，不增加重复 memory event。
3. 点击 `Approve bounded action`，强调高风险边界必须由人确认。
4. 点击 `Run and record result`，展示 `succeeded` 和回写后的 timeline。

> Gemini 可以形成简报，但不能替代确定性校验和人工批准。哈希不匹配会进入 failed
> 和 blocked，不能被流畅文案解释成成功。

## 1:50–2:35｜通知意图去重与隐私边界

在 `Deduplicated notification intent` 中记录一条 `in_app` 提醒意图，然后用相同
渠道、去重键和内容再次提交；展示 receipt ID 不变。保持同一键但修改内容，展示
`409` 冲突。

> 系统只记录提醒意图，不发送也不声称外部消息已经送达。数据库只保存内容摘要和
> 字节数。同一提醒安全重试不会重复记录，同键不同内容则失败关闭。

## 2:35–3:15｜机器可读合成基准

运行：

```bash
PYTHONPATH=.:.deps python3 scripts/run_semifinal_benchmark.py
```

依次指向：

- `urgent_deadline_ranked_first: true`
- `blocked_case_recovered_to_active: true`
- 两次 execution attempts 只有一个 unique plan
- 三次 notification attempts 只有一个 unique intent，且一个冲突被拒绝
- raw evidence 与 notification content 均不在 receipt 中
- 顶层 `passed: true`

> 这是合成 benchmark，证明测量方法和代码行为，不是业务提升比例。连续运行会生成
> 字节完全一致的 JSON receipt。

## 3:15–3:40｜可复现交付

展示测试结果、候选 manifest 和源码目录。

> 全量测试覆盖仪表盘、排序、Gemini 输入边界、事件溯源、审批执行、失败关闭、
> 幂等计划、通知去重和 benchmark。候选包绑定 source commit、测试结果、脚本与
> receipt 哈希；初赛冻结包保持不变。

## 3:40–3:50｜收束

> Opportunity Memory Agent 不是替用户跨过身份和付款边界，而是让长期机会流程在
> 每次等待、失败和恢复后仍有证据、有顺序、可安全继续。

## 录制核对

- 最终视频不超过 4:00，单段连续录制，不拼接伪造成功结果。
- 画面始终保留 synthetic disclosure；所有示例名称和内容均为虚构。
- 不打开真实邮箱、平台账号、浏览器历史或系统凭据页面。
- 录制使用的 commit、测试输出、benchmark receipt 和候选包 manifest 完全一致。
- 架构图中的组件名称、持久化边界和“不声称外部送达”与当前代码一致。
- 如真实 Gemini、CockroachDB 或云部署未在镜头内成功验证，不作对应运行声明。
