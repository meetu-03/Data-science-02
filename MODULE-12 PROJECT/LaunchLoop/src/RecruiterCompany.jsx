import React,{useEffect,useState} from 'react'
import {Building2,Save} from 'lucide-react'
import toast from 'react-hot-toast'

export default function RecruiterCompany({Shell,api}){
  const [form,setForm]=useState({name:'',website:'',description:''})
  useEffect(()=>{api('/recruiter/company').then(x=>x&&setForm({name:x.name||'',website:x.website||'',description:x.description||''}))},[])
  const save=async e=>{e.preventDefault();const result=await api('/recruiter/company',{method:'PUT',body:JSON.stringify(form)});toast[result?'success':'error'](result?'Company profile saved':'Could not save company profile')}
  return <Shell><main className="container workspace"><div className="eyebrow"><Building2 size={15}/> Company profile</div><h1>Give great candidates context.</h1><p className="section-sub">Keep your company details clear before publishing opportunities and reviewing applications.</p><form className="dash-card workspace-form" onSubmit={save}><label>Company name<input value={form.name} onChange={e=>setForm({...form,name:e.target.value})} minLength="2" required/></label><label>Website<input type="url" value={form.website} onChange={e=>setForm({...form,website:e.target.value})} placeholder="https://example.com"/></label><label>About the company<textarea value={form.description} onChange={e=>setForm({...form,description:e.target.value})} maxLength="5000" placeholder="What does your team build?"/></label><button className="button primary">Save company profile <Save size={15}/></button></form></main></Shell>
}
