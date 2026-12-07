import { api } from './api';
export const notifications = {
  setRead: (id, is_read) => api.patch(`/notifications/${id}/state`, {is_read}),
  clearRead: () => api.delete('/notifications/read'),
  list: (unread, offset, search = '', category = '', newest_first = true, days = "") => api.get('/notifications?' + new URLSearchParams({unread,offset,limit:20,search,newest_first,...(days?{days}:{}),...(category?{category}:{})})),
  read: id => api.patch(`/notifications/${id}/read`, {}),
  readAll: () => api.patch('/notifications/read-all', {}),
  recipients: () => api.get('/notifications/recipients'),
  announce: data => api.post('/notifications/announcements', data),
};
