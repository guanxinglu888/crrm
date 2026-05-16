import { create } from 'zustand';
import { ContractListItem, ContractDetail } from '@/services/api/contract.api';
import { contractApi } from '@/services/api/contract.api';

interface ContractState {
  contracts: ContractListItem[];
  currentContract: ContractDetail | null;
  total: number;
  page: number;
  hasMore: boolean;
  loading: boolean;
  refreshing: boolean;
  keyword: string;
  statusFilter: string;

  fetchContracts: (reset?: boolean) => Promise<void>;
  refreshContracts: () => Promise<void>;
  loadMore: () => Promise<void>;
  fetchContractDetail: (id: number) => Promise<void>;
  setKeyword: (keyword: string) => void;
  setStatusFilter: (status: string) => void;
  resetFilters: () => void;
  clearCurrentContract: () => void;
}

export const useContractStore = create<ContractState>((set, get) => ({
  contracts: [],
  currentContract: null,
  total: 0,
  page: 1,
  hasMore: true,
  loading: false,
  refreshing: false,
  keyword: '',
  statusFilter: '',

  fetchContracts: async (reset = false) => {
    const state = get();
    if (state.loading) return;

    set({ loading: true });
    try {
      const page = reset ? 1 : state.page;
      const response = await contractApi.getList({
        page,
        size: 20,
        keyword: state.keyword,
        status: state.statusFilter || undefined,
      });

      const data = response.data;
      set({
        contracts: reset ? data.items : [...state.contracts, ...data.items],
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

  refreshContracts: async () => {
    set({ refreshing: true });
    try {
      await get().fetchContracts(true);
    } catch (error) {
      console.error('刷新失败:', error);
    } finally {
      set({ refreshing: false });
    }
  },

  loadMore: async () => {
    const state = get();
    if (state.hasMore && !state.loading) {
      await get().fetchContracts(false);
    }
  },

  fetchContractDetail: async (id: number) => {
    try {
      set({ loading: true });
      const response = await contractApi.getDetail(id);
      set({ currentContract: response.data, loading: false });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  setKeyword: (keyword: string) => {
    set({ keyword });
    get().fetchContracts(true);
  },

  setStatusFilter: (status: string) => {
    set({ statusFilter: status });
    get().fetchContracts(true);
  },

  resetFilters: () => {
    set({ keyword: '', statusFilter: '' });
    get().fetchContracts(true);
  },

  clearCurrentContract: () => {
    set({ currentContract: null });
  },
}));

export default useContractStore;
