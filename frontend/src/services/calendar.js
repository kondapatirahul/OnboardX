import { api } from './api';
export const calendar = {
  list: (start, end, search = '', type = '') => api.get('/calendar?' + new URLSearchParams({start, end, search, ...(type ? {event_type:type} : {})})),
  save: (data, id) => id ? api.put(`/calendar/${id}`, data) : api.post('/calendar', data),
  remove: id => api.delete(`/calendar/${id}`),
};
