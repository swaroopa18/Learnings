import { useRef, useEffect } from "react";

export const useDebounce = () => {
    const timerID = useRef<ReturnType<typeof setTimeout> | null>(null);

    useEffect(() => {
        return () => {
            if (timerID.current !== null) {
                clearTimeout(timerID.current);
            }
        };
    }, []);

    const debounce = <T extends (...args: any[]) => void>(
        callback: T, delay: number) => {
        return function(...args: Parameters<T>) {
            if (timerID.current !== null) {
                clearTimeout(timerID.current)
            }
            timerID.current = setTimeout(() => {
                callback(...args)
                timerID.current = null;
            }, delay)
        }
    }

    return { debounce }
}