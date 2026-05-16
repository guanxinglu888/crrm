import client from '@/services/api/client';

export interface ContractListItem {
  id: number;
  name: string;
  contract_no: string;
  customer_name: string;
  amount: number;
  status: string;
  sign_date: string;
  expire_date: string;
  owner_name: string;
}

export interface ContractDetail {
  id: number;
  name: string;
  contract_no: string;
  customer_name: string;
  amount: number;
  status: string;
  sign_date: string;
  expire_date: string;
  owner_name: string;
  description: string;
  signature_image: string;
  payment_plans: PaymentPlan[];
  opportunity?: {
    id: number;
    name: string;
    amount: number;
    stage_name: string;
  };
}

export interface PaymentPlan {
  id: number;
  period: number;
  amount: number;
  pay_date: string;
  status: string;
}

export const contractApi = {
  getList: async (params: { page?: number; size?: number; status?: string; keyword?: string }) => {
    return client.get('/mobile/contract/list', { params });
  },
  getDetail: async (id: number) => {
    return client.get('/mobile/contract/' + id + '/detail');
  },
  sign: async (id: number, signatureImageUri: string) => {
    const formData = new FormData();
    formData.append('signature', { uri: signatureImageUri, type: 'image/png', name: 'signature.png' } as any);
    return client.post('/mobile/contract/' + id + '/sign', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

export default contractApi;
