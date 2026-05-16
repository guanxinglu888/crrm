import { create } from 'zustand';
import { CustomerListItem } from '@/types';
import { customerApi } from '@/services/api/customer.api';

interface CustomerState {
  customers: CustomerListItem[];
  total: number;
  page: number;
  hasMore: boolean;
  loading: boolean;
  refreshing: boolean;
  keyword: string;
  statusFilter: string;
  levelFilter: string;

  fetchCustomers: (reset?: boolean) => Promise<void>;
  refreshCustomers: () => Promise<void>;
  loadMore: () => Promise<void>;
  setKeyword: (keyword: string) => void;
  setStatusFilter: (status: string) => void;
  setLevelFilter: (level: string) => void;
  resetFilters: () => void;
}

export const useCustomerStore = create<CustomerState>((set, get) => ({
  customers: [],
  total: 0,
  page: 1,
  hasMore: true,
  loading: false,
  refreshing: false,
  keyword: '',
  statusFilter: '',
  levelFilter: '',

  fetchCustomers: async (reset = false) => {
    const state = get();
    if (state.loading) return;

    set({ loading: true });
    try {
      const page = reset ? 1 : state.page;
      const response = await customerApi.getList({
        page,
        size: 20,
        keyword: state.keyword,
        status: state.statusFilter || undefined,
        level: state.levelFilter || undefined,
      });

      const data = response.data;
      set({
        customers: reset ? data.items : [...state.customers, ...data.items],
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

  refreshCustomers: async () => {
    set({ refreshing: true });
    try {
      await get().fetchCustomers(true);
    } catch (error) {
      console.error('Refresh failed:', error);
    } finally {
      set({ refreshing: false });
    }
  },

  loadMore: async () => {
    const state = get();
    if (state.hasMore && !state.loading) {
      await get().fetchCustomers(false);
    }
  },

  setKeyword: (keyword: string) => {
    set({ keyword });
    get().fetchCustomers(true);
  },

  setStatusFilter: (status: string) => {
    set({ statusFilter: status });
    get().fetchCustomers(true);
  },

  setLevelFilter: (level: string) => {
    set({ levelFilter: level });
    get().fetchCustomers(true);
  },

  resetFilters: () => {
    set({ keyword: '', statusFilter: '', levelFilter: '' });
    get().fetchCustomers(true);
  },
}));

export default useCustomerStore;
