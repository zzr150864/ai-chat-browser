import { useState, useEffect, useCallback } from 'react'
import type { Tag } from '../types'
import { fetchTags, createTag as apiCreateTag, updateTag as apiUpdateTag, deleteTag as apiDeleteTag } from '../api/client'

export function useTags() {
  const [tags, setTags] = useState<Tag[]>([])
  const [loading, setLoading] = useState(true)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const data = await fetchTags()
      setTags(Array.isArray(data) ? data : [])
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { load() }, [load])

  const createTag = async (name: string, color: string) => {
    await apiCreateTag({ name, color })
    await load()
  }

  const updateTag = async (id: number, data: { name?: string; color?: string }) => {
    await apiUpdateTag(id, data)
    await load()
  }

  const deleteTag = async (id: number) => {
    await apiDeleteTag(id)
    await load()
  }

  return { tags, loading, createTag, updateTag, deleteTag, reload: load }
}
