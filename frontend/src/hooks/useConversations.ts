import { useState, useEffect, useCallback } from 'react'
import type { Conversation } from '../types'
import { fetchConversations } from '../api/client'

export function useConversations(params: Record<string, string | number | boolean | undefined> = {}) {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [total, setTotal] = useState(0)
  const [totalPages, setTotalPages] = useState(0)
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)

  const load = useCallback(async (p: number) => {
    setLoading(true)
    try {
      const res = await fetchConversations({ ...params, page: p, limit: 20 })
      setConversations(res.data)
      setTotal(res.total)
      setTotalPages(res.total_pages)
      setPage(p)
    } finally {
      setLoading(false)
    }
  }, [JSON.stringify(params)])

  useEffect(() => {
    load(1)
  }, [load])

  return { conversations, total, totalPages, page, loading, setPage: load }
}
