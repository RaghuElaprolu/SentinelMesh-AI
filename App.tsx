import { useEffect, useState } from 'react';
import { Activity, AlertTriangle, Bot, Fingerprint, LayoutDashboard, Network, Shield, ShieldCheck, Server, Settings, ArrowUpRight, RefreshCw } from 'lucide-react';
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const trend = [{t:'08:00',v:3},{t:'09:00',v:5},{t:'10:00',v:4},{t:'11:00',v:8},{t:'12:00',v:6},{t:'13:00',v:12},{t:'14:00',v:7},{t:'15:00',v:9}];

type Summary = {workload_identities:number;events_ingested:number;tool_calls_inspected:number;open_incidents:number;severity:Record<string,number>;recent_events:Array<{event_id:string;event_type:string;source:string;severity:string;description:string;occurred_at:string}>};

export default function App() {
  const [summary,setSummary] = useState<Summary | null>(null);
  const [status,setStatus] = useState('Connecting');
  const [tab,setTab] = useState('Overview');
  const [busy,setBusy] = useState(false);
  async function refresh(){
    setBusy(true);
    try { const h=await fetch(`${API}/health`); if(!h.ok) throw new Error(); const d=await fetch(`${API}/api/v1/dashboard/summary`); if(!d.ok) throw new Error(); setSummary(await d.json()); setStatus('Connected'); }
    catch { setStatus('Demo mode · API unavailable'); setSummary(null); }
    finally { setBusy(false); }
  }
  useEffect(()=>{refresh(); const timer=setInterval(refresh,15000); return ()=>clearInterval(timer);},[]);
  const nav=[['Overview',LayoutDashboard],['Identity Mesh',Fingerprint],['AI Security',Bot],['Server Signals',Server],['Incidents',AlertTriangle],['Policies',ShieldCheck],['Audit Trail',Activity]] as const;
  const metrics=[['Workload identities',summary?.workload_identities ?? 3,'Identity plane',Fingerprint],['Events ingested',summary?.events_ingested ?? 0,'Telemetry pipeline',Activity],['MCP calls inspected',summary?.tool_calls_inspected ?? 0,'AI gateway',Bot],['Open incidents',summary?.open_incidents ?? 0,'Needs investigation',AlertTriangle]] as const;
  return <div className="shell">
    <aside className="sidebar"><div className="brand"><div className="brandmark"><Shield size={22}/></div><div><b>sentinelmesh</b><small>AI SECURITY PLATFORM</small></div></div>
      <div className="workspace"><span className="dot"/> LOCAL WORKSPACE <span className="chevron">⌄</span></div>
      <div className="navlabel">PLATFORM</div>{nav.map(([name,Icon])=><button key={name} className={`navitem ${tab===name?'active':''}`} onClick={()=>setTab(name)}><Icon size={17}/>{name}{name==='Incidents'&&summary?.open_incidents?<em>{summary.open_incidents}</em>:null}</button>)}
      <div className="sidebarbottom"><div className="securebox"><div className="secureicon"><ShieldCheck size={17}/></div><b>Enforcement active</b><p>Deterministic policy checks remain available without an LLM.</p></div><div className="profile"><div className="avatar">SM</div><div><b>Security Operator</b><small>Local demo role</small></div><Settings size={16}/></div></div>
    </aside>
    <main className="main"><header><div><div className="eyebrow">SECURITY OPERATIONS / {tab.toUpperCase()}</div><h1>{tab==='Overview'?'Command center':tab}</h1><p className="sub">Evidence-first visibility across identities, AI tools and server activity.</p></div><div className="headeractions"><span className="connection"><i className={status==='Connected'?'green':'amber'}/>{status}</span><button className="iconbutton" onClick={refresh} disabled={busy}><RefreshCw size={16}/></button><div className="avatar">RP</div></div></header>
      {tab==='Overview'? <>
        <section className="banner"><div className="bannericon"><ShieldCheck size={23}/></div><div><b>Zero Trust control plane</b><p>Identity verification · Tool authorization · Security event correlation</p></div><span className="livepill">● POLICY ENGINE READY</span></section>
        <section className="metrics">{metrics.map(([label,value,foot,Icon])=><article className="metric" key={label}><div className="metrichead"><span>{label}</span><Icon size={17}/></div><strong>{value}</strong><small>{foot}</small></article>)}</section>
        <section className="gridmain"><article className="panel chartpanel"><div className="panelhead"><div><h2>Security event activity</h2><p>Illustrative local demo trend · not live telemetry</p></div><span className="tag">LAST 8 HOURS</span></div><div className="chart"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trend}><defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#43d6bb" stopOpacity={0.26}/><stop offset="100%" stopColor="#43d6bb" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="#1c2b3d" strokeDasharray="3 3" vertical={false}/><XAxis dataKey="t" stroke="#718198" tickLine={false} axisLine={false}/><YAxis stroke="#718198" tickLine={false} axisLine={false}/><Tooltip contentStyle={{background:'#101d2d',border:'1px solid #26394f',borderRadius:10,color:'#eaf1f8'}}/><Area type="monotone" dataKey="v" stroke="#43d6bb" strokeWidth={2.5} fill="url(#fill)"/></AreaChart></ResponsiveContainer></div></article>
          <article className="panel posture"><div className="panelhead"><div><h2>Security posture</h2><p>Configured control surfaces</p></div><ShieldCheck size={18}/></div>{[['Workload identity','Demo registry'],['MCP authorization','Allow-list policy'],['Input inspection','Pattern + PII rules'],['Audit logging','Hash-stamped JSONL']].map(([a,b])=><div className="posturerow" key={a}><span><i className="green"/>{a}</span><small>{b}</small></div>)}<div className="posturefoot">Production SPIFFE validation is an integration milestone.</div></article>
        </section>
        <section className="panel events"><div className="panelhead"><div><h2>Recent security events</h2><p>Latest records returned by the API</p></div><button className="textbutton" onClick={()=>setTab('Incidents')}>View incidents <ArrowUpRight size={14}/></button></div>{summary?.recent_events?.length?summary.recent_events.map(e=><div className="eventrow" key={e.event_id}><span className={`sev ${e.severity}`}>{e.severity}</span><div className="eventdesc"><b>{e.event_type.replaceAll('_',' ')}</b><small>{e.description}</small></div><span className="source">{e.source}</span></div>):<div className="empty"><Network size={22}/><b>No API events yet</b><span>Start the API and run the synthetic seed script to populate this view.</span></div>}</section>
      </>:<section className="panel moduleview"><div className="moduleicon"><Shield size={28}/></div><h2>{tab} workspace</h2><p>This navigation section is a product shell. The implemented API capabilities are documented in the repository README and OpenAPI specification.</p><button className="primary" onClick={()=>setTab('Overview')}>Return to command center</button></section>}
      <footer><span>SentinelMesh AI <b>v0.1.0</b></span><span>Local portfolio environment · Synthetic events are labelled</span></footer>
    </main>
  </div>
}
