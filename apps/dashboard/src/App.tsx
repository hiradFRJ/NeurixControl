import {useEffect,useMemo,useState,type FormEvent} from "react";
import {Activity,ArrowUpRight,Check,CheckCircle2,CircleStop,Command,Cpu,Eye,Monitor,MousePointer2,RefreshCw,ShieldCheck,X} from "lucide-react";
import {api,type Task} from "./api";

export default function App(){
 const [prompt,setPrompt]=useState("");const [task,setTask]=useState<Task|null>(null);
 const [connection,setConnection]=useState<"checking"|"online"|"offline">("checking");
 const [providerReady,setProviderReady]=useState(false);const [modelCheckpointLoaded,setModelCheckpointLoaded]=useState(false);const [modelStage,setModelStage]=useState("missing");const [machine,setMachine]=useState("Connecting…");
 const [screen,setScreen]=useState<string|null>(null);const [busy,setBusy]=useState(false);const [error,setError]=useState("");
 async function checkHealth(){try{const r=await api.health();setConnection("online");setProviderReady(r.model_loaded);setModelCheckpointLoaded(r.model_checkpoint_loaded);setModelStage(r.model_training_stage);setMachine(`${r.computer.platform} · ${r.computer.screen.width} × ${r.computer.screen.height}`)}catch{setConnection("offline");setMachine("Local agent unavailable")}}
 useEffect(()=>{void checkHealth();const t=window.setInterval(()=>void checkHealth(),5000);return()=>window.clearInterval(t)},[]);
 useEffect(()=>{if(!task||!["running","waiting_approval"].includes(task.status))return;const t=window.setInterval(async()=>{try{setTask(await api.getTask(task.id))}catch(e){setError(String(e))}},1400);return()=>window.clearInterval(t)},[task?.id,task?.status]);
 const statusLabel=useMemo(()=>task?task.status.replace("_"," "):"Ready for a task",[task]);
 async function submitTask(e:FormEvent){e.preventDefault();if(!prompt.trim()||busy)return;setBusy(true);setError("");setScreen(null);try{setTask(await api.createTask(prompt.trim()));setPrompt("")}catch(e){setError(e instanceof Error?e.message:String(e))}finally{setBusy(false)}}
 async function refreshScreen(){try{setScreen((await api.screen()).image_data_url);setError("")}catch(e){setError(e instanceof Error?e.message:String(e))}}
 async function perform(action:"approve"|"reject"|"stop"){if(!task)return;setBusy(true);setError("");try{setTask(action==="approve"?await api.approve(task):action==="reject"?await api.reject(task):await api.stop(task))}catch(e){setError(e instanceof Error?e.message:String(e))}finally{setBusy(false)}}
 return <main className="shell">
  <aside className="rail"><div className="brand-mark"><Command size={21}/></div><div className="rail-line"/><div className="rail-icon active"><Monitor size={18}/></div><div className="rail-icon"><Activity size={18}/></div><div className="rail-spacer"/><div className="rail-icon"><ShieldCheck size={18}/></div><div className="avatar">N</div></aside>
  <section className="workspace">
   <header className="topbar"><div><div className="brand-name">neurix<span>control</span></div><div className="version">LOCAL AGENT <b>1.0.1</b></div></div><div className="topbar-right"><span className={`connection ${connection}`}><i/>{connection==="online"?"Agent connected":connection==="offline"?"Agent offline":"Connecting"}</span><button className="icon-button" onClick={()=>void checkHealth()} title="Refresh"><RefreshCw size={16}/></button></div></header>
   <div className="content">
    <section className="intro"><div className="eyebrow"><span className="eyebrow-dot"/> PERSONAL COMPUTER AGENT</div><h1>Make your computer<br/><em>work with you.</em></h1><p className="lead">Describe the task. NeurixControl observes your desktop, plans the next step, and asks before changing anything.</p></section>
    <section className="status-grid">
     <div className="status-card"><div className="status-icon"><Cpu size={17}/></div><div><small>LOCAL ENGINE</small><strong>{connection==="online"?"Connected":"Not connected"}</strong></div><span className={`mini-dot ${connection}`}/></div>
     <div className="status-card"><div className="status-icon"><Eye size={17}/></div><div><small>NEURIX MODEL</small><strong>{providerReady?"Ready":modelCheckpointLoaded?"Needs evaluation":"Not trained"}</strong></div><span className={`mini-dot ${providerReady?"online":"offline"}`}/></div>
     <div className="status-card wide"><div className="status-icon"><Monitor size={17}/></div><div><small>THIS COMPUTER</small><strong>{machine}</strong></div></div>
    </section>
    <section className="main-grid">
     <div className="panel"><div className="panel-head"><div><div className="section-kicker">01 / TASK INPUT</div><h2>What should I do?</h2></div><span className="quiet-tag">NATURAL LANGUAGE</span></div>
      <form onSubmit={submitTask}><textarea value={prompt} onChange={e=>setPrompt(e.target.value)} placeholder="Example: Open Notepad and write a short project checklist…" maxLength={2000}/><div className="composer-foot"><span><ShieldCheck size={14}/> Actions require your approval</span><button className="primary-button" disabled={busy||connection!=="online"||!providerReady||!prompt.trim()}>{busy?"Working…":"Run task"} <ArrowUpRight size={16}/></button></div></form>
      {!providerReady&&<div className="setup-note">{modelCheckpointLoaded?`A ${modelStage} checkpoint is loaded, but it has not passed real desktop-control evaluation. Task execution remains disabled.`:"Neurix checkpoint is not installed yet. Run the native model training workflow first."}</div>}{error&&<div className="error-note">{error}</div>}
     </div>
     <div className="panel"><div className="panel-head"><div><div className="section-kicker">02 / LIVE ACTIVITY</div><h2>Agent activity</h2></div><span className={`task-state ${task?.status||"idle"}`}><i/>{statusLabel}</span></div>
      {!task?<div className="empty-state"><div className="empty-orbit"><MousePointer2 size={22}/></div><strong>No active task</strong><p>Your task plan and action history will appear here.</p></div>:
       <div className="activity-content"><div className="task-summary">{task.task}</div>
        {task.pending_action&&<div className="approval-card"><div className="approval-title"><ShieldCheck size={17}/> Approval required</div><p>{task.pending_action.summary}</p><div className="approval-actions"><button className="approve-button" disabled={busy} onClick={()=>void perform("approve")}><Check size={15}/> Approve action</button><button className="reject-button" disabled={busy} onClick={()=>void perform("reject")}><X size={15}/> Reject</button></div></div>}
        <div className="step-list">{task.steps.map((s,i)=><div className="step-row" key={i}><span className={`step-icon ${s.status}`}>{s.status==="completed"?<CheckCircle2 size={15}/>:<Activity size={15}/>}</span><div><strong>{s.tool.replaceAll("_"," ")}</strong><small>{s.status}</small></div></div>)}{task.status==="running"&&<div className="working-line"><span/> Thinking through the next step…</div>}</div>
        {task.result&&<div className="result-box"><b>Agent report</b><p>{task.result}</p></div>}{["running","waiting_approval"].includes(task.status)&&<button className="stop-button" disabled={busy} onClick={()=>void perform("stop")}><CircleStop size={15}/> Stop task</button>}
       </div>}
     </div>
    </section>
    <section className="panel screen-panel"><div className="panel-head"><div><div className="section-kicker">03 / DESKTOP VIEW</div><h2>What the agent can see</h2></div><button className="subtle-button" onClick={()=>void refreshScreen()} disabled={connection!=="online"}><RefreshCw size={14}/> Capture screen</button></div>
     <div className="screen-frame">{screen?<img src={screen} alt="Current desktop screenshot"/>:<div className="screen-placeholder"><Monitor size={28}/><strong>Screen preview not captured</strong><span>Capture a screenshot to inspect the connected computer.</span></div>}</div>
     <div className="screen-foot"><span><span className="green-dot"/> SCREEN CAPTURE IS USER-INITIATED HERE</span><span>Local connection · No remote access</span></div>
    </section>
    <footer><span>NEURIXCONTROL <b>·</b> HUMAN-SUPERVISED AUTOMATION</span><span>LOCAL-FIRST / WINDOWS MVP</span></footer>
   </div>
  </section>
 </main>
}
