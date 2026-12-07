import { api } from './api';
export const attendance = {
  leaves: () => api.get('/attendance/leave'),
  balance: () => api.get('/attendance/balance'),
  records: () => api.get('/attendance/records'),
  request: data => api.post('/attendance/leave', data),
  decide: (id, status, note) => api.patch(`/attendance/leave/${id}/decision`, {status, note}),
  cancel: id => api.patch(`/attendance/leave/${id}/cancel`, {}),
  clock: action => api.post(`/attendance/check-${action}`, {}),
};
