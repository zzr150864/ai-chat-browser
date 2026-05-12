import type { Tag } from '../types'

export default function TagBadge({ tag, onRemove }: { tag: Tag; onRemove?: () => void }) {
  return (
    <span
      className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium text-white"
      style={{ backgroundColor: tag.color }}
    >
      {tag.name}
      {onRemove && (
        <button onClick={onRemove} className="hover:bg-white/20 rounded-full w-3.5 h-3.5 inline-flex items-center justify-center text-[10px]">
          ×
        </button>
      )}
    </span>
  )
}
