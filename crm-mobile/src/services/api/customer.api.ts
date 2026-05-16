import client from '@/services/api/client';
import { CustomerListItem, CreateCustomerRequest } from '@/types';

export const customerApi = {
  getList: async (params: {
    page?: number;
    size?: number;
    keyword?: string;
    status?: string;
    level?: string;
  }) => {
    return client.get('/mobile/customer/list', { params });
  },

  getDetail: async (id: number) => {
    return client.get(`/mobile/customer/${id}/detail`);
  },

  create: async (data: CreateCustomerRequest) => {
    return client.post('/mobile/customer/create', data);
  },

  update: async (id: number, data: Partial<CreateCustomerRequest>) => {
    return client.put(`/mobile/customer/${id}/update`, data);
  },

  delete: async (id: number) => {
    return client.delete(`/mobile/customer/${id}`);
  },

  scanCard: async (imageUri: string) => {
    const formData = new FormData();
    formData.append('image', {
      uri: imageUri,
      type: 'image/jpeg',
      name: 'card.jpg',
    } as any);

    return client.post('/mobile/customer/scan-card', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

export default customerApi;
