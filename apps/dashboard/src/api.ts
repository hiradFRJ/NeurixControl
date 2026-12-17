export type TaskStatus="running"|"waiting_approval"|"completed"|"failed"|"stopped";
export type Task={id:string;task:string;status:TaskStatus;result:string|null;pending_action:{approval_id:string;tool:string;arguments:Record<string,unknown>;summary:string}|null;steps:Array<{tool:string;status:string;result:unknown}>};
const BASE=(import.meta.env.VITE_AGENT_URL||"http://127.0.0.1:8000").replace(/\/$/,"");
const TOKEN=import.meta.env.VITE_AGENT_TOKEN||"";
async function request<T>(path:string,init?:RequestInit):Promise<T>{
 const response=await fetch(BASE+path,{...init,headers:{"Content-Type":"application/json",...(TOKEN?{Authorization:`Bearer ${TOKEN}`}:{}),...(init?.headers||{})}});
 const body=await response.json().catch(()=>({}));
 if(!response.ok) throw new Error(body.detail||`Request failed (${response.status})`);
 return body as T;
}
export const api={
 health:()=>request<{ok:boolean;provider_configured:boolean;model_loaded:boolean;model_checkpoint_loaded:boolean;model_training_stage:string;computer:{platform:string;screen:{width:number;height:number}}}>("/api/health"),
 createTask:(task:string)=>request<Task>("/api/tasks",{method:"POST",body:JSON.stringify({task})}),
 getTask:(id:string)=>request<Task>(`/api/tasks/${id}`),
 approve:(task:Task)=>request<Task>(`/api/tasks/${task.id}/approve`,{method:"POST",body:JSON.stringify({approval_id:task.pending_action?.approval_id})}),
 reject:(task:Task)=>request<Task>(`/api/tasks/${task.id}/reject`,{method:"POST",body:JSON.stringify({approval_id:task.pending_action?.approval_id})}),
 stop:(task:Task)=>request<Task>(`/api/tasks/${task.id}/stop`,{method:"POST"}),
 screen:()=>request<{image_data_url:string;width:number;height:number}>("/api/screen")
};
