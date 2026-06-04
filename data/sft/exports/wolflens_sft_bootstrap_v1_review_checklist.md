# WolfLens Bootstrap v1 SFT 人工审核清单

- 总条数：30
- 覆盖 game_id：10
- 覆盖 selected_player：7
- 好人胜样本：15
- 狼人胜样本：15
- 无警长样本禁用词问题：无

## 覆盖 Game ID

- `boot_v1_001_6p_standard_good_win`
- `boot_v1_002_6p_standard_wolf_win`
- `boot_v1_003_9p_standard_good_win`
- `boot_v1_004_9p_standard_wolf_win`
- `boot_v1_005_12p_standard_good_win`
- `boot_v1_006_12p_standard_wolf_win`
- `boot_v1_007_12p_white_wolf_king_good_win`
- `boot_v1_008_12p_white_wolf_king_wolf_win`
- `boot_v1_009_8p_kill_all_good_win`
- `boot_v1_010_10p_kill_all_wolf_win`

## 覆盖 Selected Player

- `P1`
- `P2`
- `P3`
- `P4`
- `P5`
- `P6`
- `P7`

## 逐条审核

### 01. boot_v1_001_6p_standard_good_win · P1 · P1 两天都有发言和投票：D1 表水后投 P4，同时被 P4 反投；D2 说明先看发言和行动不一致的人，再投 P2，同时被 P2...

- game_id：`boot_v1_001_6p_standard_good_win`
- selected_player：`P1`
- board_config：6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 02. boot_v1_001_6p_standard_good_win · P2 · P2 D1 收束说先处理 P4，并投 P4；D2 又补充判断标准，但实际投 P1，最终被 P1、P3、P6 多数票放逐。

- game_id：`boot_v1_001_6p_standard_good_win`
- selected_player：`P2`
- board_config：6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 03. boot_v1_001_6p_standard_good_win · P5 · P5 只有 D1 一次公开发言，提出先处理发言和行动不一致的人，并投 P4；随后 N1 夜里死亡。

- game_id：`boot_v1_001_6p_standard_good_win`
- selected_player：`P5`
- board_config：6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 04. boot_v1_002_6p_standard_wolf_win · P1 · P1 D1 末置位讨论技能牌是否该跳，认为只有能改变轮次的信息才值得公开；投票时 P1 投 P2，随后 N1 夜里死亡。

- game_id：`boot_v1_002_6p_standard_wolf_win`
- selected_player：`P1`
- board_config：6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 05. boot_v1_002_6p_standard_wolf_win · P2 · P2 D1 第一位发言打 P4，并投 P4；同时 P1、P4 都投 P2。D2 P2 又第一位发言打 P3，并投 P3，推动到第...

- game_id：`boot_v1_002_6p_standard_wolf_win`
- selected_player：`P2`
- board_config：6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 06. boot_v1_002_6p_standard_wolf_win · P3 · P3 两天都在提醒倒钩风险，D1 投 P4，D2 转投 P2，但第二天被 P2、P5、P6 集中放逐。

- game_id：`boot_v1_002_6p_standard_wolf_win`
- selected_player：`P3`
- board_config：6人标准局：预言家、守卫、2狼人、2平民；屠边；无警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 07. boot_v1_003_9p_standard_good_win · P1 · P1 警上跳预言家并当选警长，D1 末置位表示更认公开起跳和安排更完整的一边，随后投 P7；夜里 P1 死亡并移交警徽。

- game_id：`boot_v1_003_9p_standard_good_win`
- selected_player：`P1`
- board_config：9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 08. boot_v1_003_9p_standard_good_win · P2 · P2 连续三天前置发言给出狼坑判断，D1 投 P1，D2、D3 都投 P6，最终 D3 被 P5 点名要求解释上一轮为什么转移压...

- game_id：`boot_v1_003_9p_standard_good_win`
- selected_player：`P2`
- board_config：9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 09. boot_v1_003_9p_standard_good_win · P5 · P5 警上参与对跳信息，白天三轮都存活发言并连续投中出局位：D1 投 P7，D2 投 P8，D3 投 P2。

- game_id：`boot_v1_003_9p_standard_good_win`
- selected_player：`P5`
- board_config：9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 10. boot_v1_004_9p_standard_wolf_win · P1 · P1 警上跳预言家并当选警长，D1 末置位发言后投 P3；P2、P3 投 P1，随后夜里 P1 死亡并移交警徽。

- game_id：`boot_v1_004_9p_standard_wolf_win`
- selected_player：`P1`
- board_config：9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 11. boot_v1_004_9p_standard_wolf_win · P2 · P2 连续三天第一位发言给出狼坑判断：D1 打 P3，D2 打 P6，D3 打 P9；投票也从 P1 转到 P6，再转到 P9。

- game_id：`boot_v1_004_9p_standard_wolf_win`
- selected_player：`P2`
- board_config：9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 12. boot_v1_004_9p_standard_wolf_win · P5 · P5 D1 被点名后表水并投 P3，D2 明确要求 P6 解释上一轮为什么转移压力并投 P6，随后 N2 夜里死亡。

- game_id：`boot_v1_004_9p_standard_wolf_win`
- selected_player：`P5`
- board_config：9人预女猎：预言家、女巫、猎人、3狼人、3平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 13. boot_v1_005_12p_standard_good_win · P2 · P2 警上跳预言家并当选警长，D1 末置位表示接金水也不能躺赢，投 P5；但 D1 同时被 P1、P3、P5 投票反打，D2 又...

- game_id：`boot_v1_005_12p_standard_good_win`
- selected_player：`P2`
- board_config：12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 14. boot_v1_005_12p_standard_good_win · P4 · P4 D1、D2 都以被打点后的反问方式要求比较验人心路和后续轮次；D1 投 P5，D2 投 P8；D3 则提醒如果末置位突然统...

- game_id：`boot_v1_005_12p_standard_good_win`
- selected_player：`P4`
- board_config：12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 15. boot_v1_005_12p_standard_good_win · P3 · P3 D1、D2 都提醒倒钩风险，D1 投 P2，D2 转投 P8，随后 N2 夜里死亡。

- game_id：`boot_v1_005_12p_standard_good_win`
- selected_player：`P3`
- board_config：12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 16. boot_v1_006_12p_standard_wolf_win · P2 · P2 警上跳预言家并当选警长，D1 末置位发言说自己接金水也要交站边理由，随后投 P6；但 D1 同时被 P1、P3、P6 三票...

- game_id：`boot_v1_006_12p_standard_wolf_win`
- selected_player：`P2`
- board_config：12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 17. boot_v1_006_12p_standard_wolf_win · P4 · P4 D1 反问验人心路并投 P6，D2 提醒末置位统一打 P1 的集体施压风险但自己也投 P1，D3 又解释先看发言和行动不一...

- game_id：`boot_v1_006_12p_standard_wolf_win`
- selected_player：`P4`
- board_config：12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 18. boot_v1_006_12p_standard_wolf_win · P3 · P3 只有 D1 一次公开发言，提醒倒钩风险，并在投票中投 P2；随后 N1 夜里死亡，后续没有继续发言或投票。

- game_id：`boot_v1_006_12p_standard_wolf_win`
- selected_player：`P3`
- board_config：12人标准局：预言家、女巫、猎人、守卫、4狼人、4平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 19. boot_v1_007_12p_white_wolf_king_good_win · P3 · P3 在白狼王守卫局里 D1、D2 都提醒倒钩风险，D1 投 P2，D2 转投 P11，随后 N2 夜里死亡。

- game_id：`boot_v1_007_12p_white_wolf_king_good_win`
- selected_player：`P3`
- board_config：12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 20. boot_v1_007_12p_white_wolf_king_good_win · P6 · P6 D1 作为中后置位收束时说今天先处理 P6、明天查顺水推舟的人；投票时自己投 P2，但 P2、P4、P5 等多人投 P6，...

- game_id：`boot_v1_007_12p_white_wolf_king_good_win`
- selected_player：`P6`
- board_config：12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 21. boot_v1_007_12p_white_wolf_king_good_win · P7 · P7 D1 说自己接金水也不能躺赢，愿意交出站边理由和怀疑顺序；投票跟随多数投 P6，随后 N1 夜里死亡。

- game_id：`boot_v1_007_12p_white_wolf_king_good_win`
- selected_player：`P7`
- board_config：12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 22. boot_v1_008_12p_white_wolf_king_wolf_win · P3 · P3 D1 提醒倒钩风险，认为有人表面站真预、实际替抗推位降压；投票时 P3 投 P2，随后 N1 夜里死亡。

- game_id：`boot_v1_008_12p_white_wolf_king_wolf_win`
- selected_player：`P3`
- board_config：12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 23. boot_v1_008_12p_white_wolf_king_wolf_win · P6 · P6 D1 说“今天先处理 P6，明天查顺水推舟的人”，但自己投 P2；P8 随后追问 P6 没讲清认哪边，投票时 P2、P4、...

- game_id：`boot_v1_008_12p_white_wolf_king_wolf_win`
- selected_player：`P6`
- board_config：12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 24. boot_v1_008_12p_white_wolf_king_wolf_win · P7 · P7 D1 表示接金水也要交站边理由并投 P6；D2 追问 P11 没讲清认边，随后投 P11；N2 夜里 P7 死亡。

- game_id：`boot_v1_008_12p_white_wolf_king_wolf_win`
- selected_player：`P7`
- board_config：12人白狼王守卫：预言家、女巫、猎人、守卫、白狼王、3狼人、4平民；屠边；有警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 25. boot_v1_009_8p_kill_all_good_win · P2 · P2 在 8 人屠城无警长局 D1 第二位发言，收束说今天先处理 P1，自己投 P1；同时 P1 投 P2，随后 N1 夜里 P...

- game_id：`boot_v1_009_8p_kill_all_good_win`
- selected_player：`P2`
- board_config：8人屠城娱乐局：预言家、女巫、猎人、2狼人、3平民；屠城；无警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 26. boot_v1_009_8p_kill_all_good_win · P1 · P1 D1 第一位发言，只做了被点名后的表水，随后自己投 P2，但 P2、P3 以及后续多数票都压向 P1，最终 P1 成为第一...

- game_id：`boot_v1_009_8p_kill_all_good_win`
- selected_player：`P1`
- board_config：8人屠城娱乐局：预言家、女巫、猎人、2狼人、3平民；屠城；无警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 27. boot_v1_009_8p_kill_all_good_win · P5 · P5 D1 提出先处理发言和行动不一致的人，并投 P1；D2 又明确要求 P7 解释上一轮为什么转移压力，随后投 P7。

- game_id：`boot_v1_009_8p_kill_all_good_win`
- selected_player：`P5`
- board_config：8人屠城娱乐局：预言家、女巫、猎人、2狼人、3平民；屠城；无警长
- winner：`good`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 28. boot_v1_010_10p_kill_all_wolf_win · P1 · P1 D1 第一位表水，投票投 P5；同时 P2、P5 都投 P1。P5 当天被放逐后，夜里 P1 死亡。

- game_id：`boot_v1_010_10p_kill_all_wolf_win`
- selected_player：`P1`
- board_config：10人屠城娱乐局：预言家、守卫、女巫、3狼人、4平民；屠城；无警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 29. boot_v1_010_10p_kill_all_wolf_win · P2 · P2 D1 作为早置位收束说先处理 P5，却在投票时投 P1；D2 又给出 P7 狼坑判断并投 P7，同时 P3、P7 反投 P...

- game_id：`boot_v1_010_10p_kill_all_wolf_win`
- selected_player：`P2`
- board_config：10人屠城娱乐局：预言家、守卫、女巫、3狼人、4平民；屠城；无警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练

### 30. boot_v1_010_10p_kill_all_wolf_win · P4 · P4 D1 追问 P5 没讲清认哪边，并投 P5；D2 吃到查杀后反问对方验人心路，仍投 P7；随后 N2 夜里 P4 死亡。

- game_id：`boot_v1_010_10p_kill_all_wolf_win`
- selected_player：`P4`
- board_config：10人屠城娱乐局：预言家、守卫、女巫、3狼人、4平民；屠城；无警长
- winner：`wolf`

人工审核勾选：

- [ ] 个人建议是否个性化
- [ ] 是否引用玩家自己的发言/投票/被投/死亡/出局
- [ ] 好人建议和狼人建议是否明显不同
- [ ] 是否存在模板句
- [ ] 是否适合训练
