import client from '@/services/api/client';

export interface DeliveryListItem {
  id: number;
  project_name: string;
  customer_name: string;
  progress: number;
  status: string;
  deadline: string;
  owner_name: string;
}

export interface DeliveryDetail {
  id: number;
  project_name: string;
  customer_name: string;
  progress: number;
  status: string;
  deadline: string;
  owner_name: string;
  description: string;
  tasks: DeliveryTask[];
  documents: DeliveryDocument[];
  contract_name: string;
  contract_no: string;
}

export interface DeliveryTask {
  id: number;
  name: string;
  completed: boolean;
  deadline: string;
}

export interface DeliveryDocument {
  id: number;
  name: string;
  type: string;
  size: number;
  upload_date: string;
  download_url: string;
}

export const deliveryApi = {
  getList: async (params: { page?: number; size?: number; status?: string }) => {
    return client.get('/mobile/delivery/list', { params });
  },
  getDetail: async (id: number) => {
    return client.get('/mobile/delivery/' + id + '/detail');
  },
  updateProgress: async (id: number, data: { progress: number; note: string }) => {
    return client.put('/mobile/delivery/' + id + '/update-progress', data);
  },
};

export default deliveryApi;
