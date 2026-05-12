import type { Tag } from '../types'
import { useLanguage } from '../i18n/LanguageContext'

const platforms = ['claude', 'gemini', 'deepseek', 'doubao']

export default function FilterBar({ tags, filters, onChange }: {
  tags: Tag[]
  filters: { platform?: string; tag_id?: number; is_archived?: boolean; is_favorite?: boolean; sort_by?: string }
  onChange: (f: Record<string, string | number | boolean | undefined>) => void
}) {
  const { t } = useLanguage()

  return (
    <div className="flex flex-wrap items-center gap-3 mb-4">
      <select
        value={filters.platform || ''}
        onChange={e => onChange({ ...filters, platform: e.target.value || undefined })}
        className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm bg-white"
      >
        <option value="">{t('allPlatforms')}</option>
        {platforms.map(p => <option key={p} value={p}>{p}</option>)}
      </select>

      <select
        value={filters.tag_id || ''}
        onChange={e => onChange({ ...filters, tag_id: e.target.value ? Number(e.target.value) : undefined })}
        className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm bg-white"
      >
        <option value="">{t('allTags')}</option>
        {tags.map(tag => <option key={tag.id} value={tag.id}>{tag.name}</option>)}
      </select>

      <select
        value={filters.sort_by || 'imported_at'}
        onChange={e => onChange({ ...filters, sort_by: e.target.value })}
        className="border border-gray-200 rounded-lg px-3 py-1.5 text-sm bg-white"
      >
        <option value="imported_at">{t('importDate')}</option>
        <option value="created_at">{t('createdDate')}</option>
        <option value="title">{t('title')}</option>
        <option value="message_count">{t('msgCount')}</option>
      </select>

      <label className="flex items-center gap-1.5 text-sm text-gray-600 cursor-pointer">
        <input
          type="checkbox"
          checked={!!filters.is_favorite}
          onChange={e => onChange({ ...filters, is_favorite: e.target.checked || undefined })}
          className="rounded"
        />
        {t('favorites')}
      </label>

      <label className="flex items-center gap-1.5 text-sm text-gray-600 cursor-pointer">
        <input
          type="checkbox"
          checked={!!filters.is_archived}
          onChange={e => onChange({ ...filters, is_archived: e.target.checked || undefined })}
          className="rounded"
        />
        {t('archived')}
      </label>
    </div>
  )
}
