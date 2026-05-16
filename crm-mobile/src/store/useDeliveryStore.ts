import { create } from 'zustand';
import { DeliveryListItem, DeliveryDetail } from '@/services/api/delivery.api';
import { deliveryApi } from '@/services/api/delivery.api';

interface DeliveryState {
  deliveries: DeliveryListItem[];
  currentDelivery: DeliveryDetail | null;
  total: number;
  page: number;
  hasMore: boolean;
  loading: boolean;
  refreshing: boolean;
  statusFilter: string;

  fetchDeliveries: (reset?: boolean) => Promise<void>;
  refreshDeliveries: () => Promise<void>;
  loadMore: () => Promise<void>;
  fetchDeliveryDetail: (id: number) => Promise<void>;
  updateDeliveryProgress: (id: number, data: { progress: number; note: string }) => Promise<void>;
  setStatusFilter: (status: string) => void;
  resetFilters: () => void;
  clearCurrentDelivery: () => void;
}

export const useDeliveryStore = create<DeliveryState>((set, get) => ({
  deliveries: [],
  currentDelivery: null,
  total: 0,
  page: 1,
  hasMore: true,
  loading: false,
  refreshing: false,
  statusFilter: '',

  fetchDeliveries: async (reset = false) => {
    const state = get();
    if (state.loading) return;

    set({ loading: true });
    try {
      const page = reset ? 1 : state.page;
      const response = await deliveryApi.getList({
        page,
        size: 20,
        status: state.statusFilter || undefined,
      });

      const data = response.data;
      set({
        deliveries: reset ? data.items : [...state.deliveries, ...data.items],
        total: data.total,
        page: page + 1,
        hasMore: data.has_more,
        loading: false,
      });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  refreshDeliveries: async () => {
    set({ refreshing: true });
    try {
      await get().fetchDeliveries(true);
    } catch (error) {
      console.error('刷新失败:', error);
    } finally {
      set({ refreshing: false });
    }
  },

  loadMore: async () => {
    const state = get();
    if (state.hasMore && !state.loading) {
      await get().fetchDeliveries(false);
    }
  },

  fetchDeliveryDetail: async (id: number) => {
    try {
      set({ loading: true });
      const response = await deliveryApi.getDetail(id);
      set({ currentDelivery: response.data, loading: false });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  updateDeliveryProgress: async (id: number, data: { progress: number; note: string }) => {
    try {
      await deliveryApi.updateProgress(id, data);
      await get().fetchDeliveryDetail(id);
    } catch (error) {
      throw error;
    }
  },

  setStatusFilter: (status: string) => {
    set({ statusFilter: status });
    get().fetchDeliveries(true);
  },

  resetFilters: () => {
    set({ statusFilter: '' });
    get().fetchDeliveries(true);
  },

  clearCurrentDelivery: () => {
    set({ currentDelivery: null });
  },
}));

export default useDeliveryStore;
