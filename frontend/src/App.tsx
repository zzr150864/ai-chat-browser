import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import DashboardPage from './pages/DashboardPage'
import BrowsePage from './pages/BrowsePage'
import SearchPage from './pages/SearchPage'
import ConversationDetailPage from './pages/ConversationDetailPage'
import TagsPage from './pages/TagsPage'
import ImportPage from './pages/ImportPage'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/browse" element={<BrowsePage />} />
        <Route path="/search" element={<SearchPage />} />
        <Route path="/conversations/:id" element={<ConversationDetailPage />} />
        <Route path="/tags" element={<TagsPage />} />
        <Route path="/import" element={<ImportPage />} />
      </Route>
    </Routes>
  )
}
