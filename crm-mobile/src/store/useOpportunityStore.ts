import { create } from 'zustand';
import { opportunityApi } from '@/services/api/opportunity.api';
import {
  Opportunity,
  OpportunityListItem,
  OpportunityFormData,
  OpportunityFunnelData,
} from '@/types';

interface OpportunityState {
  opportunities: OpportunityListItem[];
  currentOpportunity: Opportunity | null;
  total: number;
  page: number;
  hasMore: boolean;
  loading: boolean;
  refreshing: boolean;
  keyword: string;
  stageFilter: string;
  funnelData: OpportunityFunnelData | null;
  funnelLoading: boolean;

  fetchOpportunities: (reset?: boolean) => Promise<void>;
  refreshOpportunities: () => Promise<void>;
  loadMore: () => Promise<void>;
  fetchDetail: (id: number) => Promise<void>;
  createOpportunity: (data: OpportunityFormData) => Promise<void>;
  updateOpportunity: (id: number, data: OpportunityFormData) => Promise<void>;
  advanceStage: (id: number, newStage: string, note: string) => Promise<void>;
  fetchFunnelData: (timeRange?: string) => Promise<void>;
  setKeyword: (keyword: string) => void;
  setStageFilter: (stage: string) => void;
  resetFilters: () => void;
  clearCurrent: () => void;
}

export const useOpportunityStore = create<OpportunityState>((set, get) => ({
  opportunities: [],
  currentOpportunity: null,
  total: 0,
  page: 1,
  hasMore: true,
  loading: false,
  refreshing: false,
  keyword: '',
  stageFilter: '',
  funnelData: null,
  funnelLoading: false,

  fetchOpportunities: async (reset = false) => {
    const state = get();
    if (state.loading) return;

    set({ loading: true });
    try {
      const page = reset ? 1 : state.page;
      const response = await opportunityApi.getList({
        page,
        size: 20,
        keyword: state.keyword,
        stage: state.stageFilter || undefined,
      });

      const data = response.data;
      set({
        opportunities: reset ? data.items : [...state.opportunities, ...data.items],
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

  refreshOpportunities: async () => {
    set({ refreshing: true });
    try {
      await get().fetchOpportunities(true);
    } catch (error) {
      console.error('商机列表刷新失败:', error);
    } finally {
      set({ refreshing: false });
    }
  },

  loadMore: async () => {
    const state = get();
    if (state.hasMore && !state.loading) {
      await get().fetchOpportunities(false);
    }
  },

  fetchDetail: async (id: number) => {
    set({ loading: true });
    try {
      const response = await opportunityApi.getDetail(id);
      set({ currentOpportunity: response.data, loading: false });
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  createOpportunity: async (data: OpportunityFormData) => {
    set({ loading: true });
    try {
      await opportunityApi.create(data);
      set({ loading: false });
      get().refreshOpportunities();
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  updateOpportunity: async (id: number, data: OpportunityFormData) => {
    set({ loading: true });
    try {
      await opportunityApi.update(id, data);
      set({ loading: false });
      if (get().currentOpportunity?.id === id) {
        await get().fetchDetail(id);
      }
      get().refreshOpportunities();
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  advanceStage: async (id: number, newStage: string, note: string) => {
    set({ loading: true });
    try {
      await opportunityApi.advanceStage(id, { new_stage: newStage, note });
      set({ loading: false });
      await get().fetchDetail(id);
      get().refreshOpportunities();
    } catch (error) {
      set({ loading: false });
      throw error;
    }
  },

  fetchFunnelData: async (timeRange = 'month') => {
    set({ funnelLoading: true });
    try {
      const response = await opportunityApi.getFunnelData(timeRange);
      set({ funnelData: response.data, funnelLoading: false });
    } catch (error) {
      set({ funnelLoading: false });
      throw error;
    }
  },

  setKeyword: (keyword: string) => {
    set({ keyword });
    get().fetchOpportunities(true);
  },

  setStageFilter: (stage: string) => {
    set({ stageFilter: stage });
    get().fetchOpportunities(true);
  },

  resetFilters: () => {
    set({ keyword: '', stageFilter: '' });
    get().fetchOpportunities(true);
  },

  clearCurrent: () => {
    set({ currentOpportunity: null });
  },
}));

export default useOpportunityStore;
