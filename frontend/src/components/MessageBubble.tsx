import type { Message } from '../types'
import LatexContent from './LatexContent'

const roleStyles: Record<string, string> = {
  user: 'bg-indigo-50 border-indigo-200 ml-auto',
  assistant: 'bg-gray-50 border-gray-200 mr-auto',
  system: 'bg-yellow-50 border-yellow-200 mx-auto italic text-sm',
}

export default function MessageBubble({ message }: { message: Message }) {
  const style = roleStyles[message.role] || roleStyles.assistant
  return (
    <div className={`max-w-[85%] rounded-xl border px-4 py-3 mb-3 ${style}`}>
      <div className="text-xs text-gray-400 mb-1 font-medium capitalize">{message.role}</div>
      <div className="text-gray-800 text-sm leading-relaxed">
        <LatexContent text={message.content} />
      </div>
    </div>
  )
}
