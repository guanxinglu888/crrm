import { useState, useCallback } from 'react';
import { RefreshControl } from 'react-native';
import { useAppStore } from '@/store/useAppStore';

export function usePullToRefresh(onRefresh: () => Promise<void>) {
  const [refreshing, setRefreshing] = useState(false);
  const { isOnline } = useAppStore();

  const handleRefresh = useCallback(async () => {
    if (!isOnline) return;
    setRefreshing(true);
    try {
      await onRefresh();
    } catch (error) {
      console.error('Refresh failed:', error);
    } finally {
      setRefreshing(false);
    }
  }, [onRefresh, isOnline]);

  const refreshControl = useCallback(
    () => (
      <RefreshControl
        refreshing={refreshing}
        onRefresh={handleRefresh}
        colors={['#409eff']}
        tintColor="#409eff"
      />
    ),
    [refreshing, handleRefresh]
  );

  return { refreshing, refreshControl, handleRefresh };
}
