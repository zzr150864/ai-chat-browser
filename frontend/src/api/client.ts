import type { Conversation, ConversationDetail, PaginatedResponse, ImportResult, SearchResult, Tag, OverviewStats, TimelinePoint, PlatformStats } from '../types'

const BASE = '/api'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  return res.json()
}

// Conversations
export function fetchConversations(params: Record<string, string | number | boolean | undefined> = {}) {
  const qs = new URLSearchParams()
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== '') qs.set(k, String(v))
  })
  return request<PaginatedResponse<Conversation>>(`/conversations?${qs}`)
}

export function fetchConversation(id: number) {
  return request<{ data: ConversationDetail }>(`/conversations/${id}`)
}

export function updateConversation(id: number, body: { title?: string; is_archived?: boolean; is_favorite?: boolean }) {
  return request(`/conversations/${id}`, { method: 'PATCH', body: JSON.stringify(body) })
}

export function deleteConversation(id: number) {
  return request(`/conversations/${id}`, { method: 'DELETE' })
}

// Tags
export function fetchTags() {
  return request<Tag[]>('/tags')
}

export function createTag(body: { name: string; color: string }) {
  return request<Tag>('/tags', { method: 'POST', body: JSON.stringify(body) })
}

export function updateTag(id: number, body: { name?: string; color?: string }) {
  return request<Tag>(`/tags/${id}`, { method: 'PATCH', body: JSON.stringify(body) })
}

export function deleteTag(id: number) {
  return request(`/tags/${id}`, { method: 'DELETE' })
}

export function addTagToConversation(convId: number, tagId: number) {
  return request(`/conversations/${convId}/tags`, { method: 'POST', body: JSON.stringify({ tag_id: tagId }) })
}

export function removeTagFromConversation(convId: number, tagId: number) {
  return request(`/conversations/${convId}/tags/${tagId}`, { method: 'DELETE' })
}

// Search
export function searchConversations(q: string, params: Record<string, string | number> = {}) {
  const qs = new URLSearchParams({ q, ...params })
  return request<PaginatedResponse<SearchResult>>(`/search?${qs}`)
}

// Import
export function importFile(file: File, platform?: string) {
  const form = new FormData()
  form.append('file', file)
  if (platform) form.append('platform', platform)
  return fetch(`${BASE}/import`, { method: 'POST', body: form }).then(r => r.json()) as Promise<ImportResult>
}

export function importUrl(url: string, platform?: string) {
  return request<ImportResult>('/import/url', {
    method: 'POST',
    body: JSON.stringify({ url, platform }),
  })
}

export function fetchPlatforms() {
  return request<{ data: { platforms: string[] } }>('/import/platforms')
}

// Stats
export function fetchOverviewStats() {
  return request<{ data: OverviewStats }>('/stats/overview')
}

export function fetchTimeline(granularity: string = 'month') {
  return request<{ data: TimelinePoint[] }>(`/stats/timeline?granularity=${granularity}`)
}

export function fetchPlatformStats() {
  return request<{ data: PlatformStats[] }>('/stats/platforms')
}

// Export
export function exportConversation(id: number, format: string = 'json') {
  return fetch(`${BASE}/export/${id}?format=${format}`).then(r => r.blob())
}

export function exportBatch(ids: number[], format: string = 'json') {
  return fetch(`${BASE}/export/batch`, {
    method: 'POST',
    body: JSON.stringify({ conversation_ids: ids, format }),
    headers: { 'Content-Type': 'application/json' },
  }).then(r => r.blob())
}
