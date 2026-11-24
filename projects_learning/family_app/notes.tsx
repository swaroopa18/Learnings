import * as Notifications from 'expo-notifications';
import { useEffect, useRef } from 'react';

const TTL = 60 * 1000;

export function useNotification(navigation: any) {
  const lastProcessedVideoCallRoom = useRef<string | null>(null);

  useEffect(() => {
    const handleNotification = async (response: any) => {
      const data = response.notification.request.content.data;

      // Handle chat messages
      if (data.type === 'CHAT_MESSAGE') {
        navigation.navigate('Chat', {
          chatId: data.chatId,
        });
        return;
      }

      // Handle incoming video calls
      if (data.type !== 'VIDEO_CALL') return;

      const { roomId, timestamp } = data;

      // 1. Validate notification timestamp
      const notificationAge = Date.now() - timestamp;

      if (
        !timestamp ||
        notificationAge < 0 ||
        notificationAge > TTL
      ) {
        return;
      }

      // 2. Check current navigation state
      const state = navigation.getState();

      const currentRoute = state.routes[state.index];

      if (currentRoute?.name?.includes('video-call')) {
        return;
      }

      // 3. Prevent duplicate notification processing
      if (lastProcessedVideoCallRoom.current === roomId) {
        return;
      }

      lastProcessedVideoCallRoom.current = roomId;

      // 4. Navigate to video call
      navigation.navigate('VideoCall', { roomId });
    };

    // Background notification tap
    const subscription =
      Notifications.addNotificationResponseReceivedListener(
        handleNotification
      );

    // Cold-start notification tap
    Notifications.getLastNotificationResponseAsync().then(
      response => {
        if (response) {
          handleNotification(response);
        }
      }
    );

    return () => subscription.remove();
  }, [navigation]);
}