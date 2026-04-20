# Task List: 10K Training Web App

## 1. Product Decisions

- [ ] Confirm target 10K race date.
- [x] Decide whether the app is local-only or deployed for remote access.
- [x] Decide how multiple users map to Garmin environment variables.
- [x] Decide whether recommendation logic lives in Node.js or the FastAPI Garmin service.
- [x] Choose the recent training history window for MVP recommendations: 7, 14, or 30 days.

## 2. Repository Setup

- [x] Define project structure for the React frontend, Node.js backend, and Python FastAPI Garmin service.
- [x] Add root-level development documentation with setup and run commands.
- [x] Add environment variable examples for frontend, Node.js backend, and FastAPI service.
- [x] Add ignore rules for local secrets, virtual environments, dependencies, and build artifacts.
- [x] Add basic formatting and linting configuration for JavaScript/TypeScript and Python.

## 3. Environment Configuration

- [x] Define environment variable schema for configured users.
- [x] Define per-user Garmin credential variables.
- [x] Define display metadata for each user, such as display name, avatar, or profile color.
- [x] Add validation for missing or malformed environment variables.
- [x] Ensure Garmin credentials are never exposed to the frontend.

## 4. Python FastAPI Garmin Service

- [x] Scaffold the FastAPI service.
- [x] Add `python-garminconnect` dependency.
- [x] Implement `GET /health`.
- [x] Implement Garmin client initialization from environment variables.
- [x] Implement per-user Garmin configuration lookup.
- [x] Implement Garmin connection error handling.
- [x] Implement `GET /users/{userId}/garmin/stats`.
- [x] Return latest heart rate, Garmin-provided heart-rate zone, steps, and timestamp.
- [x] Implement `GET /users/{userId}/garmin/training-history`.
- [x] Return recent training history required for recommendations.
- [x] Ensure all distance values returned by the service are in km.
- [x] Ensure all velocity values returned by the service are in km/h.
- [x] Avoid logging Garmin credentials or raw sensitive health data.

## 5. Recommendation Logic

- [x] Define the recommendation response contract.
- [x] Include recommendation text in every recommendation response.
- [x] Include target velocity in km/h for every non-rest recommendation.
- [x] Support rest or recovery recommendations with omitted target velocity or `0 km/h`.
- [x] Implement basic rule-based recommendations using heart-rate zone and recent training history.
- [x] Return `Not enough data` when Garmin data is insufficient.
- [x] Add tests for high-zone slowdown recommendations.
- [x] Add tests for low-training-load speed-up recommendations.
- [x] Add tests for high recent activity recovery recommendations.
- [x] Add tests for balanced maintain-velocity recommendations.
- [x] Add tests for missing-data fallback behavior.

## 6. Node.js Backend

- [x] Scaffold the Node.js backend.
- [x] Add API client for the Python FastAPI Garmin service.
- [x] Add endpoint for retrieving configured user profiles without exposing secrets.
- [x] Add endpoint for dashboard data by selected user.
- [x] Normalize Garmin stats, training history, and recommendation data for the React frontend.
- [x] Handle FastAPI service failures with clear error responses.
- [x] Ensure users can only request data for configured profiles.
- [x] Add backend tests for profile listing.
- [x] Add backend tests for dashboard data normalization.
- [x] Add backend tests for FastAPI service error handling.

## 7. React Frontend

- [x] Scaffold the React application.
- [x] Implement app routing or state flow from profile selection to dashboard.
- [x] Implement Netflix-style profile selection screen.
- [x] Show a large centered prompt asking who is training.
- [x] Show profile tiles for each configured user.
- [x] Show user display name on each profile tile.
- [x] Support optional avatar or profile color per user.
- [x] Load the selected user's dashboard after profile selection.
- [x] Implement dashboard data fetching from the Node.js backend.
- [x] Implement loading, empty, and error states.
- [x] Implement the summary table with heart rate, zone, steps, and recommendation.
- [x] Display target velocity in km/h next to the recommendation.
- [x] Display all distance values in km.
- [x] Display all velocity values in km/h.
- [x] Add the YouTube placeholder area without loading YouTube content.
- [x] Add a way to return to profile selection.

## 8. TV-Friendly UX

- [x] Design the profile picker for TV viewing distance.
- [x] Design the dashboard for TV viewing distance.
- [x] Use large type for stats, recommendation, and target velocity.
- [x] Make profile tiles and controls large enough for remote-control, keyboard, or pointer navigation.
- [x] Avoid hover-only interactions.
- [ ] Verify the dashboard is glanceable from a typical living-room distance.
- [x] Ensure the recommendation and target velocity are among the most prominent dashboard elements.
- [x] Ensure the YouTube placeholder is visible but secondary to training stats.
- [x] Test layout on common TV aspect ratios, especially 16:9.

## 9. Status and Error States

- [x] Show no-profile-selected state before profile selection.
- [x] Show Garmin disconnected state when credentials or Garmin access fail.
- [x] Show loading state while Garmin data is being fetched.
- [x] Show data-loaded state with timestamp.
- [x] Show Garmin-data-unavailable state when Garmin returns incomplete data.
- [x] Show not-enough-data recommendation fallback.
- [x] Ensure error messages do not reveal Garmin credentials or sensitive details.

## 10. Security and Privacy

- [x] Keep Garmin credentials server-side only.
- [x] Prevent raw credentials from being logged.
- [x] Prevent raw sensitive Garmin payloads from being logged in production.
- [x] Isolate each configured user's Garmin data.
- [x] Review frontend responses to ensure secrets are never included.
- [x] Add documentation for safe environment variable handling.

## 11. Integration Testing

- [x] Test React profile selection through dashboard load.
- [x] Test Node.js backend integration with FastAPI service.
- [x] Test FastAPI integration with mocked Garmin responses.
- [x] Test recommendation responses include target velocity in km/h when applicable.
- [x] Test all displayed units are metric.
- [x] Test Garmin failure path from FastAPI through Node.js to React.
- [x] Test multiple configured users remain isolated.

## 12. Documentation

- [x] Document local development setup.
- [x] Document required environment variables.
- [x] Document multi-user configuration.
- [x] Document service startup order.
- [x] Document API contracts for Node.js and FastAPI.
- [x] Document recommendation rules and metric-unit requirements.
- [x] Document current YouTube placeholder limitation.

## 13. MVP Acceptance Criteria

- [x] User can select a profile from a Netflix-style profile picker.
- [x] Selected profile loads only that user's Garmin dashboard data.
- [x] Dashboard shows heart rate, Garmin-provided zone, steps, and recommendation.
- [x] Non-rest recommendation includes target velocity in km/h.
- [x] App uses metric units consistently.
- [x] Dashboard is readable on a TV from typical living-room distance.
- [x] Garmin stats are retrieved through the Python FastAPI service.
- [x] React/Node.js app does not call Garmin directly.
- [x] Garmin credentials are provided through environment variables.
- [x] YouTube placeholder is visible but not implemented.
- [x] Loading and error states are handled without crashes.
