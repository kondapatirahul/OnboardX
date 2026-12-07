import { api } from './api';
export const settings = {
  activity: (offset, action = "", days = "", order = "newest", limit = 20) => api.get('/settings/security-activity?' + new URLSearchParams({offset,limit,order,...(action?{action}:{}),...(days?{days}:{})})),
  account: () => api.get('/settings'),
  password: (current_password,new_password) => api.post('/settings/password',{current_password,new_password}),
};
