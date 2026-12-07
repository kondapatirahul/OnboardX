import { useEffect, useState } from 'react';
import { calendar } from '../../services/calendar';
import { useAuth } from '../../context/AuthContext';
import '../../styles/workspace.css';
const blank = {title:'', description:'', event_type:'general', start_date:'', end_date:''};
const utc = value => new Date(/Z$|[+-]\d\d:\d\d$/.test(value) ? value : value+'Z');
const localInput = value => { if(!value) return ''; const d=utc(value); return new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,16); };
export default function Calendar(){
  const {user}=useAuth();
  const admin=['HR_ADMIN','SUPER_ADMIN'].includes(user.role);
  const [month,setMonth]=useState(()=>new Date(new Date().getFullYear(),new Date().getMonth(),1));
  const [rows,setRows]=useState([]), [form,setForm]=useState(blank), [editing,setEditing]=useState(null), [error,setError]=useState(''), [busy,setBusy]=useState(false), [revision,refresh]=useState(0);
  const [search,setSearch]=useState(''), [type,setType]=useState(''), [sort,setSort]=useState('earliest');
  const [duration,setDuration]=useState('all');
  const start=month.toISOString(), end=new Date(month.getFullYear(),month.getMonth()+1,1).toISOString();
  useEffect(()=>{let active=true; setError(''); calendar.list(start,end,search,type,sort,duration).then(data=>{if(active)setRows(data);}).catch(e=>{if(active){setRows([]);setError(e.message);}});return()=>{active=false;};},[start,end,revision,search,type,sort,duration]);
  const change=e=>setForm(f=>({...f,[e.target.name]:e.target.value}));
  async function act(fn){setBusy(true);setError('');try{await fn();refresh(n=>n+1);}catch(e){setError(e.message);}finally{setBusy(false);}}
  function edit(row){setEditing(row.id);setForm({title:row.title,description:row.description||'',event_type:row.event_type,start_date:localInput(row.start_date),end_date:localInput(row.end_date)});}
  function submit(e){e.preventDefault();act(async()=>{await calendar.save({...form,start_date:new Date(form.start_date).toISOString(),end_date:form.end_date?new Date(form.end_date).toISOString():null},editing);setForm(blank);setEditing(null);});}
  return <div className="ws"><h1>Calendar</h1><p>Organization events and upcoming activities.</p>{error&&<p role="alert">{error}</p>}
    <div className="ws-panel ws-row"><button onClick={()=>setMonth(m=>new Date(m.getFullYear(),m.getMonth()-1,1))}>Previous</button><h2>{month.toLocaleDateString(undefined,{month:'long',year:'numeric'})}</h2><button onClick={()=>setMonth(m=>new Date(m.getFullYear(),m.getMonth()+1,1))}>Next</button></div>
    {admin&&<form className="ws-panel" onSubmit={submit}><h2>{editing?'Edit event':'Create event'}</h2><label>Title<input required maxLength={255} name="title" value={form.title} onChange={change}/></label><label>Type<select name="event_type" value={form.event_type} onChange={change}>{['general','meeting','holiday','training','onboarding'].map(t=><option key={t}>{t}</option>)}</select></label><div className="ws-row"><label>Start<input required type="datetime-local" name="start_date" value={form.start_date} onChange={change}/></label><label>End<input type="datetime-local" name="end_date" value={form.end_date} onChange={change}/></label></div><label>Description<textarea name="description" maxLength={4000} value={form.description} onChange={change}/></label><button disabled={busy}>Save event</button>{editing&&<button type="button" onClick={()=>{setEditing(null);setForm(blank);}}>Cancel</button>}</form>}
    <section className="ws-panel"><h2>Monthly agenda</h2><div className="ws-row"><label>Search events<input maxLength={120} value={search} onChange={e=>setSearch(e.target.value)}/></label><label>Event type<select value={type} onChange={e=>setType(e.target.value)}><option value="">All types</option>{['general','meeting','holiday','training','onboarding'].map(t=><option key={t}>{t}</option>)}</select></label><label>Order<select value={sort} onChange={e=>setSort(e.target.value)}><option value="earliest">Earliest first</option><option value="latest">Latest first</option></select></label><label>Duration<select value={duration} onChange={e=>setDuration(e.target.value)}><option value="all">All events</option><option value="timed">With duration</option><option value="instant">Single time</option></select></label><button onClick={()=>{setDuration('all');setSearch('');setType('');setSort('earliest');}}>Clear filters</button></div>{rows.length===0&&<p>No events this month.</p>}{rows.map(r=><article className="ws-item" key={r.id}><strong>{r.title}</strong><p>{r.event_type} · {utc(r.start_date).toLocaleString()}{r.end_date?' – '+utc(r.end_date).toLocaleString():''}</p><p>{r.description}</p>{admin&&<div className="ws-row"><button onClick={()=>edit(r)}>Edit</button><button disabled={busy} onClick={()=>{if(window.confirm('Delete this event?'))act(()=>calendar.remove(r.id));}}>Delete</button></div>}</article>)}</section></div>;
}
