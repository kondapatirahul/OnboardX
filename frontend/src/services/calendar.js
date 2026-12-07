import { api } from './api';
export const calendar = {
  list: (start, end, search = '', type = '', sort = 'earliest', duration = 'all', search_scope = 'all', audience = 'all') => api.get('/calendar?' + new URLSearchParams({start, end, search, sort, duration, search_scope, audience, ...(type ? {event_type:type} : {})})),
  save: (data, id) => id ? api.put(`/calendar/${id}`, data) : api.post('/calendar', data),
  remove: id => api.delete(`/calendar/${id}`),
};
