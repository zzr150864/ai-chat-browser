import { useState } from 'react'
import { useConversations } from '../hooks/useConversations'
import { useTags } from '../hooks/useTags'
import { updateConversation } from '../api/client'
import { useLanguage } from '../i18n/LanguageContext'
import ConversationCard from '../components/ConversationCard'
import FilterBar from '../components/FilterBar'
import Pagination from '../components/Pagination'

export default function BrowsePage() {
  const { t } = useLanguage()
  const [filters, setFilters] = useState<Record<string, string | number | boolean | undefined>>({})
  const { conversations, total, totalPages, page, loading, setPage } = useConversations(filters)
  const { tags } = useTags()

  const handleToggleFavorite = async (id: number) => {
    const c = conversations.find(x => x.id === id)
    if (c) {
      await updateConversation(id, { is_favorite: !c.is_favorite })
      setPage(page)
    }
  }

  const handleToggleArchive = async (id: number) => {
    const c = conversations.find(x => x.id === id)
    if (c) {
      await updateConversation(id, { is_archived: !c.is_archived })
      setPage(page)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-gray-800">{t('browseConversations')}</h2>
        <span className="text-sm text-gray-400">{total} {t('total')}</span>
      </div>
      <FilterBar tags={tags} filters={filters} onChange={setFilters} />

      {loading ? (
        <div className="text-center py-12 text-gray-400">{t('loading')}</div>
      ) : conversations.length === 0 ? (
        <div className="text-center py-12 text-gray-400">
          {t('noConversations')}. <a href="/import" className="text-indigo-600">{t('importSome')}</a>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {conversations.map(c => (
            <ConversationCard
              key={c.id}
              conv={c}
              onToggleFavorite={handleToggleFavorite}
              onToggleArchive={handleToggleArchive}
            />
          ))}
        </div>
      )}
      <Pagination page={page} totalPages={totalPages} onPage={setPage} />
    </div>
  )
}
