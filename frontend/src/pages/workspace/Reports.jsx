import { useEffect, useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { reports, downloadReport } from '../../services/reports';
import { departmentService } from '../../services/departments';
import '../../styles/workspace.css';
export default function Reports(){
  const {user}=useAuth();const admin=['HR_ADMIN','SUPER_ADMIN'].includes(user.role);
  const [departments,setDepartments]=useState([]),[department,setDepartment]=useState(''),[snapshot,setSnapshot]=useState(null),[error,setError]=useState(''),[loading,setLoading]=useState(false),[revision,refresh]=useState(0);
  const [workforce,setWorkforce]=useState(null);
  const [courses,setCourses]=useState(null);
  useEffect(()=>{if(!admin)return;let live=true;setCourses(null);reports.trainingCompletion(department).then(r=>{if(live)setCourses(r.items);}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[admin,department,revision]);
  const [staffing,setStaffing]=useState(null);
  useEffect(()=>{
    if(!admin)return;
    let live=true;setStaffing(null);
    reports.staffing(department).then(r=>{if(live)setStaffing(r.items);}).catch(e=>{if(live)setError(e.message);});
    return()=>{live=false;};
  },[admin,department,revision]);
  useEffect(()=>{if(!admin)return;let live=true;setWorkforce(null);reports.workforce(department).then(r=>{if(live)setWorkforce(r);}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[admin,department,revision]);
  useEffect(()=>{if(!admin)return;let live=true;departmentService.list().then(r=>{if(live)setDepartments(r);}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[admin]);
  useEffect(()=>{if(!admin)return;let live=true;setLoading(true);setSnapshot(null);setError('');reports.snapshot(department).then(r=>{if(live)setSnapshot(r);}).catch(e=>{if(live)setError(e.message);}).finally(()=>{if(live)setLoading(false);});return()=>{live=false;};},[admin,department,revision]);
  if(!admin)return <div className="ws"><h1>Reports</h1><p>Organization reports are available to HR administrators.</p></div>;
  return <div className="ws"><h1>Reports</h1><p>Live organization-wide counts across core modules.</p>{error&&<p role="alert">{error}</p>}<section className="ws-panel ws-row"><label>Department<select value={department} onChange={e=>setDepartment(e.target.value)}><option value="">All departments</option>{departments.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select></label><button onClick={()=>refresh(n=>n+1)} disabled={loading}>Refresh</button><button disabled={!snapshot||loading} onClick={()=>downloadReport(snapshot)}>Export CSV</button></section>{loading&&<p role="status">Loading report…</p>}{workforce&&<section className="ws-panel"><h2>Workforce coverage</h2><div className="ws-grid">{[['Employees',workforce.employees],['Department assigned',workforce.assigned_department],['Manager assigned',workforce.assigned_manager],['Pending leave requests',workforce.pending_leave],['Closed attendance entries',workforce.closed_attendance]].map(([label,value])=><div key={label}><strong>{value}</strong><p>{label}</p></div>)}</div></section>}{staffing&&<section className="ws-panel"><h2>Department staffing</h2><table style={{width:'100%',textAlign:'left'}}><thead><tr><th>Department</th><th>Employees</th><th>With manager</th><th>Coverage</th></tr></thead><tbody>{staffing.map((r,i)=><tr key={i}><td>{r.department}</td><td>{r.employees}</td><td>{r.with_manager}</td><td>{r.employees?Math.round(100*r.with_manager/r.employees)+'%':'—'}</td></tr>)}</tbody></table></section>}{courses&&<section className="ws-panel"><h2>Training completion by course</h2><p>Cancelled assignments excluded.</p>{!courses.length&&<p>No courses yet.</p>}{courses.map(c=><article className="ws-item" key={c.course_id}><strong>{c.title}</strong><p>{c.completed} of {c.assigned} completed</p><progress value={c.completed} max={c.assigned||1}/><span> {c.assigned?Math.round(c.completed/c.assigned*100)+'%':'Not assigned'}</span></article>)}</section>}{snapshot&&<><small>Generated {new Date(snapshot.generated_at).toLocaleString()} · All-time records</small><div className="ws-grid">{snapshot.sections.map(s=>{const total=s.metrics.reduce((n,m)=>n+m.value,0);return <section className="ws-panel" key={s.title}><h2>{s.title}</h2><strong>{total} records</strong>{s.metrics.length===0&&<p>No records</p>}{s.metrics.map(m=><div key={m.name}><div className="ws-row" style={{justifyContent:'space-between'}}><span>{m.name.replaceAll('_',' ')}</span><strong>{m.value}</strong></div><progress value={m.value} max={total||1} style={{width:'100%',accentColor:'#174c45'}}/></div>)}</section>;})}</div></>}</div>;
}
