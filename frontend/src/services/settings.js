import { api } from './api';
export const settings = {
  activity: (offset, action = "") => api.get('/settings/security-activity?' + new URLSearchParams({offset,limit:20,...(action?{action}:{})})),
  account: () => api.get('/settings'),
  password: (current_password,new_password) => api.post('/settings/password',{current_password,new_password}),
};
