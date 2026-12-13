# 五子棋（纯前端）

零依赖、无构建链的本地双人同屏五子棋：15×15 交叉点，共 225 个落子点，黑先白后，单击交叉点落子。

## 运行方式

### 方式一：直接双击打开

双击 `index.html`，用浏览器以 `file://` 方式打开即可，不需要安装任何依赖或启动服务。

### 方式二：本地静态服务

```bash
cd gomoku
python3 -m http.server 8080
```

然后访问 <http://localhost:8080/>。也可以在本目录的上级目录启动服务，再访问 `/gomoku/`。

## 操作规则

- 黑方先行，双方严格交替落子，落子后不可更改或撤销。
- 每次落子后，只针对当前落子方判定横、竖、`\`、`/` 四个方向；同色连续 5 子及以上（长连也算）立即获胜。
- 棋盘 225 点下满且无人五连时判和棋；第 225 手若同时成五，判胜优先。
- 状态区常驻显示当前行棋方、获胜方或和棋结果。
- 最后一手落点带反色圆点标记，黑白棋子上都清晰可见，标记随落子移动。
- 「重新开始」按钮任意时刻可用，单击立即重置，不弹确认框。
- 点击落在交叉点附近会自动吸附到最近的交叉点，棋盘外点击忽略。

## 测试入口

在页面地址后加上 `?test=1` 时，会在 `window` 上挂载 `window.__gomokuTest`，正常访问时不会定义该对象。

```text
file:///.../gomoku/index.html?test=1
http://localhost:8080/?test=1
```

可用接口：

| 接口 | 说明 |
| --- | --- |
| `getState()` | 返回 `{ board, current, status, winner, moveCount, lastMove }` |
| `place(row, col)` | 唯一落子入口，返回 `{ code, status, winner, current, moveCount, lastMove }`，`code` 为 `placed` / `occupied` / `finished` / `out-of-range` |
| `play(moves)` | 按顺序执行多手（元素为 `[row, col]` 或 `{ row, col }`），不中断，返回 `{ results, state }` |
| `loadBoard(cells)` | 用长度 225 的 0/1/2 数组重建盘面，不扫描五连，返回最终 state |
| `fillDraw()` | 重置后铺满不含五连的 225 手，返回最终 state（和棋） |
| `reset()` | 等价于点击「重新开始」 |

`current` 取值：`1` 黑方、`2` 白方；`winner` 取值为 `0`（无）、`1`（黑）、`2`（白）。

## 目录结构

```text
gomoku/
├── index.html   # 页面结构：canvas、状态区、重新开始按钮
├── style.css    # 页面与棋盘外框、状态区、按钮样式
├── app.js       # 游戏状态、落子与胜负判定、canvas 绘制、测试入口
└── README.md    # 本说明
```

## 实现要点

- 单 canvas 渲染，DOM 只包含状态文本与按钮；canvas 依据 `devicePixelRatio` 设置 backing store，按 CSS 像素绘制。
- 坐标换算：`cell = (size - 2 * pad) / 14`，`pad = size * 0.055`，`stoneRadius = cell * 0.42`；点击用 `getBoundingClientRect` 换算并做缩放修正后 `Math.round` 吸附。
- 胜负检测以最后落子点为中心，四方向正反计数求连续同色子数。
