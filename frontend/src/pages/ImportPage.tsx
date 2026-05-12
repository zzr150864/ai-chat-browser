import { useState, useRef } from 'react'
import type { ImportResult } from '../types'
import { importFile, importUrl } from '../api/client'
import { useLanguage } from '../i18n/LanguageContext'

export default function ImportPage() {
  const { t } = useLanguage()
  const [dragOver, setDragOver] = useState(false)
  const [importing, setImporting] = useState(false)
  const [results, setResults] = useState<ImportResult[]>([])
  const [urlInput, setUrlInput] = useState('')
  const fileRef = useRef<HTMLInputElement>(null)

  const handleFiles = async (files: FileList) => {
    setImporting(true)
    const r: ImportResult[] = []
    for (const file of Array.from(files)) {
      try {
        const result = await importFile(file)
        r.push(result)
      } catch (e: any) {
        r.push({ imported_count: 0, skipped_count: 0, errors: [e.message] })
      }
    }
    setResults(r)
    setImporting(false)
  }

  const handleUrlImport = async () => {
    if (!urlInput.trim()) return
    setImporting(true)
    try {
      const result = await importUrl(urlInput.trim())
      setResults([result])
    } catch (e: any) {
      setResults([{ imported_count: 0, skipped_count: 0, errors: [e.message] }])
    }
    setImporting(false)
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-xl font-bold text-gray-800 mb-4">{t('importTitle')}</h2>

      {/* URL Import */}
      <div className="bg-white rounded-xl border border-gray-200 p-4 mb-6">
        <h3 className="text-sm font-medium text-gray-600 mb-3">{t('pasteLink')}</h3>
        <div className="flex gap-2">
          <input
            type="text"
            value={urlInput}
            onChange={e => setUrlInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleUrlImport()}
            placeholder={t('pastePlaceholder')}
            className="flex-1 border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
          />
          <button
            onClick={handleUrlImport}
            disabled={!urlInput.trim() || importing}
            className="px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700 disabled:opacity-40 shrink-0"
          >
            {t('importBtn')}
          </button>
        </div>
        <p className="text-xs text-gray-400 mt-2">{t('importHint')}</p>
      </div>

      {/* File Upload */}
      <div
        className={`border-2 border-dashed rounded-xl p-12 text-center transition-colors ${
          dragOver ? 'border-indigo-400 bg-indigo-50' : 'border-gray-300'
        }`}
        onDragOver={e => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={e => { e.preventDefault(); setDragOver(false); handleFiles(e.dataTransfer.files) }}
        onClick={() => fileRef.current?.click()}
      >
        <div className="text-4xl mb-3 text-gray-300">↑</div>
        <p className="text-gray-500">{t('uploadTitle')}</p>
        <p className="text-xs text-gray-400 mt-2">{t('uploadHint')}</p>
        <input
          ref={fileRef}
          type="file"
          multiple
          className="hidden"
          onChange={e => e.target.files && handleFiles(e.target.files)}
        />
      </div>

      {importing && <div className="text-center py-4 text-gray-400">{t('importing')}</div>}

      {results.length > 0 && (
        <div className="mt-6 space-y-3">
          {results.map((r, i) => (
            <div key={i} className="bg-white rounded-xl border border-gray-200 p-4">
              <div className="flex gap-4 text-sm">
                <span className="text-green-600">{r.imported_count} {t('imported')}</span>
                <span className="text-yellow-600">{r.skipped_count} {t('skipped')}</span>
                {r.errors.length > 0 && <span className="text-red-600">{r.errors.length} {t('errors')}</span>}
              </div>
              {r.errors.map((e, j) => (
                <div key={j} className="text-xs text-red-500 mt-1">{e}</div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
