import { api } from './api';
export const organization = {
  overview: () => api.get('/organization'),
  rename: name => api.patch('/organization', {name}),
};
