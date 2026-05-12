import { createContext, useContext, useState, useEffect, type ReactNode } from 'react'
import type { Lang } from './translations'
import { useT } from './translations'

interface LangContextType {
  lang: Lang
  setLang: (l: Lang) => void
  t: (key: string) => string
}

const LanguageContext = createContext<LangContextType>({
  lang: 'zh',
  setLang: () => {},
  t: (k) => k,
})

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState<Lang>(() => {
    const saved = localStorage.getItem('ai-chat-browser-lang')
    return (saved === 'en' || saved === 'zh') ? saved : 'zh'
  })

  useEffect(() => {
    localStorage.setItem('ai-chat-browser-lang', lang)
  }, [lang])

  const translator = useT(lang)

  return (
    <LanguageContext.Provider value={{ lang, setLang, t: translator }}>
      {children}
    </LanguageContext.Provider>
  )
}

export function useLanguage() {
  return useContext(LanguageContext)
}
