import { useEffect, useState, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import { attendance } from '../services/attendance';
import '../styles/attendance/attendance.css';

const initial = {category:'annual', start_day:'', end_day:'', reason:''};
const time = value => value ? new Date(value.endsWith('Z') ? value : value + 'Z').toLocaleString('en-IN', {timeZone:'Asia/Kolkata'}) : '—';
export default function AttendancePage() {
  const {user} = useAuth();
  const manager = ['HR_ADMIN','SUPER_ADMIN','MANAGER'].includes(user?.role);
  const [leaves,setLeaves] = useState([]);
  const [records,setRecords] = useState([]);
  const [balance,setBalance] = useState(null);
  const [form,setForm] = useState(initial);
  const [error,setError] = useState('');
  const [busy,setBusy] = useState(false);
  const [filter,setFilter] = useState('all');
  const [search,setSearch] = useState('');
  const refresh = useCallback(async () => {
    const results = await Promise.allSettled([attendance.leaves(),attendance.records(),attendance.balance()]);
    if(results[0].status === 'fulfilled') setLeaves(results[0].value);
    if(results[1].status === 'fulfilled') setRecords(results[1].value);
    setBalance(results[2].status === 'fulfilled' ? results[2].value : null);
    const failure = results.slice(0,2).find(r=>r.status==='rejected');
    if(failure) setError(failure.reason.message);
  },[]);
  useEffect(()=>{refresh();},[refresh]);
  async function act(fn) {
    setBusy(true); setError('');
    try { await fn(); await refresh(); } catch(e) { setError(e.message); } finally {setBusy(false);}
  }
  const field = key => ({value:form[key],onChange:e=>setForm(old=>({...old,[key]:e.target.value}))});
  const matches = row => row.employee_name.toLowerCase().includes(search.toLowerCase());
  const visible = leaves.filter(r=>matches(r)&&(filter==='all'||r.status===filter));
  function exportRecords(){
    const escape = value => '"'+String(value??'').replace(/^[=+@\-\t\r]/,"'$&").replaceAll('"','""')+'"';
    const csv = [['Employee','Date','Check in (IST)','Check out (IST)','Minutes'],...records.filter(matches).map(r=>[r.employee_name,r.work_day,time(r.check_in),time(r.check_out),r.minutes])].map(row=>row.map(escape).join(',')).join('\n');
    const url=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));
    const link=document.createElement('a'); link.href=url; link.download='attendance.csv'; link.click(); URL.revokeObjectURL(url);
  }
  return <main className="att-page">
    <header><h1>Leave & attendance</h1><p>Manage time off and daily working hours.</p></header>
    {error && <p role="alert" className="att-error">{error}</p>}
    <section className="att-cards">
      {Object.entries(balance||{}).map(([kind,b])=><article key={kind}><h3>{kind} leave</h3><strong>{b.remaining} days</strong><p>{b.reserved} reserved of {b.allowance}</p></article>)}
      <article><h3>Pending requests</h3><strong>{leaves.filter(r=>r.status==='pending').length}</strong><p>Visible records</p></article>
    </section>
    {balance && <section className="att-panel"><h2>Daily attendance</h2><p>Work day uses India Standard Time.</p><div className="att-actions"><button disabled={busy} onClick={()=>act(()=>attendance.clock('in'))}>Check in</button><button disabled={busy} onClick={()=>act(()=>attendance.clock('out'))}>Check out</button></div></section>}
    {balance && <section className="att-panel"><h2>Request leave</h2><form onSubmit={e=>{e.preventDefault();act(async()=>{await attendance.request(form);setForm(initial);});}}>
      <div className="att-fields"><label>Category<select {...field('category')}><option value="annual">Annual</option><option value="sick">Sick</option><option value="unpaid">Unpaid</option></select></label><label>Start date<input required type="date" {...field('start_day')}/></label><label>End date<input required type="date" min={form.start_day} {...field('end_day')}/></label></div>
      <label>Reason<textarea required minLength={3} maxLength={2000} {...field('reason')}/></label><button disabled={busy}>Submit request</button></form></section>}
    <section className="att-panel"><h2>Leave requests</h2><div className="att-fields"><label>Employee search<input value={search} onChange={e=>setSearch(e.target.value)}/></label><label>Status<select value={filter} onChange={e=>setFilter(e.target.value)}>{['all','pending','approved','rejected','cancelled'].map(s=><option key={s}>{s}</option>)}</select></label></div>
      <div className="att-scroll"><table><thead><tr>{['Employee','Category','Dates','Days','Reason','Status','Decision','Actions'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{visible.map(r=><tr key={r.id}><td>{r.employee_name}</td><td>{r.category}</td><td>{r.start_day} – {r.end_day}</td><td>{r.days}</td><td>{r.reason}</td><td>{r.status}</td><td>{r.decision_note||'—'}</td><td>{r.status==='pending'&&<div className="att-actions">{manager&&['approved','rejected'].map(s=><button key={s} disabled={busy} onClick={()=>{const note=window.prompt('Decision note (optional)','');if(note!==null)act(()=>attendance.decide(r.id,s,note));}}>{s==='approved'?'Approve':'Reject'}</button>)}<button disabled={busy} onClick={()=>act(()=>attendance.cancel(r.id))}>Cancel own request</button></div>}</td></tr>)}</tbody></table>{!visible.length&&<p>No matching requests.</p>}</div>
    </section>
    <section className="att-panel"><div className="att-actions"><h2>Attendance history</h2><button onClick={exportRecords}>Export CSV</button></div><div className="att-scroll"><table><thead><tr>{['Employee','Date','Check in','Check out','Minutes'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{records.filter(matches).map(r=><tr key={r.id}><td>{r.employee_name}</td><td>{r.work_day}</td><td>{time(r.check_in)}</td><td>{time(r.check_out)}</td><td>{r.minutes??'Open'}</td></tr>)}</tbody></table>{!records.filter(matches).length&&<p>No attendance records.</p>}</div></section>
  </main>;
}
