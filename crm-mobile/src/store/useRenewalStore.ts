import { create } from 'zustand';
import { RenewalListItem, RenewalDetail, RenewalStats } from '@/services/api/renewal.api';
import { renewalApi } from '@/services/api/renewal.api';

interface RenewalState {
  renewals: RenewalListItem[];
  currentRenewal: RenewalDetail | null;
  stats: RenewalStats | null;
  total: number;
  page: number;
  hasMore: boolean;
  loading: boolean;
  refreshing: boolean;
  keyword: string;
  statusFilter: number | null;
  customerId: number | null;

  fetchRenewals: (reset?: boolean) => Promise<void>;
  refreshRenewals: () => Promise<void>;
  loadMore: () => Promise<void>;
  fetchRenewalDetail: (id: number) => Promise<void>;
  fetchStats: () => Promise<void>;
  createRenewal: (data: any) => Promise<void>;
  updateRenewal: (id: number, data: any) => Promise<void>;
  deleteRenewal: (id: number) => Promise<void>;
  renewToContract: (id: number, data: any) => Promise<any>;
  batchConfirm: (ids: number[], data: any) => Promise<void>;
  setKeyword: (keyword: string) => void;
  setStatusFilter: (status: number | null) => void;
  setCustomerId: (customerId: number | null) => void;
  resetFilters: () => void;
  clearCurrentRenewal: () => void;
}

export const useRenewalStore = create<RenewalState>((set, get) => ({
  renewals: [],
  currentRenewal: null,
  stats: null,
  total: 0,
  page: 1,
  hasMore: true,
  loading: false,
  refreshing: false,
  keyword: '',
  statusFilter: null,
  customerId: null,

  fetchRenewals: async (reset = false) => {
    const state = get();
    if (state.loading) return;

    set({ loading: true });
    try {
      const page = reset ? 1 : state.page;
      const response = await renewalApi.getList({
        page,
        size: 20,
        keyword: state.keyword,
        status: state.statusFilter ?? undefined,
        customer_id: state.customerId ?? undefined,
      });

      const data = response.data;
      set({
        renewals: reset ? data.items : [...state.renewals, ...data.items],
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

  refreshRenewals: async () => {
    set({ refreshing: true });
    try {
      await get().fetchRenewals(true);
    } catch (error) {
      console.error('刷新失败:', error);
    } finally {
      set({ refreshing: false });
    }
  },

  loadMore: async () => {
    const state = get();
    if (state.hasMore && !state.loading) {
      await get().fetchRenewals(false);
    }
  },

  fetchRenewalDetail: async (id: number) => {
    try {
      set({ loading: true });
      const response = await renewalApi.getDetail(id);
      set({ currentRenewal: response.data, loading: false });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  fetchStats: async () => {
    try {
      const response = await renewalApi.getStats();
      set({ stats: response.data });
    } catch (error) {
      console.error('获取统计失败:', error);
    }
  },

  createRenewal: async (data) => {
    try {
      set({ loading: true });
      await renewalApi.create(data);
      set({ loading: false });
      get().refreshRenewals();
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  updateRenewal: async (id: number, data) => {
    try {
      set({ loading: true });
      await renewalApi.update(id, data);
      set({ loading: false });
      if (get().currentRenewal?.id === id) {
        get().fetchRenewalDetail(id);
      }
      get().refreshRenewals();
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  deleteRenewal: async (id: number) => {
    try {
      set({ loading: true });
      await renewalApi.delete(id);
      set({ loading: false });
      get().refreshRenewals();
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  renewToContract: async (id: number, data) => {
    try {
      set({ loading: true });
      const response = await renewalApi.toContract(id, data);
      set({ loading: false });
      get().refreshRenewals();
      return response.data;
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  batchConfirm: async (ids: number[], data) => {
    try {
      set({ loading: true });
      await renewalApi.batchConfirm(ids, data);
      set({ loading: false });
      get().refreshRenewals();
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  setKeyword: (keyword: string) => {
    set({ keyword });
    get().fetchRenewals(true);
  },

  setStatusFilter: (status: number | null) => {
    set({ statusFilter: status });
    get().fetchRenewals(true);
  },

  setCustomerId: (customerId: number | null) => {
    set({ customerId });
    get().fetchRenewals(true);
  },

  resetFilters: () => {
    set({ keyword: '', statusFilter: null, customerId: null });
    get().fetchRenewals(true);
  },

  clearCurrentRenewal: () => {
    set({ currentRenewal: null });
  },
}));

export default useRenewalStore;
