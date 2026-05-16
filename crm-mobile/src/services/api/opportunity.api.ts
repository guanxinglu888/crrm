import client from '@/services/api/client';

export const opportunityApi = {
  getList: async (params: { page?: number; size?: number; stage?: string; keyword?: string }) => {
    return client.get('/mobile/opportunity/list', { params });
  },
  getDetail: async (id: number) => {
    return client.get('/mobile/opportunity/' + id);
  },
  create: async (data: any) => {
    return client.post('/mobile/opportunity/create', data);
  },
  update: async (id: number, data: any) => {
    return client.put('/mobile/opportunity/' + id + '/update', data);
  },
  advanceStage: async (id: number, data: { new_stage: string; note: string }) => {
    return client.post('/mobile/opportunity/' + id + '/advance-stage', data);
  },
  getFunnelData: async (timeRange: string = 'month') => {
    return client.get('/mobile/opportunity/funnel-data', { params: { time_range: timeRange } });
  },
};
export default opportunityApi;
