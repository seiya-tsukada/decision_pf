// Same-origin by default: Vercel serves the API at /api/v1, and `vite dev` proxies /api to FastAPI.
const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';
export type Pack = { id: string; name: string; domain: string; description: string; criteria: {key:string;name:string;weight:number;required:boolean}[] };
export type Result = { record_key:string; decision:'YES'|'NO'|'HOLD'; score:number|null; confidence:string; reasoning:string[]; suggestions:string[]; missing_information:string[]; requires_human_review:boolean; human_review?:{human_verdict:string;comment:string}|null };
export type Run = { run_id:string; pack_id:string; status:string; total:number; results:Result[] };
async function request<T>(path:string, init?:RequestInit):Promise<T>{
  const response = await fetch(`${API_BASE}${path}`, init);
  if(!response.ok){ const body=await response.text(); throw new Error(body || `HTTP ${response.status}`); }
  return response.json() as Promise<T>;
}
export const api = {
  packs: () => request<Pack[]>('/packs'),
  preview: (file:File) => { const form=new FormData(); form.append('file',file); return request<{filename:string;columns:string[];row_count:number;preview:Record<string,string>[];records:Record<string,string>[]} >('/datasets/preview',{method:'POST',body:form}); },
  run: (pack_id:string, records:Record<string,unknown>[]) => request<Run>('/runs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pack_id,records})}),
  review: (runId:string,index:number,human_verdict:string,comment:string) => request<Result>(`/results/${runId}/${index}/review`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({human_verdict,comment})})
};
