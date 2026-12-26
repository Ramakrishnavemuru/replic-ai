import { useRef, useState, useEffect } from 'react'
import { EditorView, lineNumbers, Decoration, highlightActiveLine } from '@codemirror/view'
import { EditorState } from '@codemirror/state'
import { syntaxHighlighting, HighlightStyle } from '@codemirror/language'
import { tags } from '@lezer/highlight'
import { python } from '@codemirror/lang-python'
import { Copy, Download } from 'lucide-react'

const syntax = HighlightStyle.define([
  { tag: [tags.keyword, tags.operatorKeyword], color: '#ceb0ff' },
  { tag: [tags.string, tags.regexp], color: '#79e9cc' },
  { tag: tags.comment, color: '#9badc7', fontStyle: 'italic' },
  { tag: [tags.number, tags.bool], color: '#ffca81' },
  { tag: [tags.function(tags.variableName), tags.propertyName], color: '#72d4ff' },
])
export default function CodeView({
  code,
  name = 'experiment',
  changed = [],
}: {
  code: string
  name?: string
  changed?: number[]
}) {
  const editor = useRef<HTMLDivElement>(null)
  const [status, set] = useState('')
  const marks = changed.join(',')
  useEffect(() => {
    const doc = EditorState.create({ doc: code }).doc
    const line = Decoration.line({ class: 'changedLine' })
    const ranges = marks
      .split(',')
      .map(Number)
      .filter((n) => n > 0 && n <= doc.lines)
      .map((n) => line.range(doc.line(n).from))
    const view = new EditorView({
      parent: editor.current!,
      doc,
      extensions: [
        EditorState.readOnly.of(true),
        EditorView.editable.of(false),
        lineNumbers(),
        python(),
        syntaxHighlighting(syntax),
        highlightActiveLine(),
        EditorView.decorations.of(Decoration.set(ranges, true)),
        EditorView.contentAttributes.of({ tabindex: '0', 'aria-label': name + ' Python source, read only' }),
        EditorView.theme(
          {
            '&': { color: '#e0ebfb', backgroundColor: '#0c1626' },
            '.cm-scroller': {
              fontFamily: 'var(--mono)',
              fontSize: '12px',
              overflow: 'auto',
              maxHeight: '54dvh',
            },
            '.cm-gutters': { backgroundColor: '#111e33', color: '#a3b5cf', border: 'none' },
            '.changedLine': { backgroundColor: '#4edfb32a', boxShadow: 'inset 3px 0 #37cfb6' },
          },
          { dark: true },
        ),
      ],
    })
    set('')
    return () => view.destroy()
  }, [code, name, marks])
  return (
    <div className="codeFrame">
      <div className="row">
        <strong>{name}.py</strong>
        <small role="status">{status || 'Read only'}</small>
        <button
          type="button"
          onClick={async () => {
            try {
              await navigator.clipboard.writeText(code)
              set('Copied')
            } catch {
              set('Select code to copy manually')
            }
          }}
        >
          <Copy size={14} />
          Copy
        </button>
        <button
          type="button"
          onClick={() => {
            const a = document.createElement('a')
            a.href = URL.createObjectURL(new Blob([code], { type: 'text/plain' }))
            a.download = name + '.py'
            a.click()
            setTimeout(() => URL.revokeObjectURL(a.href), 1000)
          }}
        >
          <Download size={14} />
          Python
        </button>
      </div>
      <div ref={editor} />
    </div>
  )
}
