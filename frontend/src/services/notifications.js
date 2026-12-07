import { api } from './api';
export const notifications = {
  clearRead: () => api.delete('/notifications/read'),
  list: (unread, offset, search = '', category = '') => api.get('/notifications?' + new URLSearchParams({unread,offset,limit:20,search,...(category?{category}:{})})),
  read: id => api.patch(`/notifications/${id}/read`, {}),
  readAll: () => api.patch('/notifications/read-all', {}),
  recipients: () => api.get('/notifications/recipients'),
  announce: data => api.post('/notifications/announcements', data),
};
