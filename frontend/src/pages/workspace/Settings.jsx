import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { settings } from '../../services/settings';
import '../../styles/workspace.css';
const blank={current:'',next:'',confirm:''};
export default function Settings(){
  const [account,setAccount]=useState(null),[form,setForm]=useState(blank),[show,setShow]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
  useEffect(()=>{let live=true;settings.account().then(r=>{if(live)setAccount(r);}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[]);
  const change=e=>setForm(f=>({...f,[e.target.name]:e.target.value}));
  async function submit(e){e.preventDefault();setError('');setNotice('');if(form.next!==form.confirm){setError('Passwords do not match.');return;}if(new TextEncoder().encode(form.next).length>72){setError('New password exceeds 72 UTF-8 bytes.');return;}setBusy(true);try{const r=await settings.password(form.current,form.next);setNotice(r.message);setForm(blank);setShow(false);}catch(e){setError(e.message);}finally{setBusy(false);}}
  return <div className="ws"><h1>Settings</h1><p>Manage your account security.</p>{error&&<p role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}{account&&<section className="ws-panel"><h2>Account details</h2><p>{account.full_name}</p><p>{account.email}</p><p>{account.role.replaceAll('_',' ')}</p><Link to="/profile">Edit my profile</Link></section>}<form className="ws-panel" onSubmit={submit}><h2>Change password</h2><p>Use a unique password with at least 12 characters. Existing sessions remain valid until they expire or are signed out.</p><label>Current password<input required name="current" type={show?'text':'password'} autoComplete="current-password" value={form.current} onChange={change}/></label><label>New password<input required minLength={12} maxLength={72} name="next" type={show?'text':'password'} autoComplete="new-password" value={form.next} onChange={change}/></label><label>Confirm new password<input required name="confirm" type={show?'text':'password'} autoComplete="new-password" value={form.confirm} onChange={change}/></label><label><input type="checkbox" checked={show} onChange={e=>setShow(e.target.checked)}/> Show passwords</label><button disabled={busy}>Update password</button></form></div>;
}
