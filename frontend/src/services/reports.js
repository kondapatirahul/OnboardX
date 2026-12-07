import { api } from './api';
export const reports = {
  trainingCompletion: department => api.get('/reports/training-completion' + (department ? '?' + new URLSearchParams({department_id:department}) : '')),
  staffing: department => api.get("/reports/staffing" + (department ? "?" + new URLSearchParams({department_id:department}) : "")),
  workforce: department => api.get('/reports/workforce' + (department ? '?' + new URLSearchParams({department_id:department}) : '')),
  snapshot: department => api.get('/reports' + (department ? '?' + new URLSearchParams({department_id:department}) : '')),
};
export function downloadStaffingReport(items){
  const safe = value => '"'+String(value??'').replace(/^[=+@\-\t\r]/,"'$&").replaceAll('"','""')+'"';
  const rows = [['Department','Employees','With manager','Without manager'], ...items.map(r=>[r.department,r.employees,r.with_manager,r.without_manager])];
  const url = URL.createObjectURL(new Blob([rows.map(r=>r.map(safe).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
  const anchor = document.createElement('a');
  anchor.href=url; anchor.download='department-staffing.csv'; anchor.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
export function downloadCourseReport(courses){
  const escape = value => '"'+String(value??'').replace(/^[=+@\-\t\r]/,"'$&").replaceAll('"','""')+'"';
  const rows = [['Course','Assigned','Completed','Remaining'], ...courses.map(c=>[c.title,c.assigned,c.completed,c.remaining])];
  const url = URL.createObjectURL(new Blob([rows.map(r=>r.map(escape).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
  const anchor = document.createElement('a');
  anchor.href=url; anchor.download='training-completion.csv'; anchor.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
export function downloadReport(snapshot){
  const safe = value => '"'+String(value??'').replace(/^[=+@\-\t\r]/,"'$&").replaceAll('"','""')+'"';
  const rows=[['Section','Metric','Count','Generated at'],...snapshot.sections.flatMap(s=>s.metrics.map(m=>[s.title,m.name,m.value,snapshot.generated_at]))];
  const url=URL.createObjectURL(new Blob([rows.map(row=>row.map(safe).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'}));
  const a=document.createElement('a');a.href=url;a.download='onboardx-report.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
