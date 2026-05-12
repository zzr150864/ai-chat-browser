import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import type { OverviewStats, TimelinePoint } from '../types'
import { fetchOverviewStats, fetchTimeline, fetchConversations } from '../api/client'
import { useLanguage } from '../i18n/LanguageContext'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import ConversationCard from '../components/ConversationCard'

const COLORS = ['#6366f1', '#f59e0b', '#10b981', '#8b5cf6', '#ef4444']

export default function DashboardPage() {
  const { t } = useLanguage()
  const [stats, setStats] = useState<OverviewStats | null>(null)
  const [timeline, setTimeline] = useState<TimelinePoint[]>([])
  const [recent, setRecent] = useState<any[]>([])

  useEffect(() => {
    fetchOverviewStats().then(r => setStats(r.data)).catch(() => {})
    fetchTimeline('month').then(r => setTimeline(r.data || [])).catch(() => {})
    fetchConversations({ sort_by: 'imported_at', limit: 5 }).then(r => setRecent(r.data)).catch(() => {})
  }, [])

  const pieData = stats ? Object.entries(stats.platform_counts).map(([name, value]) => ({ name, value })) : []

  return (
    <div className="max-w-5xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">{t('dashboard')}</h2>

      {stats && (
        <div className="grid grid-cols-4 gap-4 mb-8">
          {[
            { label: t('conversations'), value: stats.total_conversations },
            { label: t('messages'), value: stats.total_messages },
            { label: t('platforms'), value: Object.keys(stats.platform_counts).length },
            { label: t('tags'), value: stats.tag_count },
          ].map(s => (
            <div key={s.label} className="bg-white rounded-xl border border-gray-200 p-4 text-center">
              <div className="text-2xl font-bold text-gray-800">{s.value}</div>
              <div className="text-xs text-gray-400 mt-1">{s.label}</div>
            </div>
          ))}
        </div>
      )}

      <div className="grid grid-cols-2 gap-6 mb-8">
        {pieData.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200 p-4">
            <h3 className="text-sm font-medium text-gray-600 mb-3">{t('byPlatform')}</h3>
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={pieData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={90} label={({ name, value }) => `${name} (${value})`}>
                  {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}

        {timeline.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200 p-4">
            <h3 className="text-sm font-medium text-gray-600 mb-3">{t('timeline')}</h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={timeline.slice(-12)}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="period" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" fill="#6366f1" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {recent.length > 0 && (
        <>
          <h3 className="text-sm font-medium text-gray-600 mb-3">{t('recentImports')}</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {recent.map((c: any) => <ConversationCard key={c.id} conv={c} />)}
          </div>
          <Link to="/browse" className="text-sm text-indigo-600 mt-3 inline-block">{t('viewAll')} →</Link>
        </>
      )}
    </div>
  )
}
