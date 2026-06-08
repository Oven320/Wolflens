# WolfLens 简历与面试材料

## 1. 简历一行版（40 字以内）

开发狼人杀 LLM 复盘 Agent，支持证据链、人类反馈与偏好记忆。

## 2. 简历两行版（80-120 字）

构建 WolfLens：基于 Python / Streamlit / Pydantic / DeepSeek 的狼人杀阶段化复盘工具。实现自然语言事件抽取、可视化人工修正、玩家证据包、双 Agent 建议生成，以及 ERPM 证据约束偏好记忆，让用户修改建议后可在后续相似场景中复用表达偏好。

## 3. 项目经历版（150-220 字）

WolfLens 是一个 Human-in-the-loop Werewolf Review Agent 原型，用于把狼人杀对局文本转化为可修正事件、阶段可见信息和证据链复盘建议。我负责设计并实现 Python / Streamlit 主流程、Pydantic schema、可视化修正页、DeepSeek 双 Agent 输出层和本地记忆模块。项目引入 Player Evidence Bundle 防止个人建议换名模板，并实现 ERPM：用户直接改写建议后，系统将其提炼为带 evidence guard 的 Preference Reflection Card，后续相似场景只用于表达适配，不改变证据、身份判断或风险等级。项目支持无 API fallback，并用 pytest 覆盖解析、反馈、证据保留和建议多样性。

## 4. 面试 1 分钟介绍

WolfLens 是我做的一个狼人杀复盘工具。它不是让 AI 去玩狼人杀，而是帮助玩家复盘一局游戏：先把自然语言聊天记录解析成发言、投票、夜晚结果和放逐事件，再让用户在可视化页面校准这些事件，最后生成带证据链的复盘建议。

我比较关注两个问题：第一，复盘不能偷看未来信息，所以项目里有阶段可见信息的设计；第二，LLM 输出容易像模板，所以我把每个玩家先整理成独立 Evidence Bundle，再用 ReasoningAgent 做证据约束推理，用 AlignmentAgent 改写成更自然的狼人杀话术。

最近我还做了 ERPM 偏好记忆：用户可以直接改系统建议，选择是否记住这种改法。系统会把改法提炼成可撤回的偏好卡，后续相似场景只影响表达，不改变证据和身份判断。

## 5. 面试 3 分钟介绍

WolfLens 的出发点是狼人杀复盘很难做。真实对局记录通常是长聊天文本，里面混着发言、投票、夜晚结果、身份声明和赛后评论。人类复盘还很容易事后诸葛，知道最终身份后再回头评价前面的操作。普通 LLM 总结可以给结论，但经常缺少证据链，也不方便用户纠错。

所以我把 WolfLens 设计成一个 Human-in-the-loop Werewolf Review Agent。主流程是：用户输入对局文本，系统做阶段化事件解析，用户在可视化修正页检查玩家、发言、投票和死亡结果，然后输出阶段化复盘建议。核心原则是结论必须能追溯到 event_id 和 evidence_id。

架构上，我没有做重型的多玩家 LLM 模拟，而是做了结构化复盘 pipeline。解析层负责抽取事件；状态层负责阶段可见信息；UI 层负责人工修正；报告层负责证据链和建议；ReviewAgent 层把推理和表达分开：ReasoningAgent 只做证据约束推理，AlignmentAgent 只做人类复盘语言改写。

项目里我认为最有价值的点有三个。第一是 visible_events，避免用未来信息评价过去。第二是 Player Evidence Bundle，每个玩家都有自己的发言、票型、受压、冲突和证据包，避免建议变成换名字模板。第三是 ERPM，也就是 Evidence-grounded Reflective Preference Memory。用户可以直接改系统建议，如果选择记住，系统会提炼成偏好反思卡，后续相似场景检索使用。但偏好只改变表达，不改变 evidence_ids、risk_level 或身份判断。

当前项目是一个可运行的工程原型，适合做 demo 或本科研究 poster。它还不是成熟论文贡献；如果继续做研究，需要补数据集、baseline、消融实验和用户实验。

## 6. 尖锐问题与回答

### Q1：这和普通 LLM 总结有什么区别？

普通 LLM 总结通常直接读整段文本并输出结论。WolfLens 会先抽取结构化事件，再让用户修正，最后用 evidence_id 约束报告。它强调阶段可见信息、证据追溯和人工校准，而不是一次性总结。

### Q2：为什么不用 RLHF / DPO？

完整 RLHF / DPO 需要大量偏好数据、reward model 或训练流程，当前项目规模不适合。WolfLens 做的是 inference-time feedback memory：用户改写建议后，系统把它保存为可撤回的偏好卡，后续作为 style hint 使用，不训练模型参数。

### Q3：你的创新到底是什么？

不是发明新的大模型算法，而是把几个思想场景适配到狼人杀复盘：visible_events 防偷看未来、Player Evidence Bundle 防模板化、ERPM 把用户改写建议转成证据约束偏好记忆。

### Q4：为什么狼人杀适合作为场景？

狼人杀天然是不完全信息、多智能体、语言推理和信念更新场景。玩家的发言、投票和身份声明会互相影响，而且复盘时必须区分“当时知道什么”和“后来知道什么”。

### Q5：怎么保证不偷看未来？

UI 阶段页通过 `visible_events` 思路只展示当前阶段及之前的公开事件。夜晚阶段默认只展示公开死亡 / 公开结果，不展示私人行动。完整报告如果使用全量事件，需要明确标记为事后复盘。

### Q6：怎么保证偏好不污染证据？

ERPM 的 evidence guard 明确限制偏好不能新增 evidence_id、不能改变 risk_level、不能改变身份判断、不能影响 visible_events，也不能写入玩家画像事实。偏好只用于语言表达和追问方式。

### Q7：玩家画像会不会过度推断？

项目里只能叫“游戏风格 / 策略画像”，只基于已保存对局中的可观察行为。样本不足时提示“样本不足”，不能推断现实人格、智商、恶意或心理动机。

### Q8：如果 LLM 输出错了怎么办？

首先 LLM 输出要经过 schema 校验；如果 JSON 无效或出现未知玩家 / 未知 evidence_id，会 fallback。其次用户可以在 UI 中修正事件和建议。最后报告中的关键判断必须能回到 evidence_id。

### Q9：这能不能发论文？

当前更像本科研究原型或 workshop demo，有清晰问题和可运行系统，但还不能直接说成熟论文贡献。若要发论文，需要标准数据集、baseline、消融实验、用户实验和长期反馈日志。

### Q10：下一步怎么验证有效？

我会做三组 baseline：无 LLM、无 Evidence Bundle、无 ERPM，对比完整 WolfLens。指标包括建议修改率、template_score、diversity_score、evidence_preservation_rate、用户满意度和偏好命中率。

