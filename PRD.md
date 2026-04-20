# Product Requirements Document: 10K Training Web App

## 1. Overview

Build a TV-friendly web application that helps a runner train for a 10K race by connecting to Garmin activity and health data, summarizing current training signals, and giving simple metric-unit recommendations.

The first version focuses on Garmin integration and a lightweight dashboard. Garmin data will be fetched through a dedicated Python FastAPI service that uses the `python-garminconnect` project as the Garmin access layer. A reserved area for YouTube training videos will appear in the UI, but video playback and recommendations are out of scope for this version.

## 2. Goals

- Connect to users' Garmin data through a Python FastAPI service using the `python-garminconnect` project as the Garmin API access layer.
- Let users choose their profile through a Netflix-style profile selection screen before entering the training dashboard.
- Display a clear TV-readable dashboard with current training stats.
- Help each runner make an immediate training decision using current stats, recent training history, and a target velocity in km/h.
- Use metric units throughout the product, including km for distance and km/h for velocity.
- Reserve UI space for future YouTube training-video functionality.

## 3. Non-Goals

- Do not implement YouTube video search, embeds, playback, or recommendations in this version.
- Do not build a full training-plan generator in this version.
- Do not support non-Garmin fitness platforms in this version.
- Do not provide medical advice or diagnose health conditions.
- Do not support non-environment-variable Garmin credential configuration in the first version.

## 4. Target Users

- Recreational runners preparing for a 10K race.
- Users who track workouts and daily metrics with Garmin.
- Users who want quick, simple guidance rather than a complex coaching platform.

## 5. User Problems

- Runners often have raw data from wearables but need a simple interpretation of whether they should push harder or recover.
- Garmin data can be scattered across activities, daily summaries, and health metrics.
- Beginner and intermediate runners benefit from simple recommendations tied to current stats.

## 6. User Stories

- As a runner, I want to connect my Garmin account so the app can read my recent health and activity data.
- As a runner, I want to select my profile from a Netflix-style user picker so the app loads the right Garmin data for me.
- As a runner, I want to see my current heart rate, heart-rate zone, and steps so I can understand my current training state.
- As a runner, I want a simple recommendation with a target velocity in km/h so I know exactly how fast to train.
- As a runner, I want all distance and speed values shown in metric units so the app matches my training context.
- As a runner, I want to see that video guidance is planned, even if it is not available in the first version.
- As an operator, I want Garmin credentials configured through environment variables so secrets are not entered or stored in the frontend.

## 7. Functional Requirements

### 7.1 Garmin Data Connection

- The app must support multiple users.
- The app must show a user selection screen before displaying Garmin stats.
- The user selection UI must follow the Netflix profile-picker pattern:
  - Large centered prompt asking who is training.
  - Profile tiles/cards for each configured user.
  - User display name on each profile.
  - Optional avatar or color block per user.
  - Selecting a profile loads that user's dashboard.
- Garmin data must be exposed to the web app through a Python FastAPI REST service.
- The FastAPI service must use `https://github.com/cyberjunky/python-garminconnect` as the Garmin API access layer.
- Garmin credentials and configuration must be provided through environment variables.
- The React/Node.js app must call the FastAPI service instead of calling Garmin directly.
- The app must retrieve enough Garmin data to populate:
  - Heart rate
  - Heart-rate zone
  - Steps
  - Recommendation
- Heart-rate zone must come from Garmin data where Garmin provides it.
- The app must handle Garmin connection errors gracefully.
- The app must show a clear empty, loading, or error state when data cannot be fetched.
- The service must keep each user's Garmin data isolated from other users.

### 7.2 Summary Dashboard

- The main screen must include a summary table.
- The summary table must include the following columns or rows:
  - Heart rate
  - Zone
  - Steps
  - Recommendations
- The summary table must use metric units wherever units are shown.
- Distance values must be shown in km.
- Velocity values must be shown in km/h.
- The recommendation field must show a simple action-oriented message, such as:
  - `Increase to 6 km/h`
  - `Slow down to 5 km/h`
  - `Maintain 6.5 km/h`
  - `Rest or recover`
- The dashboard should be readable at a glance on a TV from typical living-room distance.

### 7.3 Recommendation Logic

- The app must generate a basic recommendation using available Garmin metrics and recent training history.
- Every non-rest recommendation must include a target velocity in km/h.
- Initial recommendation logic may be rule-based.
- The app should avoid presenting recommendations as medical advice.
- If there is not enough data to make a recommendation, the app must show a fallback message such as `Not enough data`.

Suggested first-pass rules:

- If heart rate is in a high zone, recommend slowing down or recovering.
- If heart rate is in a low-to-moderate zone and recent training load is low, recommend going faster.
- If recent training history shows high activity or insufficient recovery, recommend going slow or recovering.
- If heart rate and recent activity appear balanced, recommend maintaining pace.
- Target velocity should be expressed in km/h, for example `Increase to 6 km/h`.
- If the recommendation is rest or recovery, the target velocity may be omitted or set to `0 km/h`.

### 7.4 YouTube Placeholder

- The UI must include a blank reserved area for future YouTube video content.
- The placeholder must not attempt to load YouTube content in this version.
- The placeholder may include a neutral label such as `Training videos coming soon`.

## 8. UX Requirements

- The profile selection screen should be the first screen users see.
- The app will be shown on a TV.
- The profile selection screen should feel similar to Netflix's profile picker: centered, simple, visual, and optimized for quick profile choice from a distance.
- After a profile is selected, the dashboard should load for that user.
- The UI should prioritize TV readability, clarity, and glanceability over density.
- Text, numbers, and recommendation labels must be large enough to read from typical living-room distance.
- Interactive targets should be large enough for remote-control, keyboard, or simple pointer navigation.
- Layouts should avoid hover-only interactions because the app may be operated on a TV.
- Status states must be visible:
  - No profile selected
  - Garmin disconnected
  - Loading Garmin data
  - Data loaded
  - Garmin data unavailable
- Recommendation text should be prominent enough to guide the user's next action.
- Target velocity in km/h should be visually paired with the recommendation and be one of the most prominent values on the dashboard.
- The YouTube placeholder should be visually distinct but secondary to the summary table.

## 9. Data Requirements

Minimum required data:

- Current or latest available heart rate
- Garmin-provided heart-rate zone
- Current or daily step count
- Current or recommended target velocity in km/h
- Recent training history, such as recent runs, recent activity volume, or Garmin-provided training metrics

Optional future data:

- Recent run distance
- Weekly distance in km
- Training load
- Sleep score
- Recovery time
- Race target date
- Pace trends

## 10. Technical Requirements

- Build the frontend as a React application.
- Build the web/backend layer with Node.js.
- Build Garmin stats integration as a Python FastAPI REST service.
- The FastAPI service must use `python-garminconnect` to fetch Garmin data.
- The Node.js layer must consume Garmin stats through the FastAPI service.
- Keep Garmin integration isolated behind the FastAPI service so it can be replaced or adjusted later.
- Store Garmin credentials and related secrets in environment variables.
- Do not expose secrets to the frontend.
- Provide clear server-side error handling for failed Garmin requests.
- The app should be structured so the YouTube placeholder can later be replaced by a real video component.

### 10.1 Proposed Service Boundaries

- React frontend:
  - Renders the Netflix-style profile picker, dashboard, summary table, status states, and YouTube placeholder.
  - Calls the Node.js backend for user-facing application data.
- Node.js backend:
  - Handles web app API routes and user context.
  - Calls the Python FastAPI Garmin stats service.
  - Normalizes responses for the React frontend.
- Python FastAPI Garmin stats service:
  - Owns Garmin API communication.
  - Uses `python-garminconnect`.
  - Reads Garmin configuration from environment variables.
  - Publishes REST endpoints for current stats and recent training history.

### 10.2 Initial REST API Requirements

- `GET /health`
  - Returns service health for monitoring and local development.
- `GET /users/{userId}/garmin/stats`
  - Returns latest heart rate, Garmin-provided zone, steps, and timestamp.
- `GET /users/{userId}/garmin/training-history`
  - Returns recent training history needed for recommendation logic.
- `GET /users/{userId}/recommendation`
  - Returns a recommendation derived from current Garmin stats and recent training history.
  - Response must include recommendation text and target velocity in km/h when applicable.

## 11. Security and Privacy Requirements

- Treat Garmin data as sensitive personal health and fitness data.
- Do not log Garmin credentials.
- Read Garmin credentials from environment variables only.
- Avoid logging raw health data unless needed for debugging, and disable such logs in production.
- If multiple users are configured, each user's Garmin configuration must remain isolated.
- Show users only their own data.

## 12. Success Metrics

- A user can connect Garmin data successfully.
- A user can view heart rate, zone, steps, and recommendation in one dashboard.
- The app returns a recommendation based on current stats and recent training history whenever enough data exists.
- Each non-rest recommendation includes a target velocity in km/h.
- The app uses metric units consistently, including km and km/h.
- Users can select a profile through a Netflix-style profile picker before viewing dashboard data.
- The dashboard is readable on a TV from typical living-room distance.
- Garmin failures produce understandable UI states instead of crashes.
- The React/Node.js app can retrieve Garmin stats from the Python FastAPI service.
- The first version can be extended with YouTube functionality without redesigning the page.

## 13. MVP Scope

The MVP includes:

- Garmin data connection.
- Netflix-style user profile selection screen.
- Summary table with heart rate, zone, steps, and recommendation.
- Basic rule-based recommendation using recent training history and target velocity in km/h.
- Metric-only distance and velocity display.
- TV-friendly dashboard layout.
- React frontend.
- Node.js backend.
- Python FastAPI Garmin stats service using `python-garminconnect`.
- YouTube placeholder area.
- Loading and error states.

The MVP excludes:

- YouTube implementation.
- Full race training plans.
- Multi-device integrations.
- Social features.
- Advanced analytics.

## 14. Open Questions

- What is the target race date for the 10K training experience?
- Should the app be local-only for personal use, or deployed for remote access?
- How should multiple users be mapped to Garmin environment variables?
- Should the Node.js backend own recommendation logic, or should the FastAPI Garmin stats service return recommendations directly?
- What window should count as recent training history for the first version: 7 days, 14 days, or 30 days?

## 15. Assumptions

- Version 1 supports multiple users but may use static environment-based configuration rather than a full user onboarding flow.
- The README's "go fast or slow" recommendation means simple rule-based guidance, not AI coaching.
- The YouTube area is a visible placeholder only.
- Garmin is the only required data source for the first version.
