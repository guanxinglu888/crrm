import client from '@/services/api/client';

export interface RenewalListItem {
  id: number;
  contract_id: number;
  customer_name: string;
  renewal_amount: number;
  renewal_end_date: string;
  status: number;
  reminder_date?: string;
  remark: string;
}

export interface RenewalDetail {
  id: number;
  contract_id: number;
  contract_name: string;
  customer_id: number;
  customer_name: string;
  renewal_amount: number;
  renewal_start_date?: string;
  renewal_end_date: string;
  status: number;
  reminder_date?: string;
  reminder_status?: number;
  remark: string;
  owner_id: number;
  owner_name: string;
  create_time: string;
  update_time: string;
}

export interface RenewalStats {
  total: number;
  pending: number;
  processing: number;
  completed: number;
  lost: number;
  expiringSoon: number;
  renewalRate: number;
  totalAmount: number;
  completedAmount: number;
}

export const renewalApi = {
  getList: async (params: { page?: number; size?: number; status?: number; keyword?: string; customer_id?: number }) => {
    return client.get('/mobile/renewal/list', { params });
  },

  getDetail: async (id: number) => {
    return client.get('/mobile/renewal/' + id);
  },

  create: async (data: {
    contract_id: number;
    customer_id?: number;
    renewal_amount?: number;
    renewal_start_date?: string;
    renewal_end_date: string;
    status?: number;
    remark?: string;
  }) => {
    return client.post('/mobile/renewal/', data);
  },

  update: async (id: number, data: {
    renewal_end_date?: string;
    renewal_amount?: number;
    status?: number;
    remark?: string;
    reminder_date?: string;
    reminder_status?: number;
  }) => {
    return client.put('/mobile/renewal/' + id, data);
  },

  delete: async (id: number) => {
    return client.delete('/mobile/renewal/' + id);
  },

  toContract: async (id: number, data: {
    contract_name?: string;
    contract_type?: string;
    start_date?: string;
    sign_date?: string;
    remark?: string;
  }) => {
    return client.post('/mobile/renewal/' + id + '/to-contract', data);
  },

  batchConfirm: async (ids: number[], data: {
    confirm_date?: string;
    discount?: number;
    remark?: string;
  }) => {
    return client.post('/mobile/renewal/batch-confirm', { ids, ...data });
  },

  getStats: async () => {
    return client.get('/mobile/renewal/stats');
  },
};

export default renewalApi;
