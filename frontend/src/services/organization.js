import { api } from './api';
export const organization = {
  members: (search, role, offset, active = '', sort = 'name') => api.get('/organization/members?' + new URLSearchParams({search,offset,sort,...(role?{role}:{}),...(active!==''?{active}:{})})),
  overview: () => api.get('/organization'),
  rename: name => api.patch('/organization', {name}),
};
