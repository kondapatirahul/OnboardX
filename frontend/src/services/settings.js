import { api } from './api';
export const settings = {
  account: () => api.get('/settings'),
  password: (current_password,new_password) => api.post('/settings/password',{current_password,new_password}),
};
