import { create } from 'zustand';

interface ProductsState {
  count: number;
  inc: () => void;
  reset: () => void;
  double: () => number;
}

const useProductsStore = create<ProductsState>((set, get) => ({
  count: 0,
  inc: () => set((state) => ({ count: state.count + 1 })),
  reset: () => set({ count: 0 }),
  double: () => get().count * 2,
}));

export default useProductsStore;