import { NavLink, useLocation } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { fetchOverviewStats } from '../api/client'
import { useLanguage } from '../i18n/LanguageContext'

export default function Sidebar() {
  const location = useLocation()
  const { lang, setLang, t } = useLanguage()
  const [stats, setStats] = useState<{ total_conversations: number; total_messages: number } | null>(null)

  useEffect(() => {
    fetchOverviewStats().then(r => setStats(r.data)).catch(() => {})
  }, [location.pathname])

  const navItems = [
    { to: '/', label: t('dashboard'), icon: '◫' },
    { to: '/browse', label: t('browse'), icon: '☰' },
    { to: '/search', label: t('search'), icon: '⌕' },
    { to: '/tags', label: t('tags'), icon: '#' },
    { to: '/import', label: t('import'), icon: '↑' },
  ]

  return (
    <aside className="w-60 bg-white border-r border-gray-200 flex flex-col shrink-0">
      <div className="p-4 border-b border-gray-100">
        <h1 className="text-lg font-bold text-indigo-600 tracking-tight">{t('appTitle')}</h1>
      </div>
      <nav className="flex-1 p-3 space-y-1">
        {navItems.map(item => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-indigo-50 text-indigo-700'
                  : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
              }`
            }
          >
            <span className="text-base w-5 text-center">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>
      <div className="p-3 border-t border-gray-100">
        <div className="flex items-center gap-2 mb-1">
          <span className="text-xs text-gray-400">{t('language')}</span>
        </div>
        <div className="flex rounded-lg bg-gray-100 p-0.5">
          <button
            onClick={() => setLang('zh')}
            className={`flex-1 py-1 text-xs rounded-md transition-colors ${
              lang === 'zh' ? 'bg-white shadow text-gray-800' : 'text-gray-400'
            }`}
          >中</button>
          <button
            onClick={() => setLang('en')}
            className={`flex-1 py-1 text-xs rounded-md transition-colors ${
              lang === 'en' ? 'bg-white shadow text-gray-800' : 'text-gray-400'
            }`}
          >EN</button>
        </div>
      </div>
      {stats && (
        <div className="p-3 border-t border-gray-100 text-xs text-gray-400">
          <div>{stats.total_conversations} {t('conversations')}</div>
          <div>{stats.total_messages} {t('messages')}</div>
        </div>
      )}
    </aside>
  )
}
