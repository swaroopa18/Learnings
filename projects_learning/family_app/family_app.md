# Notification Handling in a Family Safety App (React Native + Expo)

## Overview

In our Family Safety application, notifications were not just informational banners; they were a core part of the application's functionality.

We handled multiple types of notifications, including:

- **Live Location Updates:** Notifications related to family members' location updates.
- **Incoming Video Calls:** Notifications for incoming video call requests.
- **Chat Messages:** Notifications for new messages received from other family members.

Each notification type had its own handling logic and navigation behavior. One of the important aspects of this implementation was ensuring that notification interactions were consistent with the application's current state.

## 1. Notification-Based Navigation

Different notifications required different navigation behaviors.

For example, when a user received a chat message notification and tapped on it, we redirected them to the corresponding chat screen.

Similarly, other notification types triggered their respective application flows.

The notification handler was responsible for identifying the notification type and navigating to the appropriate screen.

## 2. Handling Stale Video Call Notifications Using TTL

### Problem

One of the challenges was handling outdated incoming video call notifications, particularly when the application was launched from a terminated state (cold start).

Consider this scenario:

1. A user receives an incoming video call notification.
2. The user doesn't respond to the call.
3. Several hours later, the user opens the application.
4. The user taps the old notification.
5. Without proper validation, the application might navigate to an outdated video call screen and attempt to initiate or join an expired call.

This creates a poor user experience because the notification is no longer relevant.

### Solution: TTL (Time To Live)

To address this, I implemented a TTL-based validation mechanism with a one-minute expiration window for incoming video call notifications.

**Implementation:**

- When processing a notification interaction, we retrieve the notification timestamp.
- We compare the notification timestamp with the current timestamp.
- If the elapsed time exceeds one minute, the notification is considered expired.
- We prevent navigation to the video call screen.

**Example:**

```typescript
const TTL = 60 * 1000; // 1 minute

const notificationAge = Date.now() - notificationTimestamp;

if (notificationAge > TTL) {
  // Ignore expired notification
  return;
}

// Continue with video call notification handling
```

This ensures that users cannot accidentally enter outdated calls by interacting with old notifications.

## 3. Preventing Navigation Conflicts During an Ongoing Video Call

### Problem

Another important scenario involved receiving an incoming video call notification while the user was already participating in an ongoing video call.

Consider this scenario:

1. The user is already on a video call.
2. Another incoming video call notification arrives.
3. The user taps the notification.
4. Without proper handling, the application might navigate to another video call screen.

This could cause duplicate navigation, disrupt the existing call experience, or introduce unexpected call-state behavior.

### Solution: Route-Collision Guard

I implemented a route-collision guard in `use-notification.tsx`.

Before processing the incoming video call notification, we inspect the current navigation state using React Navigation's `navigation.getState()`.

If the current route already contains `video-call`, we abort further notification processing and prevent navigation.

**Example:**

```typescript
const navigationState = navigation.getState();

const currentRoute =
  navigationState.routes[navigationState.index];

if (currentRoute.name.includes('video-call')) {
  // User is already on a video call screen.
  // Abort notification-driven navigation.
  return;
}
```

**Expected behavior:**

- The user remains on the existing video call screen.
- No duplicate video call screen is pushed.
- The ongoing call experience is not interrupted by notification navigation.

The important principle is that tapping a notification should not blindly trigger navigation. Navigation must respect the application's current state.

## 4. Preventing Duplicate Incoming Call Processing

Another challenge was handling duplicate incoming call events.

The same incoming call could trigger multiple push events through APNs and PushKit.

Processing both events could result in duplicate call handling or multiple call interfaces.

### Solution: Room-Based Deduplication

We maintained a `lastProcessedVideoCallRoom` cache to identify whether an incoming video call notification for the same room had already been processed.

If another notification arrived for the same room ID, we avoided processing it again.

This helped prevent duplicate handling when multiple push notification mechanisms delivered events for the same call.

## 5. Preventing Concurrent Calls Using CallKit

At the native iOS level, we also configured CallKit to restrict concurrent call groups.

**Configuration:**

```typescript
maximumCallGroups: 1
```

This configuration restricts the application to one active CallKit call group at a time.

It provides an additional operating-system-level safeguard against overlapping call interfaces.

CallKit works alongside the application-level safeguards:

- Route validation prevents unwanted navigation.
- Room-based deduplication prevents duplicate event processing.
- CallKit configuration restricts concurrent native call groups.

## 6. Overall Notification Handling Flow

The notification handling flow can be summarized as follows:

1. Receive the notification.
2. Identify the notification type.
3. If it is a chat message, navigate to the corresponding chat screen.
4. If it is an incoming video call:
   - Validate the notification timestamp.
   - Reject the notification if it has exceeded the one-minute TTL.
   - Inspect the current navigation state.
   - If the user is already on a video call screen, abort navigation.
   - Check for duplicate processing using the room ID.
   - Continue with the valid incoming call flow.
5. CallKit provides an additional native safeguard against concurrent call groups.

## 7. Technical Concepts and Engineering Skills

| Area | Implementation |
|---|---|
| Framework | React Native + Expo |
| Navigation | React Navigation |
| Push Notifications | APNs and PushKit |
| Notification Lifecycle | Cold-start notification handling |
| Stale Event Handling | Timestamp-based TTL validation |
| Navigation Management | Route-collision guard |
| Event Deduplication | Room ID-based cache |
| Native iOS Integration | CallKit |
| Call Concurrency | `maximumCallGroups: 1` |

## 8. Key Takeaways

The main challenge was not simply receiving and displaying notifications. It was ensuring that notification interactions remained valid based on the application's current state.

Through these implementations, we addressed several important scenarios:

- Prevented expired video call notifications from triggering outdated call flows.
- Avoided unwanted navigation when a user was already on an ongoing video call.
- Prevented duplicate processing of incoming call events.
- Added native iOS-level protection against concurrent call groups.
- Ensured that different notification types triggered their appropriate application flows.

**The key engineering principle:** A notification is a request to perform an action, not a guarantee that the action is still valid. Before executing that action, the application must validate the notification's age, the current navigation state, and the relevant call lifecycle state.