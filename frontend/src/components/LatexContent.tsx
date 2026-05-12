import { useMemo } from 'react'
import katex from 'katex'

// Split text into segments: normal text and LaTeX math
function parseLatex(text: string): Array<{ type: 'text' | 'math'; content: string; display?: boolean }> {
  const segments: Array<{ type: 'text' | 'math'; content: string; display?: boolean }> = []

  // Match \( ... \) inline and \[ ... \] block, with optional double-backslash escaping
  const regex = /(\\\\\[|\\\\\(|\\\[|\\\()([\s\S]*?)(\\\\\]|\\\\\)|\\\]|\\\))/g

  let last = 0
  let match: RegExpExecArray | null

  while ((match = regex.exec(text)) !== null) {
    const open = match[1]
    const body = match[2]
    const close = match[3]

    // Determine if block or inline
    const isBlock = open.includes('[') || close.includes(']')

    // Add preceding text
    if (match.index > last) {
      const txt = text.slice(last, match.index)
      if (txt.trim()) segments.push({ type: 'text', content: txt })
    }

    // Add math
    if (body.trim()) {
      segments.push({ type: 'math', content: body, display: isBlock })
    }

    last = match.index + match[0].length
  }

  // Remaining text
  if (last < text.length) {
    const txt = text.slice(last)
    if (txt.trim()) segments.push({ type: 'text', content: txt })
  }

  // If no LaTeX found, return whole text
  if (segments.length === 0) {
    segments.push({ type: 'text', content: text })
  }

  return segments
}

export default function LatexContent({ text }: { text: string }) {
  const segments = useMemo(() => parseLatex(text), [text])

  return (
    <span>
      {segments.map((seg, i) => {
        if (seg.type === 'text') {
          return <span key={i} className="whitespace-pre-wrap">{seg.content}</span>
        }
        try {
          const html = katex.renderToString(seg.content, {
            displayMode: seg.display || false,
            throwOnError: false,
            trust: true,
          })
          return <span key={i} dangerouslySetInnerHTML={{ __html: html }} />
        } catch {
          return <code key={i} className="text-red-500">{seg.content}</code>
        }
      })}
    </span>
  )
}
