In our family safety application, battery optimization was important because parents need to monitor their children's device battery levels, but we also need to make sure that our application doesn't unnecessarily drain the child's phone battery.

To solve this, we implemented an Adaptive Battery Reporting System.

The implementation has two execution modes: foreground and background.

When the application is active, we use a JavaScript timer with setInterval to periodically collect battery information using Expo Battery and send it to our backend.

When the application moves to the background, we detect the lifecycle change using React Native AppState. We attempt one final battery update and clear the foreground timer to avoid unnecessary execution.

For background reporting, we use Expo TaskManager along with Expo BackgroundFetch. TaskManager defines the background task, while BackgroundFetch registers it with the native operating system scheduler. The operating system decides when the task actually executes.

We also implemented an adaptive reporting policy based on battery percentage. When the battery is above 20%, we report more frequently: every 15 minutes in the foreground and every 30 minutes in the background. When the battery reaches 20% or below, we increase the reporting interval to 60 minutes to conserve battery.

To prevent redundant API requests, we implemented two safeguards. First, an in-memory mutex prevents multiple battery-reporting requests from executing simultaneously. Second, we use AsyncStorage to persist the last successful reporting timestamp and skip requests when the required reporting interval hasn't elapsed.

We also request Android users to exclude our application from battery optimization when necessary, because Android can restrict background execution.

Finally, after successfully sending battery telemetry, we delay TanStack Query cache invalidation by 10 seconds to give the backend time to process the event before refreshing the dashboard.

Overall, our goal was to balance reliable battery reporting, reduced network activity, and efficient background execution.