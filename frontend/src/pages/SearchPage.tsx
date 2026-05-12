import { useState } from 'react'
import type { SearchResult } from '../types'
import { searchConversations } from '../api/client'
import { useLanguage } from '../i18n/LanguageContext'
import Pagination from '../components/Pagination'

export default function SearchPage() {
  const { t } = useLanguage()
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<SearchResult[]>([])
  const [total, setTotal] = useState(0)
  const [totalPages, setTotalPages] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(false)
  const [searched, setSearched] = useState(false)

  const doSearch = async (p: number = 1) => {
    if (!query.trim()) return
    setLoading(true)
    try {
      const res = await searchConversations(query, { page: p, limit: 20 })
      setResults(res.data)
      setTotal(res.total)
      setTotalPages(res.total_pages)
      setPage(p)
      setSearched(true)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto">
      <h2 className="text-xl font-bold text-gray-800 mb-4">{t('search')}</h2>

      <div className="flex gap-2 mb-6">
        <input
          type="text"
          value={query}
          onChange={e => setQuery(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && doSearch()}
          placeholder={t('searchPlaceholder')}
          className="flex-1 border border-gray-200 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
        />
        <button onClick={() => doSearch()} className="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700">
          {t('searchBtn')}
        </button>
      </div>

      {loading ? (
        <div className="text-center py-12 text-gray-400">{t('searching')}</div>
      ) : searched && results.length === 0 ? (
        <div className="text-center py-12 text-gray-400">{t('noResults')} "{query}"</div>
      ) : (
        <>
          {searched && <p className="text-sm text-gray-400 mb-4">{total} {t('searchResults')}</p>}
          <div className="space-y-4">
            {results.map(r => (
              <a key={r.conversation_id} href={`/conversations/${r.conversation_id}`} className="block bg-white rounded-xl border border-gray-200 p-4 hover:shadow-md transition-shadow">
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs px-1.5 py-0.5 rounded bg-gray-100 text-gray-500">{r.platform}</span>
                  <h3 className="font-medium text-gray-800">{r.title}</h3>
                </div>
                <p
                  className="text-sm text-gray-500 line-clamp-2"
                  dangerouslySetInnerHTML={{ __html: r.snippet }}
                />
              </a>
            ))}
          </div>
          <Pagination page={page} totalPages={totalPages} onPage={doSearch} />
        </>
      )}
    </div>
  )
}
