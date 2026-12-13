(function () {
  'use strict';

  var CONFIG = Object.freeze({
    cols: 20,
    rows: 20,
    cell: 24,
    tickMs: 120,
    initialLength: 3,
    highScoreKey: 'snake.highScore'
  });

  var VIEW_SIZE = CONFIG.cols * CONFIG.cell;

  var canvas = document.getElementById('board');
  var ctx = canvas.getContext('2d');
  var scoreEl = document.getElementById('score');
  var highScoreEl = document.getElementById('highScore');
  var pauseBtn = document.getElementById('pauseBtn');
  var overlay = document.getElementById('overlay');
  var overlayTitle = document.getElementById('overlayTitle');
  var overlayDetail = document.getElementById('overlayDetail');
  var restartBtn = document.getElementById('restartBtn');

  // 唯一事实来源：索引 0 为蛇头，按「头 -> 尾」排列。
  var state = null;
  var timerId = null;

  // ---------- 生命周期 / 状态机 ----------

  function createInitialState(highScore) {
    return {
      phase: 'ready',
      snake: [
        { x: 9, y: 10 },
        { x: 8, y: 10 },
        { x: 7, y: 10 }
      ],
      direction: { x: 1, y: 0 },
      directionQueue: [],
      food: null,
      score: 0,
      highScore: highScore,
      overReason: null
    };
  }

  function resetGame() {
    clearTick();
    state = createInitialState(state.highScore);
    state.food = placeFood();
    renderHud();
    renderOverlay();
    draw();
  }

  function startGame() {
    if (state.phase !== 'ready') return;
    state.phase = 'running';
    renderHud();
    renderOverlay();
    draw();
    scheduleNextTick();
  }

  function togglePause() {
    if (state.phase === 'running') {
      clearTick();
      state.phase = 'paused';
      renderHud();
      renderOverlay();
      draw();
    } else if (state.phase === 'paused') {
      state.phase = 'running';
      renderHud();
      renderOverlay();
      draw();
      scheduleNextTick();
    }
  }

  function endGame(reason) {
    clearTick();
    state.phase = 'over';
    state.overReason = reason;
    if (state.score > state.highScore) {
      state.highScore = state.score;
    }
    saveHighScore(state.highScore);
    renderHud();
    renderOverlay();
    draw();
  }

  // ---------- 循环 ----------

  function clearTick() {
    if (timerId !== null) {
      clearTimeout(timerId);
      timerId = null;
    }
  }

  function scheduleNextTick() {
    clearTick();
    if (state.phase !== 'running') return;
    timerId = setTimeout(function () {
      timerId = null;
      if (state.phase !== 'running') return;
      tick();
      if (state.phase === 'running') scheduleNextTick();
    }, CONFIG.tickMs);
  }

  function tick() {
    if (state.phase !== 'running') return;
    if (state.directionQueue.length > 0) {
      state.direction = state.directionQueue.shift();
    }

    var next = getNextHead();

    if (isOutOfBounds(next)) {
      endGame('wall');
      return;
    }

    var willEat = !!(state.food && next.x === state.food.x && next.y === state.food.y);
    // 不吃食物时尾巴本 tick 会让位，因此自撞检测排除尾节点。
    var body = willEat ? state.snake : state.snake.slice(0, -1);
    if (isOnSnake(next, body)) {
      endGame('self');
      return;
    }

    state.snake.unshift(next);
    if (!willEat) {
      state.snake.pop();
    } else {
      addScore();
      state.food = placeFood();
      if (!state.food) {
        endGame('win');
        return;
      }
      renderHud();
    }
    draw();
  }

  // ---------- 输入 ----------

  function normalizeKey(event) {
    var key = event.key;
    if (typeof key === 'string' && key.length === 1) {
      key = key.toLowerCase();
    }
    switch (key) {
      case 'ArrowUp':
      case 'w':
        return { x: 0, y: -1 };
      case 'ArrowDown':
      case 's':
        return { x: 0, y: 1 };
      case 'ArrowLeft':
      case 'a':
        return { x: -1, y: 0 };
      case 'ArrowRight':
      case 'd':
        return { x: 1, y: 0 };
      case ' ':
      case 'p':
        return 'pause';
    }
    switch (event.code) {
      case 'KeyW':
        return { x: 0, y: -1 };
      case 'KeyS':
        return { x: 0, y: 1 };
      case 'KeyA':
        return { x: -1, y: 0 };
      case 'KeyD':
        return { x: 1, y: 0 };
      case 'Space':
      case 'KeyP':
        return 'pause';
    }
    return null;
  }

  function isOpposite(a, b) {
    return a.x === -b.x && a.y === -b.y;
  }

  function sameDirection(a, b) {
    return a.x === b.x && a.y === b.y;
  }

  function enqueueDirection(dir) {
    if (!dir) return false;
    var base = state.directionQueue.length > 0
      ? state.directionQueue[state.directionQueue.length - 1]
      : state.direction;
    if (sameDirection(dir, base) || isOpposite(dir, base)) return false;
    if (state.directionQueue.length >= 2) return false;
    state.directionQueue.push({ x: dir.x, y: dir.y });
    return true;
  }

  function handleKeydown(event) {
    var action = normalizeKey(event);
    if (!action) return;

    if (action === 'pause') {
      event.preventDefault();
      if (event.repeat) return;
      if (state.phase === 'running' || state.phase === 'paused') {
        togglePause();
      }
      return;
    }

    if (state.phase === 'over') return;
    event.preventDefault();

    if (state.phase === 'ready') {
      enqueueDirection(action);
      startGame();
    } else {
      enqueueDirection(action);
    }
  }

  // ---------- 规则 ----------

  function getNextHead() {
    var head = state.snake[0];
    return {
      x: head.x + state.direction.x,
      y: head.y + state.direction.y
    };
  }

  function isOutOfBounds(p) {
    return p.x < 0 || p.x >= CONFIG.cols || p.y < 0 || p.y >= CONFIG.rows;
  }

  function isOnSnake(p, body) {
    for (var i = 0; i < body.length; i += 1) {
      if (body[i].x === p.x && body[i].y === p.y) return true;
    }
    return false;
  }

  function freeCells() {
    var occupied = {};
    for (var i = 0; i < state.snake.length; i += 1) {
      occupied[state.snake[i].x + ',' + state.snake[i].y] = true;
    }
    var cells = [];
    for (var y = 0; y < CONFIG.rows; y += 1) {
      for (var x = 0; x < CONFIG.cols; x += 1) {
        if (!occupied[x + ',' + y]) cells.push({ x: x, y: y });
      }
    }
    return cells;
  }

  function placeFood() {
    var cells = freeCells();
    if (cells.length === 0) return null;
    return cells[Math.floor(Math.random() * cells.length)];
  }

  // ---------- 分数 / 持久化 ----------

  function addScore() {
    state.score += 1;
    if (state.score > state.highScore) {
      state.highScore = state.score;
      saveHighScore(state.highScore);
    }
  }

  function loadHighScore() {
    try {
      var raw = window.localStorage.getItem(CONFIG.highScoreKey);
      var value = parseInt(raw, 10);
      return Number.isInteger(value) && value >= 0 ? value : 0;
    } catch (error) {
      return 0;
    }
  }

  function saveHighScore(value) {
    try {
      window.localStorage.setItem(CONFIG.highScoreKey, String(value));
    } catch (error) {
      // 隐私模式等场景下写入失败：保留内存值，不影响游戏。
    }
  }

  // ---------- 渲染 ----------

  function setupCanvas() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = VIEW_SIZE * dpr;
    canvas.height = VIEW_SIZE * dpr;
    canvas.style.width = VIEW_SIZE + 'px';
    canvas.style.height = VIEW_SIZE + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function drawCell(p, color, inset) {
    ctx.fillStyle = color;
    ctx.fillRect(
      p.x * CONFIG.cell + inset,
      p.y * CONFIG.cell + inset,
      CONFIG.cell - inset * 2,
      CONFIG.cell - inset * 2
    );
  }

  function draw() {
    ctx.clearRect(0, 0, VIEW_SIZE, VIEW_SIZE);
    ctx.fillStyle = '#0b0f14';
    ctx.fillRect(0, 0, VIEW_SIZE, VIEW_SIZE);

    ctx.strokeStyle = '#1d2733';
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (var i = 1; i < CONFIG.cols; i += 1) {
      var pos = i * CONFIG.cell + 0.5;
      ctx.moveTo(pos, 0);
      ctx.lineTo(pos, VIEW_SIZE);
      ctx.moveTo(0, pos);
      ctx.lineTo(VIEW_SIZE, pos);
    }
    ctx.stroke();

    if (state.food) {
      drawCell(state.food, '#ff5a5f', 4);
    }

    for (var j = state.snake.length - 1; j >= 1; j -= 1) {
      drawCell(state.snake[j], '#35c46a', 2);
    }
    drawCell(state.snake[0], '#7ef2a8', 1);
  }

  function renderHud() {
    document.body.dataset.phase = state.phase;
    scoreEl.textContent = String(state.score);
    highScoreEl.textContent = String(state.highScore);

    var canPause = state.phase === 'running' || state.phase === 'paused';
    pauseBtn.disabled = !canPause;
    pauseBtn.textContent = state.phase === 'paused' ? '继续' : '暂停';
  }

  function renderOverlay() {
    if (state.phase === 'running') {
      overlay.hidden = true;
      restartBtn.hidden = true;
      return;
    }

    overlay.hidden = false;
    if (state.phase === 'ready') {
      overlayTitle.textContent = '准备开始';
      overlayDetail.textContent = '按方向键或 WASD 开始游戏';
      restartBtn.hidden = true;
    } else if (state.phase === 'paused') {
      overlayTitle.textContent = '已暂停';
      overlayDetail.textContent = '按空格或 P 继续';
      restartBtn.hidden = true;
    } else {
      overlayTitle.textContent = state.overReason === 'win' ? '你填满了棋盘！' : '游戏结束';
      var reasonText = state.overReason === 'wall'
        ? '撞到墙壁'
        : state.overReason === 'self' ? '撞到自己' : '棋盘已满';
      overlayDetail.textContent = reasonText + ' · 本次得分 ' + state.score;
      restartBtn.hidden = false;
    }
  }

  // ---------- 调试 ----------

  function copyPoint(p) {
    return p ? { x: p.x, y: p.y } : null;
  }

  function getState() {
    return {
      phase: state.phase,
      snake: state.snake.map(copyPoint),
      direction: copyPoint(state.direction),
      directionQueue: state.directionQueue.map(copyPoint),
      food: copyPoint(state.food),
      score: state.score,
      highScore: state.highScore,
      overReason: state.overReason,
      config: {
        cols: CONFIG.cols,
        rows: CONFIG.rows,
        cell: CONFIG.cell,
        tickMs: CONFIG.tickMs,
        initialLength: CONFIG.initialLength
      }
    };
  }

  function directionByName(name) {
    switch (name) {
      case 'up': return { x: 0, y: -1 };
      case 'down': return { x: 0, y: 1 };
      case 'left': return { x: -1, y: 0 };
      case 'right': return { x: 1, y: 0 };
      default: return null;
    }
  }

  function exposeDebugApi() {
    var api = {
      getState: getState
    };

    if (new URLSearchParams(window.location.search).get('debug') === '1') {
      api.test = Object.freeze({
        start: function () {
          startGame();
        },
        pause: function () {
          if (state.phase === 'running') togglePause();
        },
        resume: function () {
          if (state.phase === 'paused') togglePause();
        },
        setDirection: function (name) {
          return enqueueDirection(directionByName(name));
        },
        placeFood: function (x, y) {
          if (!Number.isInteger(x) || !Number.isInteger(y)) return false;
          if (x < 0 || x >= CONFIG.cols || y < 0 || y >= CONFIG.rows) return false;
          if (isOnSnake({ x: x, y: y }, state.snake)) return false;
          state.food = { x: x, y: y };
          draw();
          return true;
        },
        step: function () {
          if (state.phase !== 'running') return;
          clearTick();
          tick();
          if (state.phase === 'running') scheduleNextTick();
        }
      });
    }

    window.__snake = Object.freeze(api);
  }

  // ---------- 初始化 ----------

  function init() {
    setupCanvas();
    state = createInitialState(loadHighScore());
    resetGame();

    window.addEventListener('keydown', handleKeydown, { passive: false });

    pauseBtn.addEventListener('click', function () {
      togglePause();
      pauseBtn.blur();
    });

    restartBtn.addEventListener('click', function () {
      resetGame();
      restartBtn.blur();
    });

    document.addEventListener('visibilitychange', function () {
      if (document.hidden && state.phase === 'running') {
        togglePause();
      }
    });

    exposeDebugApi();
  }

  init();
})();
