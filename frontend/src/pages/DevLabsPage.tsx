import { useState } from 'react'
import Editor from '@monaco-editor/react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Code2, Cpu, Database, FlaskConical, Play, Plus, Search, Trash2 } from 'lucide-react'
import { api } from '../services/api'
import type { NavSectionId } from '../types/studio'

export function DevLabsPage({ section }: { section: NavSectionId }) {
  const qc = useQueryClient()

  // Prompt Lab state
  const [pName, setPName] = useState('mission_briefing')
  const [sysPrompt, setSysPrompt] = useState('You are an aerospace mission engineer. Be concise and factual.')
  const [userPrompt, setUserPrompt] = useState('Analyze input: {{user_input}}\nMemory context: {{agent_memory}}')
  const [varsJson, setVarsJson] = useState('{\n  "user_input": "Check subsystem latency",\n  "agent_memory": "Previous CPU load was 12%"\n}')
  const [pProvider, setPProvider] = useState('gemini')
  const [pModel, setPModel] = useState('gemini-2.5-flash')
  const [pTemp, setPTemp] = useState(0.3)
  const [pOut, setPOut] = useState<any>(null)
  const [pBusy, setPBusy] = useState(false)

  // Memory state
  const [memQuery, setMemQuery] = useState('')
  const [memContent, setMemContent] = useState('')
  const [memNs, setMemNs] = useState('default')
  const [memType, setMemType] = useState('long_term')
  const [memMatches, setMemMatches] = useState<any[] | null>(null)

  // Python component state
  const [compName, setCompName] = useState('telemetry_scorer')
  const [compCode, setCompCode] = useState('def run(inputs):\n    cpu = inputs.get("cpu", 10)\n    return {"health": "NOMINAL" if cpu < 80 else "WARNING", "cpu": cpu}')
  const [compInputs, setCompInputs] = useState('{"cpu": 24}')
  const [compOut, setCompOut] = useState<any>(null)

  const { data: promptsData } = useQuery({ queryKey: ['prompts'], queryFn: api.getPrompts, enabled: section === 'prompt_lab' })
  const { data: memData } = useQuery({ queryKey: ['memory'], queryFn: () => api.getMemory(), enabled: section === 'memory_manager' })
  const { data: compData } = useQuery({ queryKey: ['components'], queryFn: api.getComponents, enabled: section === 'python_components' })
  const { data: provData } = useQuery({ queryKey: ['providers'], queryFn: api.getProviders, enabled: section === 'model_hub' })

  let renderedPreview = userPrompt
  try {
    const parsedVars = JSON.parse(varsJson || '{}')
    Object.entries(parsedVars).forEach(([k, v]) => {
      renderedPreview = renderedPreview.replaceAll(`{{${k}}}`, String(v))
    })
  } catch {
    // ignore while editing JSON
  }

  if (section === 'prompt_lab') {
    return (
      <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-4">
        <div className="flex items-center justify-between border-b border-[rgba(120,160,190,0.18)] pb-3">
          <div>
            <div className="font-mono text-[10px] tracking-[0.2em] text-[#00C8FF] uppercase">DEVELOPMENT // PROMPT LAB</div>
            <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
              <FlaskConical className="w-5 h-5 text-[#00C8FF]" /> Prompt Laboratory & Versioning
            </h1>
          </div>
          <button
            disabled={pBusy}
            onClick={async () => {
              setPBusy(true)
              try {
                const res = await api.testPrompt({
                  name: pName,
                  system_prompt: sysPrompt,
                  user_prompt: userPrompt,
                  variables: JSON.parse(varsJson || '{}'),
                  provider: pProvider,
                  model: pModel,
                  temperature: pTemp,
                  save_version: true,
                })
                setPOut(res)
                await qc.invalidateQueries({ queryKey: ['prompts'] })
              } finally {
                setPBusy(false)
              }
            }}
            className="px-4 py-1.5 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold flex items-center gap-1.5 cursor-pointer"
          >
            <Play className="w-3.5 h-3.5 fill-current" /> {pBusy ? 'EXECUTING...' : 'TEST & SAVE VERSION'}
          </button>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
          <div className="xl:col-span-7 tech-panel rounded-md p-4 space-y-3">
            <div className="grid grid-cols-3 gap-2">
              <input value={pName} onChange={(e) => setPName(e.target.value)} placeholder="Template name" className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[11px]" />
              <select value={pProvider} onChange={(e) => setPProvider(e.target.value)} className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1.5 font-mono text-[11px]">
                <option value="gemini">gemini</option>
                <option value="openai">openai</option>
                <option value="anthropic">anthropic</option>
                <option value="ollama">ollama</option>
              </select>
              <input value={pModel} onChange={(e) => setPModel(e.target.value)} className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[11px]" />
            </div>
            <div>
              <label className="font-mono text-[9px] text-[#8291A5]">SYSTEM PROMPT</label>
              <textarea rows={2} value={sysPrompt} onChange={(e) => setSysPrompt(e.target.value)} className="w-full mt-1 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 text-[12px]" />
            </div>
            <div>
              <label className="font-mono text-[9px] text-[#8291A5]">USER PROMPT TEMPLATE</label>
              <textarea rows={4} value={userPrompt} onChange={(e) => setUserPrompt(e.target.value)} className="w-full mt-1 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[11px]" />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="font-mono text-[9px] text-[#8291A5]">VARIABLES JSON</label>
                <textarea rows={4} value={varsJson} onChange={(e) => setVarsJson(e.target.value)} className="w-full mt-1 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[11px]" />
              </div>
              <div>
                <label className="font-mono text-[9px] text-[#00E5A8]">RENDERED PREVIEW</label>
                <pre className="mt-1 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[11px] text-[#E8F0F7] h-[94px] overflow-auto whitespace-pre-wrap">
                  {renderedPreview}
                </pre>
              </div>
            </div>
            <div>
              <label className="font-mono text-[9px] text-[#8291A5]">TEMPERATURE: {pTemp}</label>
              <input type="range" min={0} max={1} step={0.05} value={pTemp} onChange={(e) => setPTemp(parseFloat(e.target.value))} className="w-full accent-[#00E5A8]" />
            </div>
          </div>

          <div className="xl:col-span-5 space-y-4">
            <div className="tech-panel rounded-md p-4 space-y-2">
              <div className="font-mono text-[10px] text-[#00E5A8] uppercase">Execution Output</div>
              <pre className="bg-[#07090D] border border-[rgba(120,160,190,0.18)] rounded p-3 font-mono text-[11px] text-[#E8F0F7] min-h-[160px] max-h-[260px] overflow-auto whitespace-pre-wrap">
                {pOut ? JSON.stringify(pOut, null, 2) : 'Click TEST & SAVE VERSION to execute against the selected LLM.'}
              </pre>
            </div>
            <div className="tech-panel rounded-md p-4 space-y-2 max-h-[240px] overflow-y-auto">
              <div className="font-mono text-[10px] text-[#8291A5] uppercase">Prompt Version History</div>
              {(promptsData?.versions || []).map((v: any) => (
                <div key={v.id} className="p-2 rounded bg-[#0B0F15] border border-[rgba(120,160,190,0.14)] font-mono text-[10px]">
                  <div className="flex justify-between text-[#00C8FF]">
                    <span>{v.prompt_id} v{v.version}</span>
                    <span className="text-[#8291A5]">{v.created_at?.slice(11, 19)}</span>
                  </div>
                  <div className="text-[#E8F0F7] truncate mt-1">{v.output_text}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    )
  }

  if (section === 'memory_manager') {
    const entries = memMatches ?? memData?.entries ?? []
    return (
      <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-4">
        <div className="flex items-center justify-between border-b border-[rgba(120,160,190,0.18)] pb-3">
          <div>
            <div className="font-mono text-[10px] tracking-[0.2em] text-[#38BDF8] uppercase">SQLITE VECTOR & SESSION STORE</div>
            <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
              <Database className="w-5 h-5 text-[#38BDF8]" /> Memory Manager
            </h1>
          </div>
          <button
            onClick={async () => {
              await api.clearMemory()
              setMemMatches(null)
              await qc.invalidateQueries({ queryKey: ['memory'] })
            }}
            className="flex items-center gap-1 px-3 py-1.5 rounded bg-[#FF4D67]/15 border border-[#FF4D67]/40 text-[#FF4D67] font-mono text-[11px] cursor-pointer"
          >
            <Trash2 className="w-3.5 h-3.5" /> CLEAR ALL MEMORY
          </button>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
          <div className="xl:col-span-4 tech-panel rounded-md p-4 space-y-3">
            <div className="font-mono text-[10px] text-[#00E5A8] uppercase">Write Memory Entry</div>
            <input value={memNs} onChange={(e) => setMemNs(e.target.value)} placeholder="Namespace" className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[11px]" />
            <select value={memType} onChange={(e) => setMemType(e.target.value)} className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[11px]">
              <option value="long_term">long_term</option>
              <option value="short_term">short_term</option>
              <option value="conversation">conversation</option>
              <option value="vector">vector</option>
            </select>
            <textarea rows={4} value={memContent} onChange={(e) => setMemContent(e.target.value)} placeholder="Fact, context, or knowledge chunk..." className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 text-[12px]" />
            <button
              onClick={async () => {
                if (!memContent.trim()) return
                await api.writeMemory({ namespace: memNs, memory_type: memType, content: memContent })
                setMemContent('')
                setMemMatches(null)
                await qc.invalidateQueries({ queryKey: ['memory'] })
              }}
              className="w-full py-1.5 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold flex items-center justify-center gap-1.5 cursor-pointer"
            >
              <Plus className="w-3.5 h-3.5" /> STORE ENTRY
            </button>
          </div>

          <div className="xl:col-span-8 tech-panel rounded-md p-4 space-y-3">
            <div className="flex gap-2">
              <input
                value={memQuery}
                onChange={(e) => setMemQuery(e.target.value)}
                placeholder="Semantic vector similarity search..."
                className="flex-1 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-3 py-1.5 text-[12px]"
              />
              <button
                onClick={async () => {
                  if (!memQuery.trim()) {
                    setMemMatches(null)
                    return
                  }
                  const res = await api.searchMemory(memQuery)
                  setMemMatches(res.matches)
                }}
                className="px-3.5 py-1.5 rounded bg-[#00C8FF] text-[#07090D] font-mono text-[11px] font-semibold flex items-center gap-1 cursor-pointer"
              >
                <Search className="w-3.5 h-3.5" /> SEARCH
              </button>
            </div>

            <div className="space-y-2 max-h-[420px] overflow-y-auto">
              {entries.length === 0 ? (
                <div className="text-[12px] text-[#8291A5] py-8 text-center">No memory entries stored yet.</div>
              ) : (
                entries.map((m: any) => (
                  <div key={m.id} className="p-3 rounded bg-[#0B0F15] border border-[rgba(120,160,190,0.16)] space-y-1">
                    <div className="flex items-center justify-between font-mono text-[10px]">
                      <span className="text-[#38BDF8]">{m.namespace} // {m.memory_type}</span>
                      {m.score !== undefined && <span className="text-[#00E5A8]">SIMILARITY: {m.score}</span>}
                    </div>
                    <div className="text-[12px] text-[#E8F0F7]">{m.content}</div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    )
  }

  if (section === 'python_components') {
    return (
      <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-4">
        <div className="flex items-center justify-between border-b border-[rgba(120,160,190,0.18)] pb-3">
          <div>
            <div className="font-mono text-[10px] tracking-[0.2em] text-[#34D399] uppercase">RESTRICTEDPYTHON ISOLATED SANDBOX</div>
            <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
              <Code2 className="w-5 h-5 text-[#34D399]" /> Python Components Registry
            </h1>
          </div>
          <div className="flex gap-2">
            <button
              onClick={async () => {
                const res = await api.testComponent(compCode, JSON.parse(compInputs || '{}'))
                setCompOut(res)
              }}
              className="px-3.5 py-1.5 rounded bg-[#00C8FF] text-[#07090D] font-mono text-[11px] font-semibold flex items-center gap-1 cursor-pointer"
            >
              <Play className="w-3.5 h-3.5 fill-current" /> RUN IN SANDBOX
            </button>
            <button
              onClick={async () => {
                await api.saveComponent({ name: compName, description: 'Custom RestrictedPython component', code: compCode })
                await qc.invalidateQueries({ queryKey: ['components'] })
              }}
              className="px-3.5 py-1.5 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer"
            >
              SAVE COMPONENT
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
          <div className="xl:col-span-7 tech-panel rounded-md p-4 space-y-3">
            <input value={compName} onChange={(e) => setCompName(e.target.value)} className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[12px]" />
            <div className="h-72 border border-[rgba(120,160,190,0.2)] rounded overflow-hidden">
              <Editor height="100%" defaultLanguage="python" theme="vs-dark" value={compCode} onChange={(v) => setCompCode(v || '')} options={{ minimap: { enabled: false }, fontSize: 12 }} />
            </div>
          </div>
          <div className="xl:col-span-5 space-y-4">
            <div className="tech-panel rounded-md p-4 space-y-2">
              <div className="font-mono text-[10px] text-[#8291A5]">TEST INPUTS JSON</div>
              <textarea rows={3} value={compInputs} onChange={(e) => setCompInputs(e.target.value)} className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[11px]" />
              <div className="font-mono text-[10px] text-[#00E5A8]">SANDBOX OUTPUT</div>
              <pre className="bg-[#07090D] border border-[rgba(120,160,190,0.16)] rounded p-2.5 font-mono text-[11px] max-h-44 overflow-auto">
                {compOut ? JSON.stringify(compOut, null, 2) : 'Execute to verify output (os/sys/subprocess imports are blocked).'}
              </pre>
            </div>
            <div className="tech-panel rounded-md p-4 space-y-2">
              <div className="font-mono text-[10px] text-[#8291A5]">SAVED COMPONENTS ({(compData?.components || []).length})</div>
              {(compData?.components || []).map((c: any) => (
                <button
                  key={c.component_id}
                  onClick={() => {
                    setCompName(c.name)
                    setCompCode(c.code)
                  }}
                  className="w-full text-left p-2 rounded bg-[#0B0F15] hover:bg-[#151C26] border border-[rgba(120,160,190,0.16)] font-mono text-[11px] text-[#E8F0F7] cursor-pointer"
                >
                  {c.name}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    )
  }

  // Model Hub
  const providers = provData?.providers || []
  const ollama = provData?.ollama || { online: false, models: [] }
  return (
    <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-5">
      <div className="border-b border-[rgba(120,160,190,0.18)] pb-3">
        <div className="font-mono text-[10px] tracking-[0.2em] text-[#00C8FF] uppercase">AI ADAPTERS // MODEL HUB</div>
        <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
          <Cpu className="w-5 h-5 text-[#00C8FF]" /> Modular LLM Providers
        </h1>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {providers.map((p: any) => (
          <div key={p.id} className="tech-panel rounded-md p-4 space-y-2.5">
            <div className="flex items-center justify-between">
              <div className="text-[14px] font-semibold text-[#E8F0F7]">{p.name}</div>
              <span className="font-mono text-[10px] text-[#00E5A8]">{p.id}</span>
            </div>
            <div className="font-mono text-[10px] text-[#8291A5]">Default: {p.default_model}</div>
            <div className="flex flex-wrap gap-1.5 pt-1">
              {(p.id === 'ollama' && ollama.models?.length ? ollama.models : p.models).map((m: string) => (
                <span key={m} className="px-2 py-0.5 rounded bg-[#0B0F15] border border-[rgba(120,160,190,0.2)] font-mono text-[10px] text-[#00C8FF]">
                  {m}
                </span>
              ))}
            </div>
            {p.id === 'ollama' && (
              <div className={`font-mono text-[10px] ${ollama.online ? 'text-[#00E5A8]' : 'text-[#FFB547]'}`}>
                {ollama.online ? `Ollama online (${ollama.models.length} local models)` : 'Ollama local server not running on :11434'}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
