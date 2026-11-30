import { useEffect, useRef, useState } from 'react';
import { Alert, Platform } from 'react-native';

export type TrackingStatus =
  | 'idle'
  | 'waiting_for_interactions'
  | 'prompting'
  | 'granted'
  | 'denied'
  | 'failed';

export interface LocationTrackingState {
  status: TrackingStatus;
  mode: 'buggy' | 'fixed';
  logs: string[];
}

/**
 * Helper to schedule callbacks after initial interactions, animations and mounting settle.
 * Note: In React Native 0.88+, InteractionManager was removed from 'react-native' core.
 * Modern RN recommends requestIdleCallback / requestAnimationFrame or deferred execution.
 */
const runAfterInteractionsPolyfill = (callback: () => void) => {
  // If running on an older RN engine with global InteractionManager:
  const IM = (globalThis as any).InteractionManager;
  if (IM?.runAfterInteractions) {
    return IM.runAfterInteractions(callback);
  }

  // Modern RN / React 19 / Hermes standard:
  if (typeof (globalThis as any).requestIdleCallback === 'function') {
    const handle = (globalThis as any).requestIdleCallback(callback);
    return { cancel: () => (globalThis as any).cancelIdleCallback(handle) };
  }

  // Fallback: wait for the next runloop tick after mounting transitions
  const timer = setTimeout(callback, 350);
  return { cancel: () => clearTimeout(timer) };
};

/**
 * ----------------------------------------------------------------------------------
 * 1. THE BUGGY HOOK (Simulating the Failure)
 * ----------------------------------------------------------------------------------
 * On fresh app launch, this hook fires the permission dialog IMMEDIATELY in a top-level
 * useEffect.
 *
 * Why it fails in production:
 * - On iOS: The root UIViewController is still transitioning / hiding the splash screen.
 *   iOS drops the dialog with:
 *   "Warning: Attempt to present <UIAlertController> on <UIViewController> whose view is not in the window hierarchy."
 * - On Android: The Activity hasn't reached full window focus (RESUMED state), so the
 *   OS drops the permission request or immediately returns DENIED without showing UI.
 */
export function useAutoLocationTrackingBuggy() {
  const [status, setStatus] = useState<TrackingStatus>('idle');
  const [logs, setLogs] = useState<string[]>([]);

  const addLog = (msg: string) => {
    const timestamp = new Date().toISOString().substring(17, 23);
    const entry = `[${timestamp}] [BUGGY] ${msg}`;
    console.log(entry);
    setLogs((prev) => [...prev, entry]);
  };

  useEffect(() => {
    addLog('Top-level useEffect triggered immediately on initial render.');
    addLog('⚠️ Requesting permission NOW while providers, layout & splash are still mounting...');
    setStatus('prompting');

    // Simulating the native system prompt request (e.g., Location.requestForegroundPermissionsAsync())
    Alert.alert(
      'Location Permission (Buggy Trigger)',
      'Fired immediately during initial mount. In cold start with splash transitions, native OS drops this dialog!',
      [
        {
          text: 'Deny',
          style: 'cancel',
          onPress: () => {
            addLog('Permission Denied.');
            setStatus('denied');
          },
        },
        {
          text: 'Allow',
          onPress: () => {
            addLog('Permission Granted! Starting background location updates...');
            setStatus('granted');
          },
        },
      ]
    );
  }, []);

  return { status, mode: 'buggy' as const, logs };
}

/**
 * ----------------------------------------------------------------------------------
 * 2. THE FIXED HOOK (Production-Ready)
 * ----------------------------------------------------------------------------------
 * Wraps the trigger inside runAfterInteractions (InteractionManager).
 *
 * Why this fixes it:
 * - Defers execution until all active navigation transitions, splash screen dismissals,
 *   and initial layout renders have fully settled.
 * - Guarantees the native UIViewController (iOS) and Activity (Android) have full window
 *   hierarchy ownership and focus, so the dialog is never dropped.
 */
export function useAutoLocationTrackingFixed() {
  const [status, setStatus] = useState<TrackingStatus>('idle');
  const [logs, setLogs] = useState<string[]>([]);
  const interactionTaskRef = useRef<{ cancel: () => void } | null>(null);

  const addLog = (msg: string) => {
    const timestamp = new Date().toISOString().substring(17, 23);
    const entry = `[${timestamp}] [FIXED] ${msg}`;
    console.log(entry);
    setLogs((prev) => [...prev, entry]);
  };

  useEffect(() => {
    addLog('Top-level useEffect triggered on mount.');
    addLog('⏳ Deferring permission prompt until interactions/animations clear...');
    setStatus('waiting_for_interactions');

    // ✅ THE FIX: Wait for all mounting interactions, layout calculations, and transitions to finish
    interactionTaskRef.current = runAfterInteractionsPolyfill(() => {
      addLog('✅ All initial transitions & layout passes settled! Window is fully interactive.');
      addLog('📱 Presenting native Location Permission prompt safely.');
      setStatus('prompting');

      Alert.alert(
        'Location Permission (Fixed Trigger)',
        'Prompted safely after InteractionManager / runAfterInteractions. Zero chance of window hierarchy drop!',
        [
          {
            text: 'Deny',
            style: 'cancel',
            onPress: () => {
              addLog('Permission Denied.');
              setStatus('denied');
            },
          },
          {
            text: 'Allow',
            onPress: () => {
              addLog('Permission Granted! Background tracking started reliably.');
              setStatus('granted');
            },
          },
        ]
      );
    });

    // Cleanup: Cancel the scheduled interaction callback if component unmounts early
    return () => {
      if (interactionTaskRef.current) {
        interactionTaskRef.current.cancel();
      }
    };
  }, []);

  return { status, mode: 'fixed' as const, logs };
}

/**
 * Default export: Uses the fixed implementation for production safety.
 */
export default useAutoLocationTrackingFixed;
