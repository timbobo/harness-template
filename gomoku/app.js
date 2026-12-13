;(function () {
  'use strict'

  const BOARD_SIZE = 15
  const POINT_COUNT = BOARD_SIZE * BOARD_SIZE
  const BLACK = 1
  const WHITE = 2

  const DIRECTIONS = [
    [0, 1],
    [1, 0],
    [1, 1],
    [1, -1],
  ]

  const STAR_POINTS = [
    [3, 3],
    [3, 11],
    [7, 7],
    [11, 3],
    [11, 11],
  ]

  const canvas = document.getElementById('board')
  const statusEl = document.getElementById('status')
  const restartButton = document.getElementById('restart')
  const ctx = canvas.getContext('2d')

  let state = createState()
  let layout = computeLayout(300)
  let dpr = 1

  function createState() {
    return {
      board: new Int8Array(POINT_COUNT),
      current: BLACK,
      status: 'playing',
      winner: 0,
      lastMove: null,
      moveCount: 0,
      history: [],
    }
  }

  function computeLayout(size) {
    const pad = size * 0.055
    const cell = (size - 2 * pad) / (BOARD_SIZE - 1)
    return { size, pad, cell, stoneRadius: cell * 0.42 }
  }

  function checkWin(board, row, col, player) {
    return DIRECTIONS.some(([dr, dc]) => {
      let count = 1

      for (const sign of [1, -1]) {
        let r = row + dr * sign
        let c = col + dc * sign

        while (
          r >= 0 &&
          r < BOARD_SIZE &&
          c >= 0 &&
          c < BOARD_SIZE &&
          board[r * BOARD_SIZE + c] === player
        ) {
          count += 1
          r += dr * sign
          c += dc * sign
        }
      }

      return count >= 5
    })
  }

  function placeStone(row, col) {
    if (!Number.isInteger(row) || !Number.isInteger(col)) return 'out-of-range'
    if (row < 0 || row >= BOARD_SIZE || col < 0 || col >= BOARD_SIZE) return 'out-of-range'
    if (state.status !== 'playing') return 'finished'

    const index = row * BOARD_SIZE + col
    if (state.board[index] !== 0) return 'occupied'

    const player = state.current
    state.board[index] = player
    state.moveCount += 1
    state.lastMove = { row, col }
    state.history.push({ row, col, player })

    if (checkWin(state.board, row, col, player)) {
      state.status = player === BLACK ? 'black-win' : 'white-win'
      state.winner = player
    } else if (state.moveCount === POINT_COUNT) {
      state.status = 'draw'
    } else {
      state.current = player === BLACK ? WHITE : BLACK
    }

    return 'placed'
  }

  function statusText() {
    if (state.status === 'black-win') return '黑方获胜'
    if (state.status === 'white-win') return '白方获胜'
    if (state.status === 'draw') return '和棋'
    return state.current === BLACK ? '当前行棋：黑方' : '当前行棋：白方'
  }

  function drawStone(row, col, player) {
    const x = layout.pad + col * layout.cell
    const y = layout.pad + row * layout.cell

    ctx.beginPath()
    ctx.arc(x, y, layout.stoneRadius, 0, Math.PI * 2)

    if (player === BLACK) {
      ctx.fillStyle = '#1c1c1c'
      ctx.fill()
    } else {
      ctx.fillStyle = '#f8f5ec'
      ctx.fill()
      ctx.strokeStyle = '#3b3127'
      ctx.lineWidth = Math.max(1.2, layout.cell * 0.035)
      ctx.stroke()
    }
  }

  function drawLastMove() {
    if (!state.lastMove) return

    const { row, col } = state.lastMove
    const player = state.board[row * BOARD_SIZE + col]
    if (!player) return

    const x = layout.pad + col * layout.cell
    const y = layout.pad + row * layout.cell

    ctx.beginPath()
    ctx.fillStyle = player === BLACK ? '#f5f1e6' : '#161616'
    ctx.arc(x, y, layout.stoneRadius * 0.34, 0, Math.PI * 2)
    ctx.fill()
  }

  function drawBoard() {
    const { size, pad, cell } = layout

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    ctx.clearRect(0, 0, size, size)

    ctx.fillStyle = '#d9b168'
    ctx.fillRect(0, 0, size, size)

    const frameWidth = Math.max(2, size * 0.004)
    ctx.strokeStyle = '#6b4a25'
    ctx.lineWidth = frameWidth
    ctx.strokeRect(frameWidth / 2, frameWidth / 2, size - frameWidth, size - frameWidth)

    ctx.strokeStyle = 'rgba(58, 38, 16, 0.8)'
    ctx.lineWidth = Math.max(1, size * 0.0012)
    ctx.beginPath()
    for (let i = 0; i < BOARD_SIZE; i += 1) {
      const offset = pad + i * cell
      ctx.moveTo(pad, offset)
      ctx.lineTo(size - pad, offset)
      ctx.moveTo(offset, pad)
      ctx.lineTo(offset, size - pad)
    }
    ctx.stroke()

    const starRadius = Math.max(1.5, cell * 0.09)
    ctx.fillStyle = '#3f2a12'
    for (const [row, col] of STAR_POINTS) {
      ctx.beginPath()
      ctx.arc(pad + col * cell, pad + row * cell, starRadius, 0, Math.PI * 2)
      ctx.fill()
    }

    for (let row = 0; row < BOARD_SIZE; row += 1) {
      for (let col = 0; col < BOARD_SIZE; col += 1) {
        const player = state.board[row * BOARD_SIZE + col]
        if (player !== 0) drawStone(row, col, player)
      }
    }

    drawLastMove()
  }

  function render() {
    statusEl.textContent = statusText()
    statusEl.dataset.status = state.status
    drawBoard()
  }

  function resizeCanvas() {
    const rect = canvas.getBoundingClientRect()
    const size = Math.min(rect.width, rect.height) || 300

    dpr = window.devicePixelRatio || 1
    canvas.width = Math.round(size * dpr)
    canvas.height = Math.round(size * dpr)
    layout = computeLayout(size)
    drawBoard()
  }

  function resetGame() {
    state = createState()
    render()
  }

  function snapshot() {
    return {
      board: Array.from(state.board),
      current: state.current,
      status: state.status,
      winner: state.winner,
      moveCount: state.moveCount,
      lastMove: state.lastMove ? { ...state.lastMove } : null,
    }
  }

  function loadBoardState(cells) {
    const board = new Int8Array(POINT_COUNT)
    let moveCount = 0

    for (let i = 0; i < POINT_COUNT; i += 1) {
      const value = cells[i]
      if (value === BLACK || value === WHITE) {
        board[i] = value
        moveCount += 1
      }
    }

    state = {
      board,
      current: moveCount % 2 === 0 ? BLACK : WHITE,
      status: moveCount === POINT_COUNT ? 'draw' : 'playing',
      winner: 0,
      lastMove: null,
      moveCount,
      history: [],
    }

    render()
    return snapshot()
  }

  canvas.addEventListener('click', (event) => {
    const rect = canvas.getBoundingClientRect()
    if (!rect.width || !rect.height) return

    const scale = layout.size / rect.width
    const x = (event.clientX - rect.left) * scale
    const y = (event.clientY - rect.top) * scale
    const col = Math.round((x - layout.pad) / layout.cell)
    const row = Math.round((y - layout.pad) / layout.cell)

    if (row < 0 || row >= BOARD_SIZE || col < 0 || col >= BOARD_SIZE) return
    if (placeStone(row, col) === 'placed') render()
  })

  restartButton.addEventListener('click', resetGame)
  window.addEventListener('resize', resizeCanvas)

  if (new URLSearchParams(location.search).get('test') === '1') {
    window.__gomokuTest = {
      getState() {
        return snapshot()
      },
      place(row, col) {
        const code = placeStone(row, col)
        if (code === 'placed') render()
        return {
          code,
          status: state.status,
          winner: state.winner,
          current: state.current,
          moveCount: state.moveCount,
          lastMove: state.lastMove ? { ...state.lastMove } : null,
        }
      },
      play(moves) {
        const results = []

        for (const move of moves) {
          const row = Array.isArray(move) ? move[0] : move.row
          const col = Array.isArray(move) ? move[1] : move.col
          results.push(placeStone(row, col))
        }

        render()
        return { results, state: snapshot() }
      },
      loadBoard(cells) {
        return loadBoardState(cells)
      },
      fillDraw() {
        resetGame()

        const cells = new Array(POINT_COUNT)
        for (let row = 0; row < BOARD_SIZE; row += 1) {
          for (let col = 0; col < BOARD_SIZE; col += 1) {
            cells[row * BOARD_SIZE + col] = (row + 2 * col) % 4 < 2 ? BLACK : WHITE
          }
        }

        return loadBoardState(cells)
      },
      reset() {
        resetGame()
        return snapshot()
      },
    }
  }

  resizeCanvas()
  render()
})()
