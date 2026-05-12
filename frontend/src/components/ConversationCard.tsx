import { Link } from 'react-router-dom'
import type { Conversation } from '../types'
import TagBadge from './TagBadge'

const platformColors: Record<string, string> = {
  claude: 'bg-orange-100 text-orange-700',
  gemini: 'bg-blue-100 text-blue-700',
  deepseek: 'bg-green-100 text-green-700',
  doubao: 'bg-purple-100 text-purple-700',
}

export default function ConversationCard({ conv, onToggleFavorite, onToggleArchive }: {
  conv: Conversation
  onToggleFavorite?: (id: number) => void
  onToggleArchive?: (id: number) => void
}) {
  const d = conv.created_at ? new Date(conv.created_at).toLocaleDateString() : ''
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-2">
        <Link to={`/conversations/${conv.id}`} className="flex-1 min-w-0">
          <h3 className="font-medium text-gray-900 truncate hover:text-indigo-600 transition-colors">
            {conv.title}
          </h3>
        </Link>
        <div className="flex gap-1 shrink-0">
          {onToggleFavorite && (
            <button onClick={() => onToggleFavorite(conv.id)} className="text-sm p-1 hover:bg-gray-100 rounded">
              {conv.is_favorite ? '★' : '☆'}
            </button>
          )}
          {onToggleArchive && (
            <button onClick={() => onToggleArchive(conv.id)} className="text-sm p-1 hover:bg-gray-100 rounded">
              {conv.is_archived ? '📂' : '📁'}
            </button>
          )}
        </div>
      </div>
      <div className="flex items-center gap-2 mt-2 text-xs text-gray-400">
        <span className={`px-1.5 py-0.5 rounded ${platformColors[conv.platform] || 'bg-gray-100'}`}>
          {conv.platform}
        </span>
        <span>{conv.message_count} msgs</span>
        {d && <span>{d}</span>}
      </div>
      {conv.tags.length > 0 && (
        <div className="flex flex-wrap gap-1 mt-2">
          {conv.tags.map(t => <TagBadge key={t.id} tag={t} />)}
        </div>
      )}
    </div>
  )
}
