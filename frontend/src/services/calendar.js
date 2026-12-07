import { api } from './api';
export const calendar = {
  list: (start, end) => api.get('/calendar?' + new URLSearchParams({start, end})),
  save: (data, id) => id ? api.put(`/calendar/${id}`, data) : api.post('/calendar', data),
  remove: id => api.delete(`/calendar/${id}`),
};
