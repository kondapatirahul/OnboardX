import { api } from './api';
export const memberSortOptions = [{value:"name",label:"Name"},{value:"email",label:"Email"},{value:"created",label:"Account creation date"}];
export const organization = {
  members: (search, role, offset, active = '', sort = 'name', direction = 'asc', search_scope = 'all') => api.get('/organization/members?' + new URLSearchParams({search,offset,sort,direction,search_scope,...(role?{role}:{}),...(active!==''?{active}:{})})),
  overview: () => api.get('/organization'),
  rename: name => api.patch('/organization', {name}),
};
