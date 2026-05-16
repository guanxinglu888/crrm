import { create } from 'zustand';
import NetInfo from '@react-native-community/netinfo';

interface AppState {
  isConnected: boolean;
  isOnline: boolean;
  isAppLoading: boolean;
  errorMessage: string | null;
  
  setNetworkStatus: (isConnected: boolean, isOnline: boolean) => void;
  setLoading: (isLoading: boolean) => void;
  setError: (message: string | null) => void;
  clearError: () => void;
  initializeNetworkListener: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  isConnected: true,
  isOnline: true,
  isAppLoading: true,
  errorMessage: null,

  setNetworkStatus: (isConnected: boolean, isOnline: boolean) =>
    set({ isConnected, isOnline }),

  setLoading: (isLoading: boolean) => set({ isAppLoading: isLoading }),
  
  setError: (message: string | null) => set({ errorMessage: message }),
  
  clearError: () => set({ errorMessage: null }),

  initializeNetworkListener: () => {
    const unsubscribe = NetInfo.addEventListener((state) => {
      set({
        isConnected: state.isConnected ?? false,
        isOnline: state.isInternetReachable ?? false,
      });
    });
    
    return unsubscribe;
  },
}));

export default useAppStore;
