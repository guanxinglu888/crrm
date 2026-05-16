import { useState, useCallback, useRef } from 'react';

export function useInfiniteScroll<T>(
  fetchMore: (page: number) => Promise<{ items: T[]; hasMore: boolean }>
) {
  const [items, setItems] = useState<T[]>([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const isFetching = useRef(false);

  const loadMore = useCallback(async () => {
    if (!hasMore || loadingMore || isFetching.current) return;

    isFetching.current = true;
    setLoadingMore(true);

    try {
      const result = await fetchMore(page);
      setItems((prev) => [...prev, ...result.items]);
      setHasMore(result.hasMore);
      setPage((prev) => prev + 1);
    } catch (error) {
      console.error('Load more failed:', error);
    } finally {
      setLoadingMore(false);
      isFetching.current = false;
    }
  }, [fetchMore, page, hasMore, loadingMore]);

  const reset = useCallback(() => {
    setItems([]);
    setPage(1);
    setHasMore(true);
    setLoadingMore(false);
    isFetching.current = false;
  }, []);

  return {
    items,
    hasMore,
    loadingMore,
    loadMore,
    reset,
    setItems,
  };
}
