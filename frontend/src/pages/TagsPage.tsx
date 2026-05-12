import { useState } from 'react'
import { useTags } from '../hooks/useTags'
import { useLanguage } from '../i18n/LanguageContext'

const presetColors = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4']

export default function TagsPage() {
  const { t } = useLanguage()
  const { tags, loading, createTag, updateTag, deleteTag } = useTags()
  const [newName, setNewName] = useState('')
  const [newColor, setNewColor] = useState(presetColors[0])
  const [editingId, setEditingId] = useState<number | null>(null)

  const handleCreate = async () => {
    if (!newName.trim()) return
    await createTag(newName.trim(), newColor)
    setNewName('')
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-xl font-bold text-gray-800 mb-4">{t('manageTags')}</h2>

      <div className="flex gap-2 mb-6">
        <input
          type="text"
          value={newName}
          onChange={e => setNewName(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleCreate()}
          placeholder={t('newTag')}
          className="flex-1 border border-gray-200 rounded-lg px-3 py-1.5 text-sm"
        />
        <div className="flex gap-1">
          {presetColors.map(c => (
            <button
              key={c}
              onClick={() => setNewColor(c)}
              className={`w-6 h-6 rounded-full border-2 ${newColor === c ? 'border-gray-800' : 'border-transparent'}`}
              style={{ backgroundColor: c }}
            />
          ))}
        </div>
        <button onClick={handleCreate} className="px-4 py-1.5 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700">
          {t('add')}
        </button>
      </div>

      {loading ? (
        <div className="text-center py-8 text-gray-400">{t('loading')}</div>
      ) : tags.length === 0 ? (
        <div className="text-center py-8 text-gray-400">{t('noTags')}</div>
      ) : (
        <div className="space-y-2">
          {tags.map(tag => (
            <div key={tag.id} className="flex items-center gap-3 bg-white rounded-xl border border-gray-200 p-3">
              <span
                className="w-3 h-3 rounded-full shrink-0"
                style={{ backgroundColor: tag.color }}
              />
              {editingId === tag.id ? (
                <input
                  autoFocus
                  defaultValue={tag.name}
                  onBlur={e => { updateTag(tag.id, { name: e.target.value }); setEditingId(null) }}
                  onKeyDown={e => { if (e.key === 'Enter') { updateTag(tag.id, { name: (e.target as HTMLInputElement).value }); setEditingId(null) } }}
                  className="flex-1 border border-gray-200 rounded px-2 py-0.5 text-sm"
                />
              ) : (
                <span className="flex-1 text-sm font-medium text-gray-700 cursor-pointer" onClick={() => setEditingId(tag.id)}>
                  {tag.name}
                </span>
              )}
              <span className="text-xs text-gray-400">{tag.conversation_count} {t('convs')}</span>
              <button onClick={() => deleteTag(tag.id)} className="text-xs text-red-400 hover:text-red-600">{t('delete')}</button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
