import { api } from './api';
export const organization = {
  members: (search, role, offset) => api.get('/organization/members?' + new URLSearchParams({search,offset,...(role?{role}:{})})),
  overview: () => api.get('/organization'),
  rename: name => api.patch('/organization', {name}),
};
