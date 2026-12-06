import React,{useEffect,useState} from 'react'
import {Building2,ShieldCheck,UserCheck} from 'lucide-react'
import toast from 'react-hot-toast'

export default function AdminVerification({Shell,api}){
  const [mentors,setMentors]=useState([]),[companies,setCompanies]=useState([])
  const load=()=>{api('/admin/mentors').then(x=>setMentors(x||[]));api('/admin/companies').then(x=>setCompanies(x||[]))}
  useEffect(load,[])
  const verifyMentor=async item=>{const r=await api('/admin/mentors/'+item.id+'/verified',{method:'PATCH',body:JSON.stringify({verified:!item.verified})});if(r){setMentors(mentors.map(x=>x.id===item.id?r:x));toast.success(r.verified?'Mentor verified':'Mentor verification removed')}}
  const verifyCompany=async item=>{const r=await api('/admin/companies/'+item.company.id+'/verified',{method:'PATCH',body:JSON.stringify({verified:!item.company.verified})});if(r){load();toast.success(r.verified?'Company verified':'Company verification removed')}}
  return <Shell><main className="container workspace"><div className="eyebrow"><ShieldCheck size={15}/> Trust controls</div><h1>Keep the network credible.</h1><p className="section-sub">Review mentor and recruiter verification before their profiles and opportunities go public.</p><div className="workspace-grid"><div className="dash-card"><span className="muted"><UserCheck size={14}/> MENTORS</span><h2>{mentors.length} mentor profiles</h2>{mentors.map(item=><div className="lesson-row" key={item.id}><div><strong>{item.name}</strong><small>{item.role} · {item.verified?'Verified':'Pending'}</small></div><button className="text-button" onClick={()=>verifyMentor(item)}>{item.verified?'Remove':'Verify'}</button></div>)}</div><div className="dash-card"><span className="muted"><Building2 size={14}/> COMPANIES</span><h2>{companies.length} company profiles</h2>{companies.map(item=><div className="lesson-row" key={item.company.id}><div><strong>{item.company.name}</strong><small>{item.recruiters.length} recruiter(s) · {item.company.verified?'Verified':'Pending'}</small></div><button className="text-button" onClick={()=>verifyCompany(item)}>{item.company.verified?'Remove':'Verify'}</button></div>)}</div></div></main></Shell>
}
