import { api } from './api';
export const settings = {
  activity: offset => api.get('/settings/security-activity?' + new URLSearchParams({offset,limit:20})),
  account: () => api.get('/settings'),
  password: (current_password,new_password) => api.post('/settings/password',{current_password,new_password}),
};
