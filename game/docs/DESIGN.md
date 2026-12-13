# 贪吃蛇小游戏 设计方案

- 仓库：`harness-template`（https://github.com/timbobo/harness-template，默认分支 `main`）
- 依据文档：[REQUIREMENTS.md](./REQUIREMENTS.md)（已确认的需求与验收标准）
- 文档状态：待评审（流程第二步产出，不含实现代码）
- 日期：2026-12-13
- 设计原则：最小可用、零依赖、`file://` 直开、逻辑与渲染分离、可被浏览器自动化验证

---

## 1. 技术选型与理由

### 1.1 渲染方案：Canvas 2D（而非 DOM 网格）

| 维度 | Canvas 2D | DOM 网格 |
| --- | --- | --- |
| 每帧重绘成本 | 一次 `clearRect` + 若干 `fillRect`，与蛇长无关 | 需维护 400 个格子节点或频繁增删节点，易触发重排 |
| 状态与视图同步 | 单一 `draw()` 全量绘制，无残留节点 | 需处理节点复用、`class` 清理 |
| 代码量 | 约 40 行绘制代码 | 需构建网格 DOM + 每帧 diff |
| 清晰度 | 可用 `devicePixelRatio` 缩放保证锐利 | 天然清晰 |
| 可测试性 | 绘制不影响逻辑状态；状态可由 `__snake` 读取 | 可用 DOM 断言，但本项目以状态断言为主 |

**结论：选用 Canvas 2D。** 游戏为固定 20×20 网格、单一画面，Canvas 的「每 tick 全量重绘」模型最简单且无性能负担；DOM 网格带来的额外节点管理对本项目没有收益。分数、最高分、按钮、遮罩等**文字与交互元素全部使用普通 DOM**（不画在 Canvas 上），保证可读性、可访问性与自动化可断言性。

### 1.2 零依赖与 `file://` 直开

- 只用 HTML + CSS + 原生 JS（ES2015+，避免实验性 API），无框架、无打包器、无 `package.json`、无 CDN/字体/图片外链。
- **关键决策：`game.js` 以经典脚本方式加载（`<script src="game.js" defer>`），不使用 `type="module"`。** 因为浏览器会对 `file://` 下的 ES Module 施加 CORS 限制（`Origin: null`），导致模块加载失败；经典脚本无此限制，`file://` 双击可运行。
- 不发起任何网络请求；不使用 `fetch`、`import()`、`@import`、外部字体。
- 所有视觉元素由 CSS 与 Canvas 绘制生成（圆角、颜色、网格线），无二进制资源。

### 1.3 固定参数（对应开放问题默认值）

| 项 | 取值 | 依据 |
| --- | --- | --- |
| 网格 | 20 × 20 | 经典尺寸，480px 画布适中 |
| 单元格 | 24 px（画布 480 × 480） | 桌面端清晰、无需响应式 |
| 初始蛇长 | 3，头朝右 | FR-1 |
| 初始位置 | 头 `(9,10)`，身 `(8,10)、(7,10)` | 位于中部，开局有反应空间 |
| 速度 | 固定 120 ms/格（约 8.3 格/秒） | Q2：不随分数提升 |
| 计分 | 每个食物 +1 | Q1 |
| 最高分键名 | `snake.highScore` | Q6 |
| 目录 | `game/` | Q6 |
| 暂停键 | `空格` 主用，`P` 备用 | Q3 |
| 进行中重开按钮 | 不显示，仅结束遮罩内显示 | Q4 |
| 暂停期方向键 | 缓存（方向队列），恢复后逐 tick 生效 | Q5 |
| 移动端 | 不做 | Q7 |

---

## 2. 文件结构与模块边界

```text
game/
├── index.html   # 唯一入口：页面骨架、HUD、画布、遮罩、按钮；按顺序引入 style.css 与 game.js
├── style.css    # 布局与配色、遮罩/按钮样式、暂停与结束态显示（由 body[data-phase] 驱动）
├── game.js      # 全部游戏逻辑：状态机、循环、输入、规则、渲染、持久化、调试接口
└── README.md    # 玩法、按键、本地运行方式、最高分存储位置
```

### 2.1 各文件职责

| 文件 | 职责 | 明确不做 |
| --- | --- | --- |
| `game/index.html` | 语义化结构：`<header>` 内分数/最高分/暂停按钮；`<canvas id="board">`；`<div id="overlay">` 含提示文本与「重新开始」按钮；底部操作提示。元素 `id` 是自动化契约（见 §6.3） | 不写内联 JS；不写内联样式 |
| `game/style.css` | CSS 变量定义配色；居中布局；画布边框；遮罩层定位；`body[data-phase]` 控制各状态显示；按钮禁用态 | 不写逻辑；不做移动端适配（非目标） |
| `game/game.js` | 单个 IIFE（`'use strict'`）：常量、状态、状态机、定时循环、键盘输入、碰撞/食物规则、计分与持久化、绘制、调试 API | 不操作业务以外的 DOM；不产生全局变量（仅 `window.__snake`） |
| `game/README.md` | 运行方式（双击 / `python3 -m http.server 8000`）、按键表、规则、`localStorage` 键名与清除方法、目录说明 | 不重复需求文档全文 |

### 2.2 依赖方向

```text
index.html ──引用──> style.css
          └─引用──> game.js（defer，经典脚本）
game.js 仅依赖浏览器原生：Canvas 2D、DOM、localStorage、setTimeout、键盘事件
```

无跨文件 JS 模块，无循环依赖，无构建产物。

### 2.3 页面结构（结构契约）

```html
<main class="app">
  <header class="hud">
    <div class="score-box">分数 <span id="score">0</span></div>
    <div class="score-box">最高分 <span id="highScore">0</span></div>
    <button id="pauseBtn" type="button" disabled>暂停</button>
  </header>

  <div class="board-wrap">
    <canvas id="board" width="480" height="480" aria-label="贪吃蛇游戏区域"></canvas>
    <div id="overlay" class="overlay" hidden>
      <p id="overlayTitle"></p>
      <p id="overlayDetail"></p>
      <button id="restartBtn" type="button" hidden>重新开始</button>
    </div>
  </div>

  <p class="hint">↑ ↓ ← → / WASD 移动 · 空格 或 P 暂停/继续</p>
</main>
<script src="game.js" defer></script>
```

`document.body.dataset.phase` 始终同步为 `ready | running | paused | over`，既用于 CSS 呈现，也作为自动化断言的状态入口（与 `window.__snake.getState()` 互补）。

---

## 3. 核心数据模型与关键接口

### 3.1 状态模型

```js
const CONFIG = Object.freeze({
  cols: 20,
  rows: 20,
  cell: 24,
  tickMs: 120,
  initialLength: 3,
  highScoreKey: 'snake.highScore'
});

// 运行时状态（唯一事实来源）
state = {
  phase: 'ready',            // 'ready' | 'running' | 'paused' | 'over'
  snake: [                   // 数组，索引 0 为蛇头，按「头 → 尾」排列
    { x: 9, y: 10 },
    { x: 8, y: 10 },
    { x: 7, y: 10 }
  ],
  direction: { x: 1, y: 0 }, // 当前生效方向（单位向量）
  directionQueue: [],        // 待生效方向，最多 2 个；元素均为单位向量
  food: { x: 15, y: 6 },     // 任意时刻最多 1 个；棋盘填满时为 null
  score: 0,
  highScore: 0,
  overReason: null           // 'wall' | 'self' | 'win'
};
```

### 3.2 状态机

```text
        ┌────────── 方向键/WASD（或开始） ──────────┐
        ▼                                          │
     ready ───────────────────────────────────> running
        ▲                                       │    │
        │                                 空格/P│    │撞墙/自撞/填满
        │                                       ▼    ▼
        │                                    paused  over
        │                                       │    │
        │                                       └────┘
        │                          空格/P 恢复      │
        │                                          │
        └────────────── 点击「重新开始」 ───────────┘
```

| 当前状态 | 触发 | 新状态 | 副作用 |
| --- | --- | --- | --- |
| `ready` | 方向键/WASD | `running` | 入队方向、启动定时器、隐藏遮罩 |
| `ready` | 暂停键 | `ready`（忽略） | 不改变状态 |
| `running` | 空格 / `P` / 暂停按钮 | `paused` | 清除定时器、按钮文案改「继续」、遮罩显示「已暂停」 |
| `paused` | 空格 / `P` / 继续按钮 | `running` | 重新调度定时器、隐藏遮罩、按钮文案改「暂停」 |
| `running` | 碰撞 / 棋盘填满 | `over` | 停表、更新并持久化最高分、遮罩显示结束信息与「重新开始」 |
| `paused` | 碰撞 | 不会发生 | 暂停时无 tick |
| `over` | 暂停键 / 暂停按钮 | `over`（忽略） | 无 |
| `over` | 点击「重新开始」 | `ready` | `resetGame()`，分数归零、重生成蛇与食物，最高分保留 |

不变式（实现与自动化均可依赖）：

1. `state.snake[0]` 为蛇头；蛇身坐标互不重复；全部在边界内（`ready/running/paused` 期间）。
2. `state.snake.length >= 3`；`state.snake.length + (food ? 1 : 0) <= cols * rows`。
3. `timerId !== null` **当且仅当** `phase === 'running'`。
4. `direction` 恒为单位向量；`directionQueue` 中任一元素不与其前驱（队尾或 `direction`）相反。
5. `over` 状态下 `overReason !== null`。

### 3.3 关键函数签名与职责

```js
// ---------- 生命周期 / 状态机 ----------
createInitialState(highScore): GameState   // 组装初始快照；不读写 DOM
resetGame(): void                          // 重建初始状态（phase='ready'），保留 highScore，重绘 + 重生成食物
startGame(): void                          // ready -> running；启动 tick 调度
togglePause(): void                        // running <-> paused；仅这两个状态生效，其余直接 return
endGame(reason: 'wall'|'self'|'win'): void // 进入 over：清定时器、兜底持久化最高分、渲染结束遮罩

// ---------- 循环 ----------
scheduleNextTick(): void   // clearTimeout 后 setTimeout(tick, CONFIG.tickMs)
clearTick(): void          // 清除并置空 timerId
tick(): void               // 单步推进：出队方向 -> 新头 -> 碰撞/吃食 -> 重绘；仅 running 执行

// ---------- 输入 ----------
normalizeKey(event): {x,y} | 'pause' | null  // 映射方向键/WASD（大小写）与空格/P
enqueueDirection(dir): boolean               // 反向/重复校验后入队（上限 2），返回是否入队
isOpposite(a, b): boolean                    // a.x === -b.x && a.y === -b.y
handleKeydown(event): void                   // 统一入口：相位分派 + preventDefault

// ---------- 规则 ----------
getNextHead(): {x,y}                 // 头 + 当前方向
isOutOfBounds(p): boolean            // x<0 || x>=cols || y<0 || y>=rows
isOnSnake(p, body): boolean          // body 为待检测蛇身数组（可能已去掉尾巴）
freeCells(): {x,y}[]                 // 扫描全盘，返回未被蛇占用的格子
placeFood(): {x,y} | null            // 从空闲格随机取 1 个；无空格返回 null

// ---------- 分数 / 持久化 ----------
addScore(): void                     // score += 1；若超过 highScore 则同步更新并立即持久化
loadHighScore(): number              // 容错读取，非法值/异常一律退化 0
saveHighScore(value): void           // 容错写入，失败静默（内存值仍有效）

// ---------- 渲染 ----------
draw(): void                         // 清屏、网格、食物、蛇身、蛇头（全量重绘）
renderHud(): void                    // #score、#highScore、#pauseBtn 文案与禁用态、body[data-phase]
renderOverlay(): void                // 按 phase/overReason 切换遮罩文案与 #restartBtn 可见性

// ---------- 调试 ----------
exposeDebugApi(): void               // 定义 window.__snake（见 §6）
```

### 3.4 计分与最高分持久化

- 吃食物时：`score += 1`，**立即**比较并更新 `highScore`，并尝试 `localStorage.setItem('snake.highScore', String(highScore))`。
  - 立即写入（而非仅结束时写）可避免「刷新丢失本局新高」的边界问题；`endGame()` 中再兜底保存一次。
- 读取：`parseInt(localStorage.getItem(key), 10)`，`Number.isInteger(n) && n >= 0` 才采纳，否则 0。
- **`window.localStorage` 的访问本身包在 `try/catch` 中**（部分浏览器在隐私模式/沙箱下读取属性即抛 `SecurityError`）。
- 写入失败时：`highScore` 仍在内存中维持，游戏与显示不受影响，不弹错、不中断。
- `resetGame()` 只重置 `score`，不触碰 `highScore`。
- 最高分显示即 `state.highScore`（因为已在加分时同步更新，无需取 `max`）。

---

## 4. 游戏循环与输入处理

### 4.1 循环节奏

采用**递归 `setTimeout`**，不使用 `setInterval`：

```text
scheduleNextTick():
  timerId = setTimeout(() => {
    timerId = null
    if (phase !== 'running') return
    tick()
    scheduleNextTick()
  }, tickMs)
```

理由与约束：

- 单次 tick 结束才排下一次，**不会堆积任务**；暂停/结束时 `clearTick()` 即可精确停止。
- 不做「时间补偿/追帧」：后台标签页被节流后恢复时，只继续按原节奏走，不补跑多步，避免瞬移与秒死。
- 逻辑帧与绘制帧统一为 tick 节奏；暂停、结束时额外主动 `draw()`/`renderOverlay()` 一次，保证遮罩与画面一致。
- 参数集中在 `CONFIG.tickMs`，后续调速度只改一处。

### 4.2 按键映射与默认行为

| `event.key` | 方向 |
| --- | --- |
| `ArrowUp` / `w` / `W` | `{x:0, y:-1}` |
| `ArrowDown` / `s` / `S` | `{x:0, y:1}` |
| `ArrowLeft` / `a` / `A` | `{x:-1, y:0}` |
| `ArrowRight` / `d` / `D` | `{x:1, y:0}` |
| ` `（空格）/ `p` / `P` | 暂停切换 |

- 归一化：`const k = event.key.length === 1 ? event.key.toLowerCase() : event.key;`，以 `event.key` 为主；对老环境可选补充 `event.code`（`KeyW/A/S/D`）兜底。
- 监听挂在 `window` 的 `keydown`（`{ passive: false }`），不依赖画布焦点。
- **对方向键与空格调用 `event.preventDefault()`**，阻止页面滚动；`P` 无需阻止也不影响。
- 忽略 `event.repeat` 的暂停切换（避免长按连发导致暂停/继续抖动）；方向键允许 repeat，但被队列去重规则吸收。
- 按钮点击后调用 `blur()`：防止按钮保持焦点时按空格既触发键盘暂停、又触发按钮 `click` 造成「双切换」（同时空格已 `preventDefault`，双保险）。

### 4.3 防 180° 反向

- 校验基准 = 队列中最后一个待生效方向（若队列非空），否则为 `state.direction`。
- 若新方向与基准相反（`isOpposite`）或与基准相同 → 忽略，不入队。
- 队列上限 2：支持「快速两连转」（如向右时快速按 `↑` 再按 `←`，两个 tick 内依次生效），又不会囤积过多输入导致失控。
- 该规则在 `ready`、`running`、`paused` 下一致；`over` 下方向键完全不处理。

### 4.4 暂停 / 继续 / 重开

- 暂停入口：空格、`P`、`#pauseBtn` 三者等价，统一走 `togglePause()`；`over` 与 `ready` 下为无操作（`ready` 下按钮处于 `disabled`）。
- 暂停：`clearTick()` → `phase='paused'` → 遮罩显示「已暂停」→ 按钮文案「继续」→ 重绘一次。
- 继续：`phase='running'` → 隐藏遮罩 → `scheduleNextTick()`（从当前状态继续，不重置分数/蛇/食物）。
- 重开：仅 `over` 遮罩内的 `#restartBtn` 可见（Q4）。点击 → `resetGame()` 进入 `ready`，分数归零、蛇与食物重置、最高分保留；遮罩提示「按方向键开始」，按任意合法方向键立即开始（满足 FR-6「无需刷新即可操作」，与初次加载状态一致）。
  - 若评审更希望「点击重开即自动移动」，只需将 `resetGame()` 后的相位改为 `running` 并调度一次 tick，属一行级调整，不影响其他设计。

### 4.5 暂停期间的方向输入

- 暂停时 `tick()` 不会执行，因此蛇绝不移动。
- 方向键仍按 §4.3 校验后写入 `directionQueue`（缓存，符合 Q5 默认值）；恢复后每个 tick 消费一个，**不合并、不加速、不瞬移**。
- 暂停超过 2 秒仍无 tick 发生，天然满足 AC-15。

---

## 5. 碰撞与食物生成规则

### 5.1 碰撞判定（在 `tick()` 内，顺序固定）

```text
next = { x: head.x + dir.x, y: head.y + dir.y }

1) 边界：isOutOfBounds(next) → endGame('wall')
2) 是否吃到：willEat = food && next.x === food.x && next.y === food.y
3) 自撞：body = willEat ? snake : snake.slice(0, -1)
         isOnSnake(next, body) → endGame('self')
4) 前进：snake.unshift(next)
5) 若未吃到：snake.pop()
6) 若吃到：score+1、更新最高分、food = placeFood()；food === null → endGame('win')
```

- **尾巴例外**：不吃食物时，尾巴本 tick 会移走，因此「头进入当前尾格」是合法的。判自撞前先 `slice(0, -1)` 排除尾节点，避免误判（经典 bug 点）。
- 吃到食物时尾巴不弹出，蛇身 +1，与新头一起构成增长。
- 边界采用「越界即结束」，不做穿墙。

### 5.2 食物生成

- `freeCells()`：双重循环扫描 `cols × rows`，排除蛇身占用格，复杂度 O(400)，每 tick 最多调用一次，成本可忽略。
- `placeFood()`：`freeCells()` 为空 → 返回 `null`；否则 `Math.floor(Math.random() * cells.length)` 取一个。
- 食物与蛇身**永不重叠**由候选集构造保证，无需重试循环。
- 初始 `resetGame()` 即生成 1 个食物（`ready` 状态也可见），满足 AC-5「场上始终仅 1 个」。
- 吃到后**先增长再生成**新食物，保证新食物不会落在刚占用的格子。

### 5.3 棋盘填满（无空格）

- 需求未规定，按合理语义处理：`placeFood()` 返回 `null` 时调用 `endGame('win')`。
- 表现：`phase='over'`、`overReason='win'`，遮罩标题「你填满了棋盘！」、展示本次得分，并提供「重新开始」。
- 复用 `over` 状态，不新增状态，避免状态机膨胀；最高分逻辑不变。

---

## 6. 可测试性设计

### 6.1 只读状态入口（始终可用）

```js
window.__snake = Object.freeze({
  getState() { /* 返回深拷贝的 { phase, snake, direction, directionQueue, food, score, highScore, overReason, config } */ }
});
```

- 每次调用返回全新普通对象/数组，调用方无法修改内部状态。
- 供浏览器自动化断言：相位、蛇头/蛇身坐标、食物坐标、分数、最高分、结束原因。
- 不参与游戏逻辑，不产生副作用，对正常玩法零影响。

### 6.2 确定性测试钩子（仅在 `?debug=1` 时挂载）

打开 `game/index.html?debug=1`（`file://` 下同样有效）时追加：

```js
window.__snake.test = Object.freeze({
  start(): void,                        // ready -> running
  pause(): void, resume(): void,        // 等价于 togglePause 的目标态
  setDirection(name: 'up'|'down'|'left'|'right'): boolean, // 走 enqueueDirection，反向规则不绕过
  placeFood(x, y): boolean,             // 仅当格子在界内且未占用；用于构造「食物紧邻蛇头」
  step(): void                          // 同步执行一次 tick（先 clearTick，执行后按相位决定是否重排定时器）
});
```

- **边界与约束**：
  - 无 `?debug=1` 时 `window.__snake.test` 不存在，正常玩法零暴露、零路径。
  - 钩子复用与正式流程完全相同的 `tick()` / `enqueueDirection()` / `placeFood()` 校验逻辑，不提供「直接改分数/改相位」的捷径，避免验证结果失真。
  - `placeFood` 只接受合法空格；`step` 只在 `running` 下推进，`paused/over` 下为空操作。
  - 钩子不做定时自动执行，必须由外部显式调用；不会让游戏自行「作弊」。
- **AC-6 的确定性验证示例（思路）**：打开 `?debug=1` → 读取 `getState()` 得到蛇头 → `test.placeFood(head.x + 1, head.y)` → 保证当前方向为右 → `test.step()` → 断言 `score` +1、`snake.length` +1、`food` 非空且不在新蛇身上。纯键盘路径同样可行（读取食物坐标后按方向键），钩子只是把时序从「等 tick」变为「手动步进」。
- 不向仓库新增测试框架、测试脚本或 CI（符合非目标），钩子只服务于外部临时自动化。

### 6.3 自动化可读的 DOM 契约

| 选择器 | 语义 |
| --- | --- |
| `body[data-phase]` | 当前状态：`ready/running/paused/over` |
| `#score` / `#highScore` | 当前分数 / 最高分文本 |
| `#pauseBtn` | 暂停/继续按钮；`ready/over` 时 `disabled` |
| `#overlay` | 遮罩；`ready/paused/over` 时可见 |
| `#overlayTitle` / `#overlayDetail` | 状态标题（如「游戏结束」「已暂停」）与明细（得分/原因） |
| `#restartBtn` | 仅 `over` 时可见 |
| `#board` | 画布，固定 480×480 |

---

## 7. 风险与依赖

### 7.1 依赖取舍

| 风险/取舍 | 说明 | 缓解 |
| --- | --- | --- |
| 无框架 | 需手写状态→DOM 同步（约 3 个文本节点 + 1 个按钮） | 状态变更后统一 `renderHud()/renderOverlay()`，单点更新 |
| 无构建 | 不能用 TS/JSX/新语法降级 | 仅用 ES2015+ 广泛支持语法；经典脚本，避免 ESM |
| 无第三方库 | 无现成游戏循环/键盘库 | 循环 10 行、按键映射表 8 行，自实现成本极低 |
| 无图片/字体 | 视觉表现受限 | 纯色块 + Canvas 绘制，符合最低视觉要求（FR-8） |

### 7.2 运行环境风险

| 风险 | 影响 | 缓解 |
| --- | --- | --- |
| `file://` 下 `localStorage` 受限（隐私模式、Safari 限制、`null` 源共享） | 读取抛异常 / 最高分不持久 | 访问、读写全部 `try/catch`；失败退化为会话内内存值；不阻断游戏（FR-5） |
| 后台标签页定时器节流（`setTimeout` 最低 1s） | 蛇「变慢」甚至短暂停在原地，回前台后可能贴脸撞墙 | `visibilitychange` 且 `document.hidden` 时自动 `togglePause()`；不在 `blur` 时暂停（避免 DevTools/切窗口误触发） |
| 空格/方向键触发页面滚动 | 操作时页面跳动 | `keydown` 中对方向键与空格 `preventDefault` |
| 暂停按钮保持焦点，空格同时触发按钮 `click` | 暂停/继续双切换、状态闪烁 | 空格 `preventDefault` + 按钮点击后 `blur()` |
| 快速连续按键 / 长按 repeat | 输入囤积导致转向失控 | 方向队列上限 2 + 去重 + 反向校验；忽略暂停键的 `event.repeat` |
| 窗口失焦期间游戏继续 | 用户回来已结束 | 采用「隐藏即暂停」策略（见上），失焦但可见时保持运行（符合桌面游戏预期） |
| 刷新/关闭后恢复到对局 | 无法续玩 | 非目标，不恢复对局；最高分在加分时即时持久化，刷新保留；当前分数归零（AC-10） |
| 多标签页同时游戏 | 最高分内存副本可能落后 | 每次加分以「内存值 vs 本次分数」取大后写入，不依赖跨标签实时同步；冲突时以较大值覆盖，最坏情形仅丢失另一标签的新高（低概率、低影响） |
| `devicePixelRatio` 导致 Canvas 发虚 | 网格线模糊 | 按 `dpr` 设置画布后备尺寸并 `ctx.setTransform(dpr,0,0,dpr,0,0)`，CSS 尺寸固定 480px |
| 计时抖动 / 浮点帧 | 节奏不绝对均匀 | 固定 `tickMs` 的离散步进，不做插值，玩法确定性由「每 tick 一格」保证 |
| 调试接口暴露被滥用 | 生产页面可被脚本改状态 | 变更类钩子仅在 `?debug=1` 挂载；默认只读；文档标注仅供自动化 |

---

## 8. 验收对应关系

### 8.1 功能需求映射

| 需求 | 设计落点 |
| --- | --- |
| FR-1 页面与启动 | §2.3 页面结构；§3.2 初始 `ready`；§3.6 渲染；`resetGame()` 生成蛇与食物 |
| FR-2 键盘控制 | §4.2 按键映射、`preventDefault`、大小写归一 |
| FR-3 食物生成与吃食物 | §5.2 食物生成；§5.1 tick 吃食分支；§3.4 加分 |
| FR-4 碰撞与结束 | §5.1 边界/自撞；§3.2 `over` 转移；`endGame()` |
| FR-5 分数与最高分 | §3.4 即时更新 + 容错持久化；`resetGame()` 不清最高分 |
| FR-6 一键重开 | §3.2 状态机；§4.4 重开流程；`#restartBtn` 仅 `over` 可见 |
| FR-7 暂停/继续 | §4.4 三入口统一 `togglePause()`；§4.5 暂停输入缓存 |
| FR-8 视觉与可用性 | §1.1 Canvas + DOM HUD；§2.1 style.css 配色变量；固定 480×480 不溢出 |

### 8.2 验收标准映射（AC-1 ~ AC-19）

| ID | 设计落点 | 实现要点 |
| --- | --- | --- |
| AC-1 | §1.2、§1.3、§2.3、§3.2 | 经典脚本 + 无外链；初始 `ready` 即绘制网格/蛇/食物；HUD 初始 `0`；控制台无异常 |
| AC-2 | §4.2 | `Arrow*` 映射；`preventDefault` 阻止滚动；每 tick 生效一格 |
| AC-3 | §4.2 | `w/a/s/d` 与 `W/A/S/D` 经 `toLowerCase()` 等价映射 |
| AC-4 | §4.3 | `isOpposite` + 队列基准校验，反向输入直接忽略，不改变方向 |
| AC-5 | §5.2 | `freeCells()` 构造候选集；任意时刻 `food` 唯一且不与蛇身重叠 |
| AC-6 | §5.1、§5.2、§3.4 | 吃到分支：不弹尾（+1 节）、`score+1`、重生成食物；§6.2 提供确定性路径 |
| AC-7 | §5.1 | `isOutOfBounds` → `endGame('wall')`；停表、遮罩显示得分、方向键失效 |
| AC-8 | §5.1 | 自撞判定（排除尾巴）；`endGame('self')`；得分定格 |
| AC-9 | §1.3、§3.4 | 每食物 +1，连续 3 个显示 `3` |
| AC-10 | §3.4 | 加分即写 `localStorage`；刷新/重开标签页后 `loadHighScore()` 恢复；当前分数归零 |
| AC-11 | §3.4、§4.4 | `resetGame()` 不重置 `highScore` |
| AC-12 | §3.2、§4.4 | 遮罩内按钮 → `resetGame()` → `ready`，蛇/分数复位，按键立即可开局，免刷新 |
| AC-13 | §4.4 | `togglePause()` 清定时器；遮罩「已暂停」；分数/食物不变 |
| AC-14 | §4.4 | 恢复时重新调度，`snake/direction/score/food` 原样保留 |
| AC-15 | §4.5、§3.2 | 暂停无 tick；方向入队缓存；恢复后逐 tick 消费，无瞬移/加速 |
| AC-16 | §3.2、§4.4 | `togglePause()` 在 `over` 直接返回；按钮 `disabled` |
| AC-17 | §9 | 仅新增 `game/` 4 文件；不触碰既有文件；`git status` 可验证 |
| AC-18 | §1.2、§2 | 无 `package.json`/`node_modules`/外链；经典脚本保证 `file://` 完整可玩 |
| AC-19 | §2.1、README 大纲 | README 与实现一致：双击或 `http.server`、按键、存储键 |

---

## 9. 仓库兼容性

- **只新增，不修改**：新增文件严格限定为 `game/index.html`、`game/style.css`、`game/game.js`、`game/README.md`。
- **禁止触碰**：`.trae/skills/**`（`harness-v1` 全部模板与 eval）、`harness-engineering/`、`third-part-skills/`、`claude-plugins-official/`、根 `.gitignore` 及任何既有文件。
- 现有仓库无前端工程、无 `package.json`、无构建配置，`game/` 作为独立静态目录不与其产生任何路径或命名冲突；根 `.gitignore`（仅忽略 `__pycache__`、`*.py[cod]`）不会误伤 `game/` 产物。
- 验收方式：实现后在仓库根执行 `git status --short`，预期仅出现 `?? game/`（4 个新文件）；`git diff` 为空。
- 不新增 CI、部署配置、测试框架（非目标）；README 仅说明本地运行，不引导安装依赖。
- `game/README.md` 大纲：
  1. 一句话简介与截图说明（文字即可）；
  2. 运行：直接双击 `game/index.html`；或仓库根 `python3 -m http.server 8000` 后访问 `http://localhost:8000/game/`；
  3. 按键表：方向键/WASD、空格/P 暂停、结束后点击「重新开始」；
  4. 规则：吃食物 +1 分并增长、撞墙/自撞结束、速度固定；
  5. 最高分：存于 `localStorage['snake.highScore']`，清除浏览器站点数据即重置；
  6. 目录与零依赖说明。

---

## 10. 实现顺序建议（供流程第三步参考）

1. `index.html` 骨架 + `style.css` 基础布局（先静态可见）。
2. `game.js`：常量与状态 → `draw()` → `resetGame()`（先看到静态蛇/食物）。
3. 循环 `tick()` + 边界/自撞/吃食 + 计分。
4. 键盘输入与方向队列、防反向。
5. 暂停/继续/重开与遮罩、`renderHud()`。
6. 最高分持久化（含异常兜底）。
7. `window.__snake` 只读接口与 `?debug=1` 钩子。
8. `README.md` 与自检（对照 §8.2 全表）。
