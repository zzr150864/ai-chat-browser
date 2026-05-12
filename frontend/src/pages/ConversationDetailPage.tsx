import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import type { ConversationDetail } from '../types'
import { fetchConversation, updateConversation, deleteConversation, addTagToConversation, removeTagFromConversation } from '../api/client'
import { useTags } from '../hooks/useTags'
import { useLanguage } from '../i18n/LanguageContext'
import MessageBubble from '../components/MessageBubble'
import TagBadge from '../components/TagBadge'

export default function ConversationDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { t } = useLanguage()
  const [conv, setConv] = useState<ConversationDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const { tags } = useTags()
  const [showDelete, setShowDelete] = useState(false)

  useEffect(() => {
    if (!id) return
    setLoading(true)
    fetchConversation(Number(id))
      .then(r => setConv(r.data))
      .finally(() => setLoading(false))
  }, [id])

  const handleToggleFav = async () => {
    if (!conv) return
    await updateConversation(conv.id, { is_favorite: !conv.is_favorite })
    setConv({ ...conv, is_favorite: !conv.is_favorite })
  }

  const handleToggleArchive = async () => {
    if (!conv) return
    await updateConversation(conv.id, { is_archived: !conv.is_archived })
    setConv({ ...conv, is_archived: !conv.is_archived })
  }

  const handleDelete = async () => {
    if (!conv) return
    await deleteConversation(conv.id)
    navigate('/browse')
  }

  const handleAddTag = async (tagId: number) => {
    if (!conv) return
    await addTagToConversation(conv.id, tagId)
    const r = await fetchConversation(conv.id)
    setConv(r.data)
  }

  const handleRemoveTag = async (tagId: number) => {
    if (!conv) return
    await removeTagFromConversation(conv.id, tagId)
    setConv({ ...conv, tags: conv.tags.filter(tag => tag.id !== tagId) })
  }

  const availableTags = tags.filter(tag => !conv?.tags.find(ct => ct.id === tag.id))

  if (loading) return <div className="text-center py-12 text-gray-400">{t('loading')}</div>
  if (!conv) return <div className="text-center py-12 text-gray-400">Conversation not found</div>

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex items-center gap-3 mb-6">
        <button onClick={() => navigate(-1)} className="text-gray-400 hover:text-gray-600 text-lg">←</button>
        <h2 className="text-xl font-bold text-gray-800 flex-1">{conv.title}</h2>
        <button onClick={handleToggleFav} className={`text-lg ${conv.is_favorite ? 'text-yellow-500' : 'text-gray-300'}`}>
          {conv.is_favorite ? '★' : '☆'}
        </button>
        <button onClick={handleToggleArchive} className="text-sm text-gray-500 hover:text-gray-700">
          {conv.is_archived ? t('unarchive') : t('archive')}
        </button>
        <button onClick={() => setShowDelete(true)} className="text-sm text-red-500 hover:text-red-700">{t('delete')}</button>
      </div>

      <div className="flex items-center gap-2 mb-4 text-sm text-gray-400">
        <span className="capitalize">{conv.platform}</span>
        <span>·</span>
        <span>{conv.message_count} {t('messages')}</span>
        {conv.created_at && <><span>·</span><span>{new Date(conv.created_at).toLocaleDateString()}</span></>}
      </div>

      <div className="flex flex-wrap items-center gap-2 mb-6">
        {conv.tags.map(tag => (
          <TagBadge key={tag.id} tag={tag} onRemove={() => handleRemoveTag(tag.id)} />
        ))}
        {availableTags.length > 0 && (
          <select
            value=""
            onChange={e => { if (e.target.value) handleAddTag(Number(e.target.value)) }}
            className="border border-dashed border-gray-300 rounded-full px-2 py-0.5 text-xs text-gray-400 bg-white"
          >
            <option value="">+ {t('tag')}</option>
            {availableTags.map(tag => <option key={tag.id} value={tag.id}>{tag.name}</option>)}
          </select>
        )}
      </div>

      <div className="space-y-1">
        {conv.messages.map(m => (
          <MessageBubble key={m.id} message={m} />
        ))}
      </div>

      {showDelete && (
        <div className="fixed inset-0 bg-black/30 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 max-w-sm w-full shadow-xl">
            <p className="text-gray-800 mb-4">{t('confirmDelete')}</p>
            <div className="flex justify-end gap-2">
              <button onClick={() => setShowDelete(false)} className="px-4 py-2 text-sm rounded-lg border border-gray-200">{t('cancel')}</button>
              <button onClick={handleDelete} className="px-4 py-2 text-sm rounded-lg bg-red-600 text-white">{t('delete')}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
