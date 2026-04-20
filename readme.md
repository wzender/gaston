# Gaston 10K

Gaston is a TV-friendly web app for 10K training. It shows a Netflix-style user picker, loads the selected user's Garmin stats through a Python FastAPI service, and displays a large metric dashboard with heart rate, Garmin zone, steps, recent distance, and a recommendation with target velocity in km/h.

## Architecture

- `frontend/`: React + Vite TV dashboard.
- `backend/`: Node.js API layer for public profiles and dashboard data.
- `garmin-service/`: Python FastAPI service that owns Garmin access through `python-garminconnect`.

The React app talks to the Node.js backend. The Node.js backend talks to the FastAPI Garmin service. Garmin credentials stay server-side and are configured with environment variables.

## Local Setup

1. Copy `.env.example` to `.env` and update user profile and Garmin values.
2. Install JavaScript dependencies:

   ```sh
   npm install
   ```

3. Install Python dependencies:

   ```sh
   npm run setup:python
   ```

4. Start the Garmin service:

   ```sh
   uvicorn app.main:app --app-dir garmin-service --reload --port 8000
   ```

5. Start the Node.js backend:

   ```sh
   npm run dev:backend
   ```

6. Start the React frontend:

   ```sh
   npm run dev:frontend
   ```

Open the frontend URL shown by Vite on the TV or browser. On another device, use Vite's network URL, for example `http://192.168.1.69:5173/`, not `localhost`.

## Environment Variables

Use `USER_IDS` to configure profile IDs:

```sh
USER_IDS=maya,noam
```

Each user gets public display metadata and private Garmin credentials:

```sh
USER_MAYA_DISPLAY_NAME=Maya
USER_MAYA_PROFILE_COLOR=#e50914
USER_MAYA_AVATAR_INITIALS=MA
USER_MAYA_GARMIN_EMAIL=maya@example.com
USER_MAYA_GARMIN_PASSWORD=replace-me
```

Keep `.env` local. Do not commit Garmin credentials.

## Mock Garmin Mode

`GARMIN_USE_MOCK=true` is enabled in `.env.example` for development. Set it to `false` when real Garmin credentials should be used.

## API Contracts

FastAPI Garmin service:

- `GET /health`
- `GET /users/{userId}/garmin/stats`
- `GET /users/{userId}/garmin/training-history`
- `GET /users/{userId}/recommendation`

Node.js backend:

- `GET /health`
- `GET /api/users`
- `GET /api/users/{userId}/dashboard`

## Recommendation Rules

The MVP uses simple rule-based guidance:

- High Garmin heart-rate zone: slow down and return a lower target velocity.
- Low recent training load with manageable heart-rate zone: increase target velocity.
- High recent activity: rest or recover.
- Balanced recent history: maintain target velocity.

All distance values are shown in km. All velocity values are shown in km/h.

## YouTube Placeholder

The dashboard reserves a blank area for future training videos. YouTube loading, embeds, search, and recommendations are intentionally not implemented in this version.
