# FitnessManager: Gym Face Check-in and Equipment Guide

[简体中文](README.md) · English

A FastAPI and SQLite backend with a Vue 3 and Vite frontend. The app supports macOS and Windows. Members are checked in automatically when the camera recognizes a registered face through Tencent Cloud, then can browse an illustrated equipment guide. Administrators can manage members, review check-ins, view dashboard metrics, and update equipment availability.

## Requirements and configuration

Install Python 3.10+ and Node.js 18+ (Node.js 24 LTS recommended). Enable the Tencent Cloud Face Recognition service and create a face group. Copy `backend/.env.example` to `backend/.env`, then set your Tencent Cloud SecretId, SecretKey, face group ID, and a new `ADMIN_PASSWORD`. Keep secrets out of `config.py` and version control. The `.env` file is ignored by Git. On startup, the backend creates or updates the administrator password from `ADMIN_PASSWORD`.

## Start the whole project

From the project root containing `start.py`, run **one command**. The launcher starts the API and website, opens the check-in page, and stops the services it started when you press `Ctrl+C`. It reuses this project's services if they are already running.

macOS:

```zsh
python3 start.py
```

Windows PowerShell:

```powershell
python .\start.py
```

If you have the Windows Python Launcher, you can also use `py .\start.py`. For a headless start, add `--no-browser`. Set up `backend/.env` first as described above. Leave the terminal open while using the website.

The launcher can run with the macOS system Python 3.9 used by some VS Code setups. The backend still needs Python 3.10+ and runs from `backend/.venv`; the startup script selects a suitable version when creating that environment. If you debug backend code in VS Code, select `backend/.venv/bin/python` as the interpreter on macOS.

## Start the services separately (optional)

### macOS

Open Terminal in the project folder and create the configuration file if needed:

```zsh
[[ -f backend/.env ]] || cp backend/.env.example backend/.env
open -e backend/.env
```

Run these scripts in separate Terminal windows:

```zsh
./scripts/start-backend-macos.sh
```

```zsh
./scripts/start-frontend-macos.sh
```

### Windows

Open PowerShell in the project folder and create the configuration file if needed:

```powershell
if (-not (Test-Path backend/.env)) { Copy-Item backend/.env.example backend/.env }
notepad backend/.env
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-backend-windows.ps1
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-frontend-windows.ps1
```

The scripts create a Python virtual environment, install backend dependencies, and run `npm ci` for the frontend when needed. Open http://localhost:5173 for the app and http://localhost:8000/docs for API documentation. Administrator sessions expire after eight hours or when the backend restarts.

## Equipment availability

At `/checkin`, camera permission starts automatic scanning; no button press is needed. MediaPipe BlazeFace runs **in the browser** and only sends a frame for cloud recognition after one sufficiently large face stays steady across four sampled frames. Empty scenes and multiple faces are not sent. Recognition requests never overlap. A failed match can retry up to three times for the same continuous appearance; the person must step away before another round. The page pauses scanning in a hidden tab and stops the camera after success. The backend reuses a member's check-in made within the previous two minutes to prevent rapid duplicate records.

After a successful face check-in, the member is taken to `/member`. The member view and equipment guide close after **three minutes without activity**, or **15 minutes total**, and a reload cannot restore an expired session. This is a browser kiosk privacy measure; the frontend session is not a server-side access-control credential. The member home shows a daily motivational quote, unique workout days, a consecutive-day streak, an interactive gym floor plan, and a selectable 1–6 day training split. Hover over or focus any floor-plan area to see its count and crowding level. Select a zone on the map to open its equipment guide or area information. Area snapshots refresh every 15 seconds while the page is visible.

### Optional static liveness check

Tencent Cloud's high-accuracy `DetectLiveFaceAccurate` API can be enabled after the Face Recognition service and this API are available to your account. Add these values to `backend/.env`, then restart the backend:

```text
FACE_LIVENESS_ENABLED=true
FACE_LIVENESS_MIN_SCORE=40
```

The default is `false` to avoid unexpected charges and to keep the demo usable before the service is enabled. The backend searches for a registered member first, then checks the **same captured image** for a static spoof before writing the check-in. A low score or service failure blocks the check-in. The recommended threshold of 40 comes from [Tencent's API documentation](https://cloud.tencent.com/document/product/867/48501). This is static photo anti-spoofing, not depth sensing or a physical access-control guarantee. The Tencent API may be billed per request; check your account's current price and quota before enabling it. Never put Tencent credentials in frontend code.

Browser detection uses the official [MediaPipe Face Detector](https://developers.google.com/edge/mediapipe/solutions/vision/face_detector/web_js) and [BlazeFace short-range model](https://developers.google.com/edge/mediapipe/solutions/vision/face_detector/index). The model is stored in `frontend/public/models/`; `npm run dev` and `npm run build` copy the MediaPipe WebAssembly runtime from the installed package to `frontend/public/mediapipe/`. These assets run locally on both macOS and Windows. Camera access requires localhost or HTTPS and browser permission.

To validate the local implementation without calling Tencent Cloud:

On macOS, run the backend tests from `backend`:

```zsh
.venv/bin/python -m unittest discover -s tests -v
```

On Windows, run this from `backend` after the launcher creates the virtual environment:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On either platform, run these commands from `frontend`:

```sh
npm ci
npm run build
npm test
```

If the build reports `ENOENT` while copying `vision_wasm_internal.js`, check that `npm ci` completed successfully and rerun the build. The build checks that the MediaPipe WASM files can be copied even when the frontend unit tests pass.

The 12 area counts initially contain **sample values**. The app has no people-counting sensors, so it does not claim these are live measurements. Staff can replace a sample count with a current reading through the administrator-only `PUT /api/zones/{slug}` endpoint; the public `GET /api/zones` response marks each count as `demo` or `staff`. The floor plan labels sample counts accordingly.

The supplied demonstration inventory sets each of the 36 equipment types to 20 units, with 10 in use. These are example values, not sensor readings. Availability can be updated manually by staff in the Admin Portal under **Equipment Status**. The app does not detect machine occupancy automatically.

Images in `frontend/public/equipment/`, `frontend/public/equipment-guides/`, and `frontend/public/zones/` are sourced from the provided image assets folder. Replace an image with a matching slug filename to update a guide entry. General safety guidance is educational; ask gym staff to demonstrate unfamiliar machines.

## Troubleshooting and next steps

Tencent Cloud access also depends on key permissions, active service, quota, and the correct face group ID. Rotate any previously exposed key in the Tencent Cloud console. Never share your `.env` file or SecretKey.

Possible future improvements include active challenge-based liveness, configurable check-in limits, salted password hashes, server-side member sessions, member editing, and automatic occupancy sensing or staff check-out controls.
