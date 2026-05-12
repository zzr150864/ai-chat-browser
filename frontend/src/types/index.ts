export interface Message {
  id: number
  conversation_id: number
  role: string
  content: string
  seq: number
  created_at: string | null
  metadata_json: string | null
}

export interface Tag {
  id: number
  name: string
  color: string
  conversation_count: number
}

export interface Conversation {
  id: number
  external_id: string | null
  platform: string
  title: string
  created_at: string | null
  updated_at: string | null
  message_count: number
  is_archived: boolean
  is_favorite: boolean
  source_file: string | null
  metadata_json: string | null
  imported_at: string
  tags: Tag[]
}

export interface ConversationDetail extends Conversation {
  messages: Message[]
}

export interface SearchResult {
  conversation_id: number
  title: string
  platform: string
  snippet: string
  created_at: string | null
  message_count: number
}

export interface OverviewStats {
  total_conversations: number
  total_messages: number
  platform_counts: Record<string, number>
  tag_count: number
  date_range: { earliest: string; latest: string } | null
}

export interface TimelinePoint {
  period: string
  count: number
  platform_breakdown: Record<string, number>
}

export interface PlatformStats {
  platform: string
  count: number
  avg_messages_per_conv: number
  first_imported: string | null
  last_imported: string | null
}

export interface ImportResult {
  imported_count: number
  skipped_count: number
  errors: string[]
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  limit: number
  total_pages: number
}
