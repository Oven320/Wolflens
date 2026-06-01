# WolfLens Frontend Prototype

这是 WolfLens 的独立 React 前端原型，用来更接近三张 UI 概念图：输入 → 可视化修正 → 输出。

## 技术栈

- React + Vite
- TypeScript
- Tailwind CSS
- 本地 SVG / CSS 绘制的小狼 mascot 和 chibi 玩家头像
- 当前不接外部头像 API，不上传数据

## 运行

```bash
cd frontend
npm install
npm run dev
```

默认地址：

```text
http://127.0.0.1:5173
```

## 当前数据

第一版使用 `src/mockData.ts` 中的 mock 数据：

- `players`
- `events`
- `boardConfig`
- `previewLines`
- `adviceChains`

这些字段刻意贴近 Python 后端后续可导出的结构，例如 players、events、selectedPlayer、selectedAction、boardPreset、adviceChains。

## 后续如何接入 Python 后端

推荐两步走：

1. 先在 Python 侧提供 JSON 导出：
   - `/parse`：输入文本，返回 players / events / frames
   - `/analyze`：输入修正后的 events，返回 adviceChains / evidence / diagnostics
2. React 前端把 `mockData.ts` 替换成 API 调用：
   - 输入页提交文本到 `/parse`
   - 可视化修正页编辑 events
   - 输出页提交 corrected events 到 `/analyze`

原 Streamlit 版本仍保留，不会被这个前端替换。
