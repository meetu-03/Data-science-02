import React,{useEffect,useState} from 'react'
import {Save,UserRound} from 'lucide-react'
import toast from 'react-hot-toast'

export default function MentorProfile({Shell,api}){
  const [form,setForm]=useState({role:'',bio:'',expertise:'',experience_years:0})
  useEffect(()=>{api('/mentor/profile').then(x=>x&&setForm({role:x.role||'',bio:x.bio||'',expertise:x.expertise||'',experience_years:x.experience_years||0}))},[])
  const save=async e=>{e.preventDefault();const result=await api('/mentor/profile',{method:'PATCH',body:JSON.stringify({...form,experience_years:Number(form.experience_years)})});toast[result?'success':'error'](result?'Mentor profile updated':'Could not update mentor profile')}
  return <Shell><main className="container workspace"><div className="eyebrow"><UserRound size={15}/> Mentor profile</div><h1>Make your expertise easy to trust.</h1><p className="section-sub">Give learners and recruiters a clear picture of what you have shipped and can teach.</p><form className="dash-card workspace-form mentor-profile-form" onSubmit={save}><label>Role<input value={form.role} onChange={e=>setForm({...form,role:e.target.value})} minLength="2" required/></label><label>Years of experience<input type="number" min="0" max="80" value={form.experience_years} onChange={e=>setForm({...form,experience_years:e.target.value})}/></label><label>Expertise<textarea value={form.expertise} onChange={e=>setForm({...form,expertise:e.target.value})} placeholder="Cloud systems, Python, distributed systems..." maxLength="500"/></label><label>Bio<textarea value={form.bio} onChange={e=>setForm({...form,bio:e.target.value})} placeholder="What do you help builders understand?" maxLength="5000"/></label><button className="button primary">Save mentor profile <Save size={15}/></button></form></main></Shell>
}
