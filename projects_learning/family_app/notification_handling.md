### **Interview Answer – Notification Handling in React Native Expo**

"In our Family Safety application, notifications were a core part of the system. We handled different types of notifications, including live location updates, chat messages, and incoming video calls.

I worked on making notification handling reliable and context-aware.

There were a few interesting challenges I handled:

1\. **Notification navigation:** When users tapped chat notifications, we redirected them to the corresponding chat screen.

2\. **Stale video call notifications:** Sometimes users received a call notification but didn't respond for several hours. If they later tapped that notification, the app could navigate to an outdated call. To prevent this, I implemented a one-minute TTL mechanism that checks the notification timestamp before allowing navigation.

3\. **Preventing navigation conflicts:** If a user was already on an ongoing video call and tapped another incoming call notification, we prevented navigation by checking the current route using `navigation.getState()`. This ensured the existing call experience wasn't interrupted.

4\. **Duplicate call handling:** We maintained a `lastProcessedVideoCallRoom` cache to avoid processing duplicate APNs and PushKit events for the same room.

5\. **Native call management:** We also configured CallKit with `maximumCallGroups: 1` to restrict concurrent native call groups.

Overall, my focus was to make notification handling reliable, prevent stale or duplicate call events, and ensure notifications didn't interfere with the user's current application state."

**Strong closing statement for an interview:**

"The main thing I focused on was that a notification tap should not blindly trigger navigation. We should first validate whether that action is still relevant and whether the application's current state allows it."


Ran find notification response listeners in use-notification.tsx
Ran read addNotificationResponseReceivedListener in use-notification.tsx

In this codebase ([`src/utils/use-notification.tsx`](file:///Users/apple/Projects/test/ui-mobile/src/utils/use-notification.tsx)), handling notification taps across **Killed, Background, and Foreground** states is one of the most critical lifecycle architectures. 

Each state uses a completely different listener mechanism and timing strategy:

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                            Notification Tap Matrix                           │
├─────────────┬─────────────────────────────────────┬──────────────────────────┤
│ App State   │ Listener Mechanism                  │ Timing & Handling        │
├─────────────┼─────────────────────────────────────┼──────────────────────────┤
│ 1. KILLED   │ Notifications.useLastNotification-  │ Deferred execution:      │
│ (Cold Start)│ Response() hook                     │ Waits for Auth/Hydration │
├─────────────┼─────────────────────────────────────┼──────────────────────────┤
│ 2. BACK-    │ Notifications.addNotification-      │ Immediate execution via  │
│    GROUND   │ ResponseReceivedListener            │ active JS event listener │
├─────────────┼─────────────────────────────────────┼──────────────────────────┤
│ 3. FORE-    │ Notifications.setNotification-      │ Displays banner + manual │
│    GROUND   │ Handler + foregroundCallback bridge │ callback for Android     │
└─────────────┴─────────────────────────────────────┴──────────────────────────┘
```

---

### 1. KILLED (Cold Start / Terminated)

* **The Problem:** When the user taps a notification while the app is killed, the native OS launches the app cold. By the time the JavaScript bundle finishes compiling and React mounts, the tap event already occurred in native space. A standard event listener would miss it completely.
* **The Solution (Line 139):**
  We use Expo's native retention hook:
  ```typescript
  const lastNotificationResponse = Notifications.useLastNotificationResponse();
  ```
  The native OS caches the initial tap payload and passes it to React once the JavaScript thread boots.
* **The SDE-2 Guards applied:**
  1. **User Hydration Guard:**
     ```typescript
     if (type === NotificationType.videoCallIncoming && !user) {
       return; // Wait until Auth & UserStore rehydrate before routing!
     }
     ```
  2. **10-Second Stale Guard:** Prevents launching expired video calls if the user opens the app hours later.
  3. **Idempotency:** Checks `lastProcessedAlertId` so duplicate launches don't re-trigger siren alarms.

---

### 2. BACKGROUND (Warm Start / Minimized)

* **The Problem:** The app is already in memory, but suspended or minimized in the background. The user taps the notification banner from their lock screen or notification center.
* **The Solution (Line 558):**
  Because the JavaScript runtime is already alive, we listen via an active subscription:
  ```typescript
  responseListener.current = Notifications.addNotificationResponseReceivedListener(response => {
    debugLogger.notification.info("👆 Notification TAPPED by user");
    
    // Check for duplicate SOS
    if (type === NotificationType.sosActivated && lastProcessedAlertId === data?.alertId) {
      return;
    }

    handleNotificationResponse(response.notification, user, ..., isTap = true);
  });
  ```
* **The Result:** The OS brings the app window to the front, the listener executes immediately with `isTap: true`, and Expo Router navigates straight to the destination screen (e.g., space invitation or emergency modal).

---

### 3. FOREGROUND (App is Open & Active on Screen)

* **The Problem:** The user is actively looking at the screen when a push notification arrives. You have to decide: do you show a banner, trigger a sound, or automatically pop up a modal?
* **The Solution (Line 70 & Line 430):**
  1. **Native Banner Presentation:**
     `Notifications.setNotificationHandler` instructs the OS to show an alert banner even while inside the app:
     ```typescript
     Notifications.setNotificationHandler({
       handleNotification: async notification => ({
         shouldShowAlert: true,
         shouldPlaySound: true,
         shouldSetBadge: true,
       }),
     });
     ```
  2. **The Android Foreground Fix (Line 430):**
     On Android, Expo’s foreground push listener sometimes fails to fire. We built a manual bridge inside `setNotificationHandler`:
     ```typescript
     if (Platform.OS === "android" && foregroundNotificationCallback) {
       foregroundNotificationCallback(notification);
     }
     ```
  3. **Immediate In-App Action:**
     * For **SOS Alerts** or **Child Feelings/Rewards**, it triggers haptics (`Haptics.notificationAsync`) and mounts the full-screen modal directly over whatever screen the parent is currently on.
     * For **Background Silent Pushes (`data.gid`)**, it silently calls `queryClient.invalidateQueries()` to refresh group data in the background without disturbing the user.

---

### How to Explain This in the Interview (Verbatim Script)

**Interviewer:** *"How do you handle notification taps across killed, background, and foreground states?"*

**You:**
> *"We handle each state with a different architectural mechanism in `use-notification.tsx`:
> 
> 1. **In the Killed state (Cold Start):** Standard listeners fail because the JS thread hasn't loaded yet. We use `Notifications.useLastNotificationResponse()`, which retrieves the tap event from native memory once React boots. We pair this with an auth hydration check so the app never attempts to navigate before user tokens are restored.
> 
> 2. **In the Background state:** The app is already in memory, so we subscribe using `Notifications.addNotificationResponseReceivedListener()`. As soon as the user taps the banner, the OS foregrounds the app and the listener immediately invokes our router.
> 
> 3. **In the Foreground state:** `Notifications.setNotificationHandler` renders the notification banner with sound. For high-priority events like SOS alerts, we bypass navigation and immediately mount our global modal overlay using Zustand so the parent gets instant emergency feedback."*