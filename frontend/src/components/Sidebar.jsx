import React, { useState } from "react";
import axios from "axios";
import { toast } from "sonner";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { Textarea } from "./ui/textarea";
import { Checkbox } from "./ui/checkbox";
import { Shield, Plus, FolderOpen, Zap } from "lucide-react";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;
const SOURCE_OPTIONS = ["Reddit", "Quora", "1mg", "Twitter"];

export const Sidebar = ({ projects, onProjectsRefresh, currentProject, onLoadProject }) => {
  const [name, setName] = useState("");
  const [keywords, setKeywords] = useState("");
  const [selectedSources, setSelectedSources] = useState(["Reddit"]);

  const [srcName, setSrcName] = useState("");
  const [srcUrl, setSrcUrl] = useState("");
  const [srcDesc, setSrcDesc] = useState("");
  const [config, setConfig] = useState(null);

  const toggleSource = (s) => {
    setSelectedSources((prev) => (prev.includes(s) ? prev.filter((x) => x !== s) : [...prev, s]));
  };

  const createProject = async (e) => {
    e.preventDefault();
    if (!name.trim()) return toast.error("Project name required");
    try {
      const kws = keywords.split(/[,\n]/).map((k) => k.trim()).filter(Boolean);
      await axios.post(`${API}/projects`, { name, keywords: kws, sources: selectedSources });
      toast.success(`Project "${name}" created`);
      setName("");
      setKeywords("");
      onProjectsRefresh();
    } catch {
      toast.error("Failed to create project");
    }
  };

  const generateConfig = async (e) => {
    e.preventDefault();
    if (!srcName.trim()) return toast.error("Source name required");
    try {
      const { data } = await axios.post(`${API}/source-config`, {
        name: srcName,
        url: srcUrl,
        description: srcDesc,
      });
      setConfig(data);
      toast.success("Config generated");
    } catch {
      toast.error("Failed to generate config");
    }
  };

  return (
    <aside
      data-testid="sidebar"
      className="w-72 shrink-0 bg-[#1a1d27] border-r border-[#2E3445] flex flex-col h-screen sticky top-0 overflow-y-auto"
    >
      {/* Logo */}
      <div className="p-5 border-b border-[#2E3445]">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-[#4B9FFF] to-[#1d4ed8] flex items-center justify-center">
            <Shield className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="font-heading font-semibold text-[#F8FAFC] text-lg leading-none">Agentic Sentinel</div>
            <div className="text-[10px] text-[#64748B] tracking-wider uppercase mt-1">Pharmacovigilance</div>
          </div>
        </div>
      </div>

      {/* Create Project */}
      <div className="p-5 border-b border-[#2E3445]">
        <div className="flex items-center gap-2 mb-3">
          <Plus className="w-4 h-4 text-[#4B9FFF]" />
          <h3 className="text-xs uppercase tracking-[0.2em] text-[#64748B] font-medium">Create Project</h3>
        </div>
        <form onSubmit={createProject} className="space-y-3">
          <Input
            data-testid="project-name-input"
            placeholder="Project name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="bg-[#0f1117] border-[#2E3445] text-[#F8FAFC] placeholder:text-[#64748B]"
          />
          <Textarea
            data-testid="project-keywords-input"
            placeholder="Keywords (comma separated)"
            value={keywords}
            onChange={(e) => setKeywords(e.target.value)}
            className="bg-[#0f1117] border-[#2E3445] text-[#F8FAFC] placeholder:text-[#64748B] min-h-[60px]"
          />
          <div className="space-y-1.5">
            <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Sources</div>
            <div className="grid grid-cols-2 gap-1.5">
              {SOURCE_OPTIONS.map((s) => (
                <label key={s} className="flex items-center gap-2 text-xs text-[#E2E8F0] cursor-pointer">
                  <Checkbox
                    data-testid={`source-checkbox-${s}`}
                    checked={selectedSources.includes(s)}
                    onCheckedChange={() => toggleSource(s)}
                    className="border-[#2E3445] data-[state=checked]:bg-[#4B9FFF] data-[state=checked]:border-[#4B9FFF]"
                  />
                  {s}
                </label>
              ))}
            </div>
          </div>
          <Button data-testid="create-project-btn" type="submit" className="w-full bg-[#4B9FFF] hover:bg-[#3b8cee] text-white">
            Create Project
          </Button>
        </form>
      </div>

      {/* Project List */}
      <div className="p-5 border-b border-[#2E3445]">
        <div className="flex items-center gap-2 mb-3">
          <FolderOpen className="w-4 h-4 text-[#94A3B8]" />
          <h3 className="text-xs uppercase tracking-[0.2em] text-[#64748B] font-medium">Projects</h3>
        </div>
        <div className="space-y-2">
          {projects.length === 0 && <div className="text-xs text-[#64748B]">No projects yet</div>}
          {projects.map((p) => (
            <div
              key={p.id}
              data-testid={`project-item-${p.id}`}
              className={`flex items-center justify-between p-2 rounded-md border transition-colors ${
                currentProject?.id === p.id
                  ? "bg-[#4B9FFF]/10 border-[#4B9FFF]/40"
                  : "bg-[#0f1117] border-[#2E3445] hover:border-[#4B9FFF]/40"
              }`}
            >
              <div className="min-w-0">
                <div className="text-xs text-[#F8FAFC] truncate">{p.name}</div>
                <div className="text-[10px] text-[#64748B] truncate">
                  {p.keywords.slice(0, 3).join(", ")}
                </div>
              </div>
              <Button
                data-testid={`load-project-btn-${p.id}`}
                onClick={() => onLoadProject(p)}
                size="sm"
                variant="ghost"
                className="h-7 px-2 text-[10px] text-[#4B9FFF] hover:bg-[#4B9FFF]/10"
              >
                Load
              </Button>
            </div>
          ))}
        </div>
      </div>

      {/* Add Source Type */}
      <div className="p-5 mt-auto">
        <div className="flex items-center gap-2 mb-3">
          <Zap className="w-4 h-4 text-[#FFA500]" />
          <h3 className="text-xs uppercase tracking-[0.2em] text-[#64748B] font-medium">Add Source Type</h3>
        </div>
        <form onSubmit={generateConfig} className="space-y-2">
          <Input
            data-testid="source-name-input"
            placeholder="e.g. PatientsLikeMe"
            value={srcName}
            onChange={(e) => setSrcName(e.target.value)}
            className="bg-[#0f1117] border-[#2E3445] text-[#F8FAFC] placeholder:text-[#64748B]"
          />
          <Input
            data-testid="source-url-input"
            placeholder="https://..."
            value={srcUrl}
            onChange={(e) => setSrcUrl(e.target.value)}
            className="bg-[#0f1117] border-[#2E3445] text-[#F8FAFC] placeholder:text-[#64748B]"
          />
          <Textarea
            data-testid="source-desc-input"
            placeholder="Description"
            value={srcDesc}
            onChange={(e) => setSrcDesc(e.target.value)}
            className="bg-[#0f1117] border-[#2E3445] text-[#F8FAFC] placeholder:text-[#64748B] min-h-[50px]"
          />
          <Button
            data-testid="generate-config-btn"
            type="submit"
            variant="outline"
            className="w-full border-[#FFA500]/50 text-[#FFA500] hover:bg-[#FFA500]/10"
          >
            Generate Config
          </Button>
        </form>
        {config && (
          <pre
            data-testid="generated-config-output"
            className="mt-3 p-2 bg-[#0f1117] border border-[#2E3445] rounded text-[9px] text-[#94A3B8] font-mono overflow-x-auto max-h-48"
          >
            {JSON.stringify(config, null, 2)}
          </pre>
        )}
      </div>
    </aside>
  );
};
