import React, { useEffect, useState } from "react";
import "@/App.css";
import axios from "axios";
import { Toaster } from "sonner";
import { Sidebar } from "./components/Sidebar";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "./components/ui/tabs";
import { FeedTab } from "./components/tabs/FeedTab";
import { AlertDetailTab } from "./components/tabs/AlertDetailTab";
import { TrendsTab } from "./components/tabs/TrendsTab";
import { SignalSummaryTab } from "./components/tabs/SignalSummaryTab";
import { Download } from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

function App() {
  const [posts, setPosts] = useState([]);
  const [projects, setProjects] = useState([]);
  const [currentProject, setCurrentProject] = useState(null);
  const [activeTab, setActiveTab] = useState("feed");
  const [selectedPostId, setSelectedPostId] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadPosts = async () => {
    const { data } = await axios.get(`${API}/posts`);
    setPosts(data);
  };
  const loadProjects = async () => {
    const { data } = await axios.get(`${API}/projects`);
    setProjects(data);
    if (!currentProject && data.length) setCurrentProject(data.find((p) => p.id === "demo-project") || data[0]);
  };

  useEffect(() => {
    Promise.all([loadPosts(), loadProjects()]).finally(() => setLoading(false));
    // eslint-disable-next-line
  }, []);

  const handleView = (id) => {
    setSelectedPostId(id);
    setActiveTab("alert");
  };

  return (
    <div className="App flex min-h-screen" data-testid="app-root">
      <Toaster theme="dark" position="top-right" toastOptions={{ style: { background: "#1e2130", border: "1px solid #2E3445", color: "#F8FAFC" } }} />
      <Sidebar
        projects={projects}
        onProjectsRefresh={loadProjects}
        currentProject={currentProject}
        onLoadProject={setCurrentProject}
      />

      <main className="flex-1 min-w-0">
        {/* Top bar */}
        <header className="border-b border-[#2E3445] px-6 py-4 flex items-center justify-between bg-[#0f1117]/80 backdrop-blur sticky top-0 z-10">
          <div>
            <h1 className="font-heading text-xl font-semibold text-[#F8FAFC]">
              {currentProject?.name || "Dashboard"}
            </h1>
            <div className="text-xs text-[#64748B] mt-0.5">
              {currentProject?.keywords?.length
                ? `Tracking: ${currentProject.keywords.join(", ")}`
                : "No project loaded"}
            </div>
          </div>
          <div className="flex items-center gap-2 text-xs text-[#94A3B8]">
            <span className="inline-flex items-center gap-1.5 px-2 py-1 rounded-full bg-[#21C55D]/10 border border-[#21C55D]/30 text-[#21C55D]">
              <span className="w-1.5 h-1.5 rounded-full bg-[#21C55D] animate-pulse" /> Live
            </span>
            <span className="font-mono">{posts.length} posts indexed</span>
          </div>
        </header>

        <div className="p-6">
          {loading ? (
            <div className="text-center py-20 text-[#64748B]">Loading…</div>
          ) : (
            <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
              <TabsList
                data-testid="main-tabs"
                className="bg-transparent border-b border-[#2E3445] rounded-none w-full justify-start gap-1 p-0 h-auto mb-6"
              >
                {[
                  { key: "feed", label: "📋 Feed" },
                  { key: "alert", label: "🔍 Alert Detail" },
                  { key: "trends", label: "📈 Trends" },
                  { key: "summary", label: "📊 Signal Summary" },
                ].map((t) => (
                  <TabsTrigger
                    key={t.key}
                    value={t.key}
                    data-testid={`tab-${t.key}`}
                    className="rounded-none border-b-2 border-transparent text-[#94A3B8] data-[state=active]:bg-transparent data-[state=active]:border-[#4B9FFF] data-[state=active]:text-[#4B9FFF] data-[state=active]:shadow-none px-4 py-3 text-sm"
                  >
                    {t.label}
                  </TabsTrigger>
                ))}
              </TabsList>

              <TabsContent value="feed">
                <FeedTab posts={posts} onView={handleView} />
              </TabsContent>
              <TabsContent value="alert">
                <AlertDetailTab posts={posts} selectedId={selectedPostId} onSelect={setSelectedPostId} />
              </TabsContent>
              <TabsContent value="trends">
                <TrendsTab posts={posts} />
              </TabsContent>
              <TabsContent value="summary">
                <SignalSummaryTab posts={posts} />
              </TabsContent>
            </Tabs>
          )}

          {/* Footer download hint */}
          <div className="mt-12 pt-6 border-t border-[#2E3445] flex items-center justify-between text-xs text-[#64748B]">
            <div>Agentic Sentinel v1.0 · Pharmacovigilance Signal Detection · Hackathon Prototype</div>
            <a
              href={`${process.env.REACT_APP_BACKEND_URL}/api/`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 hover:text-[#4B9FFF]"
            >
              <Download className="w-3 h-3" /> API Health
            </a>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
