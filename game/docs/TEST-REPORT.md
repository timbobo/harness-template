# 贪吃蛇游戏 独立测试验证报告

- 测试日期：2026-12-13
- 测试角色：测试工程师（流程第四步，独立验证）
- 被测对象：`snake-flow/artifacts/game`（开发成品，复制入仓库 `game/`）
- 被测仓库：`harness-template`（origin: https://github.com/timbobo/harness-template，默认分支 `main`）
- 工作区分支：`trae/agent-8050cef9fc36bd87`（仓库已自动挂载，未重新克隆）
- 验证依据：[REQUIREMENTS.md](file:///trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/REQUIREMENTS.md)、[DESIGN.md](file:///trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/DESIGN.md)

## 1. 最终结论

**通过（PASS）**：REQUIREMENTS.md 中 AC-1 ~ AC-19 全部通过；未发现功能缺陷、控制台错误或外部网络请求。未修改任何实现代码，未提交、未推送。

## 2. 测试环境

| 项目 | 值 |
| --- | --- |
| 操作系统 | Linux（Asia/Shanghai） |
| 浏览器 | Google Chrome 157.0.8103.38（`--headless=new`，真实渲染与真实输入管线） |
| 浏览器驱动 | Chrome DevTools Protocol（CDP），`Input.dispatchKeyEvent` / `Input.dispatchMouseEvent` 产生可信键盘与鼠标事件 |
| Node.js | v22.23.4（仅用于测试驱动，不进入被测项目） |
| 静态服务器 | Python 3 `http.server` |
| 视口 | 1200×800（另用 1200×420 验证页面滚动行为） |

> 说明：本项目零依赖；测试驱动脚本位于 `/tmp/snake-cdp/`，属于一次性测试工具，未写入仓库、未改动被测文件。

## 3. 准备与隔离检查（AC-17）

### 3.1 复制待测目录

```bash
cd /workspace/harness-template-nla7p93c
cp -r /trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/artifacts/game ./game
```

### 3.2 变更隔离核对

```text
$ git status --porcelain
?? game/

$ git diff --stat
（空）

$ git status -sb
## trae/agent-8050cef9fc36bd87
?? game/

$ diff -r /trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/artifacts/game ./game
（无输出，内容完全一致）
```

结论：工作区仅新增未跟踪的 `game/`，已跟踪文件零改动（`git diff` 为空），`harness-engineering/`、`third-part-skills/`、`claude-plugins-official/`、`.trae/` 均未变化。除交付要求在本报告末尾追加的 `game/docs/TEST-REPORT.md` 副本外，`game/` 内容与开发成品逐字节一致。

## 4. 本地服务与访问地址

### 4.1 启动命令

```bash
cd /workspace/harness-template-nla7p93c
python3 -m http.server 8000 --bind 127.0.0.1
```

- 端口：**8000**
- 访问地址：**http://localhost:8000/game/**（等价 http://127.0.0.1:8000/game/）
- 与 `game/README.md` 文档命令一致（README 为 `python3 -m http.server 8000`，本次额外加 `--bind 127.0.0.1` 仅用于隔离回环监听）。

### 4.2 服务访问日志（摘录，均为 200，无 404）

```text
127.0.0.1 - - [13/Dec/2026 14:05:29] "GET /game/ HTTP/1.1" 200 -
127.0.0.1 - - [13/Dec/2026 14:05:29] "GET /game/style.css HTTP/1.1" 200 -
127.0.0.1 - - [13/Dec/2026 14:05:29] "GET /game/game.js HTTP/1.1" 200 -
127.0.0.1 - - [13/Dec/2026 14:05:43] "GET /game/?debug=1 HTTP/1.1" 200 -
127.0.0.1 - - [13/Dec/2026 14:05:44] "GET /game/style.css HTTP/1.1" 200 -
127.0.0.1 - - [13/Dec/2026 14:05:44] "GET /game/game.js HTTP/1.1" 200 -
```

### 4.3 浏览器启动命令

```bash
/opt/google/chrome/chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --remote-debugging-port=9222 --user-data-dir=/tmp/cdp-profile \
  --no-first-run --no-default-browser-check about:blank
```

真实浏览器验证方式：通过 CDP 打开页面、发送真实方向键 / WASD / 空格键、真实鼠标点击暂停与“重新开始”按钮，并截图。随机食物使用 `?debug=1` 钩子做确定性摆放（任务允许），另完成了一轮**纯真实键盘**的找食物游玩（见 AC-6）。

## 5. 验收标准逐条结果

汇总：**19 / 19 通过**（自动化逐条断言输出为 `TOTAL=19 PASS=19 FAIL=0`；其中 AC-6 同时包含真实键盘与确定性两组证据，AC-11 有两组独立证据）。

| AC | 验收项 | 结果 | 关键证据摘要 |
| --- | --- | --- | --- |
| AC-1 | 页面可运行 | 通过 | 分数 0、最高分 0、画布 480×480、提示完整；控制台 0 错误；仅 3 个本地请求 |
| AC-2 | 方向键移动 | 通过 | ↑→(0,-1)、→→(1,0)、↓→(0,1)、←→(-1,0)；页面可滚动但 scrollY 恒为 0；4 次按键均 `defaultPrevented=true` |
| AC-3 | WASD 移动 | 通过 | w/d/s/a/W 分别对应上/右/下/左/上，大写 W 生效 |
| AC-4 | 禁止反向 | 通过 | 左行时按 →，方向仍为 (-1,0)，蛇头继续向左，未结束 |
| AC-5 | 食物生成合法 | 通过 | 连续 6 次采样食物均不与蛇身重叠；任意时刻仅 1 个食物；画面仅 1 个红色食物 |
| AC-6 | 吃食物增长加分 | 通过 | 真实键盘吃到食物：分数 1、长度 4；确定性用例：0→1 分、3→4 节、旧食物消失、新食物不重叠、DOM 分数同步为 “1” |
| AC-7 | 撞墙结束 | 通过 | overReason=wall，提示“撞到墙壁 · 本次得分 1”，暂停按钮禁用，追加方向键后蛇头与分数均未变化 |
| AC-8 | 自撞结束 | 通过 | overReason=self，提示“撞到自己 · 本次得分 3”，500ms 后蛇身不变，追加按键后分数仍为 3 |
| AC-9 | 当前分数正确 | 通过 | 连续吃 3 个食物：state.score=3、DOM 显示 “3”、蛇长 6 |
| AC-10 | 最高分持久化 | 通过 | localStorage `snake.highScore`="3"；F5 刷新后最高分 3、当前分 0；关闭标签页重开新标签仍为最高分 3、当前分 0 |
| AC-11 | 最高分不被重开清零 | 通过 | 重开前/后最高分 1→1（阶段 A）与 3→3（阶段 B），界面最高分不变 |
| AC-12 | 一键重开 | 通过 | 点击“重新开始”后 phase=ready、分数 0、蛇恢复 [(9,10),(8,10),(7,10)]、按钮隐藏；随即按 ↓ 立即开局并移动 |
| AC-13 | 暂停 | 通过 | 空格暂停后 phase=paused、“已暂停”提示、按钮文案“继续”；1300ms 内蛇/食物/分数完全不变 |
| AC-14 | 继续 | 通过 | 空格恢复后 phase=running，方向仍为下、分数不变，蛇头 (9,12)→(9,13) 继续移动 |
| AC-15 | 暂停期间输入无效 | 通过 | 暂停中按 → 并等待 2000ms，蛇头/分数/食物完全不变；恢复后步进 5 次间隔 116/123/121/115/122ms、每次 1 格，无瞬移或加速 |
| AC-16 | 结束状态暂停无效 | 通过 | 结束后按空格、点击暂停按钮，phase 仍为 over，结束界面与得分文案不变，暂停按钮 disabled |
| AC-17 | 目录与结构合规 | 通过 | `git status --porcelain` 仅 `?? game/`，`git diff` 为空；既有模板与 Skill 文件未改动 |
| AC-18 | 无构建与零依赖 | 通过 | 无 package.json / node_modules / 锁文件 / 外链；`file://` 直开可运行、可移动、可暂停，控制台 0 错误，请求仅 3 个 file:// 本地资源 |
| AC-19 | README 可用 | 通过 | README 的 file:// 与 `python3 -m http.server 8000` 两种方式均实测可玩；按键表、计分、存储键 `snake.highScore` 与实现一致 |

### 5.1 关键断言明细

**AC-1**（截图 01）
- 分数 `0`，最高分 `0`，body phase=`ready`，覆盖层“准备开始 / 按方向键或 WASD 开始游戏”
- 提示条：`↑ ↓ ← → / WASD 移动 · 空格 或 P 暂停/继续`
- Canvas：属性 480×480，CSS 480×480；暂停按钮初始 disabled
- Network：`/game/`、`/game/style.css`、`/game/game.js`，外部请求 0
- 控制台错误 0；`document.visibilityState = visible`

**AC-2**
- 起始蛇头 (9,10)；依次按键后：↑ 后蛇头 (9,8)、方向 (0,-1)；→ 后 (12,8)、(1,0)；↓ 后 (12,11)、(0,1)；← 后 (10,11)、(-1,0)
- 视口压到 1200×420 使页面真实可滚动（scrollHeight 609 > clientHeight 420），按键后 `window.scrollY = 0`
- 通过额外注入的 keydown 监听记录：4 次方向键 `defaultPrevented = true`

**AC-3**
- 顺序按键结果：w→(0,-1)、d→(1,0)、s→(0,1)、a→(-1,0)、W（Shift+W，event.key="W"）→(0,-1)，全部 phase=running，控制台 0 错误

**AC-4**
- 左行中（方向 (-1,0)，蛇头 (9,11)）按 →：方向仍 (-1,0)，蛇头 (7,11)，phase=running，未触发结束

**AC-5**
- 6 次采样（间隔 130ms）：食物 (3,3)（另一次运行 (12,18)）均不与蛇身格子重叠
- 状态中食物为单个对象 `state.food`；截图中场上仅 1 个红色食物

**AC-6**
- 真实键盘：BFS 规划路径后仅用方向键把蛇开到随机食物处，得分 0→1、长度 3→4（截图 02）
- 确定性：初始 分数 0 / 长度 3 / 食物 (15,1)；在前进方向前方放置食物 (9,7)；吃到后 分数 1 / 长度 4 / 新食物 (4,2)，新食物不在蛇身，DOM 分数 “1”

**AC-7**
- 持续向上撞墙：phase=over、overReason=wall、得分 1、提示“游戏结束 / 撞到墙壁 · 本次得分 1”
- 暂停按钮 disabled；结束后再按 ↑，蛇头仍为 (1,0)，蛇身完全冻结

**AC-8**
- 长度增长到 6 后，右→下→左形成回环：phase=over、overReason=self、提示“撞到自己 · 本次得分 3”
- 500ms 后蛇身快照完全一致；再按 ← 后分数仍为 3

**AC-9**
- 连续吃 3 个：state.score=3、`#score` 文本 “3”、蛇长 6、最高分同步为 3、localStorage 为 "3"

**AC-10**
- 结束时 localStorage `snake.highScore`="3"，DOM 最高分 “3”
- F5 刷新：当前分 “0”、最高分 “3”、localStorage "3"（截图 08）
- 新建标签页重新打开 `http://localhost:8000/game/`：当前分 “0”、最高分 “3”、localStorage "3"（截图 09）

**AC-11 / AC-12**
- 阶段 A：撞墙得分 1 → 最高分 1；点击“重新开始”后最高分仍 1，分数 0，phase=ready，蛇恢复初始三节，覆盖层回到“准备开始”
- 阶段 B：最高分 3 → 重开仍 3（AC-11b）
- 重开后按 ↓：phase=running、方向 (0,1)、蛇头 (9,12)，无需刷新即可操作

**AC-13 ~ AC-16**
- 暂停（空格）：phase=paused、覆盖层“已暂停 / 按空格或 P 继续”、按钮“继续”；冻结 1300ms，蛇/食物/分数逐项相同（截图 03）
- 继续（空格）：方向与分数保持，蛇头继续前进
- 暂停中按 →：静置 2000ms 状态完全不变（phase 仍 paused）；恢复后步进节奏见 AC-15 行
- 结束后：空格与点击暂停按钮均无效，phase 保持 over，结束文案与得分不变，按钮 disabled

## 6. 控制台与网络

| 阶段 | 控制台错误 | 网络请求 |
| --- | --- | --- |
| HTTP 正常页（阶段 A） | 0 | 仅 `/game/`、`/game/style.css`、`/game/game.js`（127.0.0.1:8000） |
| HTTP `?debug=1`（阶段 B） | 0 | 仅 `/game/?debug=1`、`style.css`、`game.js`（127.0.0.1:8000） |
| `file://` 直开 | 0 | 仅 `index.html`、`style.css`、`game.js`（file:// 本地路径），外部请求 0 |

`file://` 页面同时校验了资源确已生效：`document.styleSheets.length = 1`、`body` 计算背景色 `rgb(16, 21, 28)`、Canvas 480×480、`window.__snake` 存在。

## 7. 零依赖与目录合规（AC-17 / AC-18）

```text
$ find game -maxdepth 2 \( -name package.json -o -name node_modules -o -name "*.lock" \) -print
（无输出）

$ grep -rniE "https?://|cdn|unpkg|jsdelivr|googleapis" game/
（仅命中 README 与 docs 中的说明文字，无脚本/样式/字体外链）

$ find game -type f
game.js
style.css
index.html
README.md
docs/REQUIREMENTS.md
docs/DESIGN.md
```

- 无构建链、无包管理器、无框架、无第三方资源；页面仅引用同目录 `style.css` 与 `game.js`
- 未修改或删除任何既有模板文件与 `.trae/skills/` 内容

## 8. 关键截图（绝对路径）

| 场景 | 绝对路径 |
| --- | --- |
| 初始界面 | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/01-initial.png` |
| 游戏中（真实键盘吃到 1 个食物） | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/02-ingame.png` |
| 暂停 | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/03-paused.png` |
| 游戏结束（撞墙） | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/04-gameover-wall.png` |
| 一键重开后 | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/05-restart.png` |
| 游戏结束（自撞，得分 3） | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/06-gameover-self.png` |
| `file://` 直开 | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/07-file-open.png` |
| 刷新后最高分保留 | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/08-highscore-persist.png` |
| 关闭标签页重开 | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/09-reopen-tab.png` |
| 游戏进行中（分数 3） | `/trae/shared/agv2_b4435bcb014297776c8b125456e5adc7d076316e/snake-flow/screenshots/10-ingame-score3.png` |

## 9. 失败用例详情

无。AC-1 ~ AC-19 全部通过。

测试期间出现的两次“失败”均为测试脚本自身预期错误，已修正后复测通过，**不是产品缺陷**：

1. 初次在 `ready` 状态按 ← 期望向左开局，但初始朝向为右，按 180° 规则该输入被忽略（游戏仍正常开局向右）。这与 FR-2 一致；随后改用 ↑ 验证。
2. 初次脚本在按 ↑ 后 80ms 即放置食物，早于首个 tick（120ms）使方向生效，导致食物位置与行进方向不符。调整为先等待方向生效再放置食物，复测通过。

## 10. 观察与说明（不影响验收结论）

1. 初始朝向为右；`ready` 状态下按相反方向键会被 180° 规则忽略，但按键仍会开始游戏——符合 FR-2 的行为定义。
2. 最高分在吃到食物使分数超过历史最高时即实时写入 localStorage（而非仅在游戏结束时），与 FR-5“最高分只增不减”一致；结束时再次保存。
3. 页面在标签页隐藏时会自动暂停（`visibilitychange`），属于额外健壮性行为，不与任何 AC 冲突。
4. 测试钩子仅在 `?debug=1` 时通过 `window.__snake.test` 暴露；正常页面不暴露。移动、转向、暂停、重开均由真实键盘/鼠标事件驱动；随机食物位置借助该钩子做确定性复现。
5. 本次仅在 Chrome 157（headless，真实渲染与输入）验证；未覆盖 Firefox/Safari/Edge 矩阵（AC 未要求跨浏览器矩阵）。未测试移动端触屏（需求明确为非目标）。

## 11. 声明

- 未修改、未删除被测实现及仓库既有模板/Skill 文件；`git status` 仅显示 `?? game/`。
- 未执行 `git add` / `git commit` / `git push`。
- 工作区仅包含：待测 `game/` 目录 + 本报告副本 `game/docs/TEST-REPORT.md`。
