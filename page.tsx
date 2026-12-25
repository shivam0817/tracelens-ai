'use client'
import {useState,useEffect} from 'react'
type Incident={id:number,category:string,advice:string,source:string,summary:string,created:string}
const base='http://127.0.0.1:8000'
export default function Page(){
 const [text,set]=useState('Database connection timeout while waiting for a pool connection')
 const [rows,list]=useState<Incident[]>([]),[err,warn]=useState(''),[busy,wait]=useState(false)
 async function history(){
  try{const r=await fetch(base+'/incidents');if(!r.ok)throw Error();list(await r.json());warn('')}
  catch{warn('Cannot load incidents. Check that the API is running on port 8000.')}
 }
 useEffect(()=>{void history()},[])
 async function analyze(){
  wait(true);warn('')
  try{
   const r=await fetch(base+'/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})})
   if(!r.ok)throw Error()
   const row:Incident=await r.json()
   list(old=>[row,...old].slice(0,25))
  }catch{warn('Analysis failed. Check the API and enter a short error description.')}
  finally{wait(false)}
 }
 return <><header><div><small>Developer tools / Incident review</small><h1>TraceLens AI</h1></div><mark>{rows.length} recent incidents</mark></header>
 <form onSubmit={e=>{e.preventDefault();analyze()}}>
 <label htmlFor="log">Describe an error without personal data or secrets</label>
 <textarea id="log" maxLength={4000} value={text} onChange={e=>set(e.target.value)}/>
 <button disabled={busy||!text.trim()}>{busy?'Analyzing…':'Analyze incident'}</button>
 <button type="button" className="secondary" onClick={()=>set('Memory usage grows until heap out of memory')}>Try memory example</button></form>
 {err&&<p role="alert">{err}</p>}
 {rows[0]&&<section aria-live="polite"><small>Latest suggestion · {rows[0].source}</small><h2>{rows[0].category}</h2><p>{rows[0].summary}</p><strong>Runbook check</strong><p>{rows[0].advice}</p></section>}
 <header><h2>Recent incidents</h2><button onClick={history}>Refresh</button></header>
 {rows.map(i=><article key={i.id}><div><small>#{i.id} · {i.created}</small><strong>{i.category}</strong></div><span>{i.source}</span></article>)}</>
}