import type { PromptDecoration, Register } from 'claude-code'

// Keyboard selection for the prompt box. The editor already moves the cursor
// for shift, shift+option and shift+cmd arrows; this remembers where the move
// began, paints the span, and makes the next edit replace it.

type Selection = { text: string; anchor: number; head: number }

const MOVES = new Set(['left', 'right', 'up', 'down', 'home', 'end'])

let selection: Selection | undefined

const from = (s: Selection) => Math.min(s.anchor, s.head)
const to = (s: Selection) => Math.max(s.anchor, s.head)

const paint = (s: Selection | undefined): PromptDecoration[] =>
  s && s.anchor !== s.head
    ? [{ start: from(s), end: to(s), backgroundColor: 'suggestion', color: 'inverseText' }]
    : []

/** The selection, if it is not empty and still describes this draft. */
const active = (text: string) =>
  selection && selection.text === text && selection.anchor !== selection.head
    ? selection
    : undefined

const extend = (text: string, cursor: number, head: number) => {
  const anchor = selection?.text === text ? selection.anchor : cursor
  selection = { text, anchor, head }
  return selection
}

/** One line up or down, or the draft's start or end past the last line. */
const vertical = (text: string, cursor: number, key: string) => {
  const lineStart = text.lastIndexOf('\n', cursor - 1) + 1
  const lineEnd = text.indexOf('\n', cursor)
  const column = cursor - lineStart
  if (key === 'up') {
    if (lineStart === 0) return 0
    const previous = text.lastIndexOf('\n', lineStart - 2) + 1
    return Math.min(previous + column, lineStart - 1)
  }
  if (lineEnd === -1) return text.length
  const next = lineEnd + 1
  const nextEnd = text.indexOf('\n', next)
  return Math.min(next + column, nextEnd === -1 ? text.length : nextEnd)
}

export const register: Register = on => {
  // Shift+up and shift+down are bound to effort. In a draft they select.
  on('ui.key', { component: 'Prompt', key: ['up', 'down'], shift: true }, async ($, e, next) => {
    const { text, cursor } = await $.prompt.read()
    if (text === '') return next(e)
    const s = extend(text, cursor, vertical(text, cursor, e.key))
    await $.prompt.fill({ text, cursor: s.head, decorations: paint(s) })
    return {}
  })

  // Cmd+C and Cmd+X: hooks never hear Cmd keys, so iTerm sends these instead.
  on('ui.key', { component: 'Prompt', key: ['f9', 'f10'], ctrl: true, shift: true }, async ($, e) => {
    const { text } = await $.prompt.read()
    const s = active(text)
    if (!s) return {}
    const copied = await $.ui.copy({ text: text.slice(from(s), to(s)) })
    if (!copied.isCopied) {
      $.ui.toast('Could not copy the selection')
      return {}
    }
    // Cut only the draft that was copied, not one typed into meanwhile.
    if (e.key === 'f10' && (await $.prompt.read()).text === text) {
      selection = undefined
      await $.prompt.fill({ text: text.slice(0, from(s)) + text.slice(to(s)), cursor: from(s) })
    }
    return {}
  })

  // Keys that end a selection, including where the editor would see no edit
  // (backspace at the draft's start, left with the cursor already there).
  on(
    'ui.key',
    { component: 'Prompt', key: ['left', 'right', 'up', 'down', 'home', 'end', 'backspace', 'delete', 'escape'] },
    async ($, e, next) => {
      if (!selection || (e.shift && MOVES.has(e.key))) return next(e)
      const { text, cursor } = await $.prompt.read()
      const s = active(text)
      if (!s) {
        selection = undefined
        return next(e)
      }
      if (e.key === 'escape') {
        selection = undefined
        await $.prompt.fill({ text, cursor, decorations: [] })
        await $.prompt.paint({ text, decorations: [] })
        return {}
      }
      if ((e.key === 'left' || e.key === 'right') && !e.meta && !e.ctrl) {
        selection = undefined
        await $.prompt.fill({ text, cursor: e.key === 'left' ? from(s) : to(s), decorations: [] })
        await $.prompt.paint({ text, decorations: [] })
        return {}
      }
      if (MOVES.has(e.key)) {
        selection = undefined
        await $.prompt.fill({ text, cursor, decorations: [] })
        await $.prompt.paint({ text, decorations: [] })
        return next(e)
      }
      const isNoEdit = e.key === 'backspace' ? cursor === 0 : cursor === text.length
      if (!isNoEdit) return next(e)
      selection = undefined
      await $.prompt.fill({ text: text.slice(0, from(s)) + text.slice(to(s)), cursor: from(s) })
      return {}
    },
  )

  on('prompt.edit', async ($, e, next) => {
    const isMove = e.inputText === '' && e.start === e.end
    if (isMove && e.key?.shift && MOVES.has(e.key.key)) {
      const box = await next(e)
      const s = extend(e.text, e.cursor, box.cursor)
      return { ...box, decorations: [...(box.decorations ?? []), ...paint(s)] }
    }
    const s = active(e.text)
    selection = undefined
    if (!s || isMove) return next(e)
    // Typing, pasting or deleting acts on the selected span.
    return next({ ...e, start: from(s), end: to(s) })
  })

  on('prompt.change', ($, e, next) => {
    if (selection && e.text !== selection.text) selection = undefined
    return next(e)
  })
}
