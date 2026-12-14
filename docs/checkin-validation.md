# Face check-in validation

This sheet records what the FYP prototype has demonstrated and what still needs a physical test. It describes a browser-based check-in simulation, not a certified access-control device.

## Current evidence (19 October 2026)

| Observation | Evidence | Limit |
| --- | --- | --- |
| A recaptured, unedited photo received a liveness score of 100. | User's Tencent Cloud API Explorer result. | The picture source and the website's captured frame may differ. |
| An edited photo received a score of 0. | User's earlier API Explorer result. | API Explorer does not test the complete check-in flow. |
| Automatic website check-in succeeded with static liveness enabled at a threshold of 40. | User-reported browser test. A local read-only database check at 03:23 UTC found 12 check-ins, with the latest at 03:21:33 UTC. | A successful attempt alone does not measure spoof resistance or false rejection. |
| Low scores and cloud errors do not create check-in records. | Six passing backend unit tests with mocked cloud responses. | Mocked tests do not establish the real service's accuracy. |

## Physical presentation test (19 October 2026)

The user presented a still image to the check-in camera. The browser displayed **“Could not verify a live face. Please ask staff for help.”** This message is shown for the backend's 403 liveness rejection, after face search has found a member.

The screenshot file was created at **03:36:54 UTC**. A read-only database check at **03:37:33 UTC** found 13 check-ins; the newest was at **03:34:20 UTC**. No check-in was recorded between the screenshot and that database check. Another row appeared at **03:38:30 UTC**; the user confirmed they performed another live-face check-in. The still image itself is intentionally not stored with this document.

**Outcome:** one observed still-image attempt was rejected, while a later live-face attempt succeeded. This is a functional demonstration, not a measured spoof-detection accuracy or a guarantee against all presentation attacks.

## Next physical test: presentation attack

1. Open **Staff portal → Check-in Records** and note the newest entry's time.
2. At the same Mac camera used for the successful test, present a still image of the registered member on another screen or on paper. Use an image shared with that member's permission.
3. Keep the image in view long enough for automatic scanning. Record the exact English status shown on the check-in page.
4. Refresh **Check-in Records**. There must be no new row for the presentation attempt.

Interpret the result carefully:

- **“Could not verify a live face”** and no new row: the request reached the liveness gate and was rejected.
- **“No match”** and no new row: face search rejected the image first; this does not prove that the liveness gate rejected it.
- No scan started: the browser's local face detector rejected the scene; this also does not test the cloud liveness gate.
- A new row appeared: the presentation attempt passed the current checks. Save the conditions and investigate before claiming spoof protection.

API calls may incur Tencent Cloud charges. Do not include SecretId, SecretKey, Base64 images, or identifiable face photos in the dissertation or screenshots.

## Evaluation table for the dissertation

| Scenario | Camera and lighting | Attempts | Correct outcomes | Mean response time | Notes |
| --- | --- | ---: | ---: | ---: | --- |
| Registered member, live face |  |  |  |  |  |
| Registered member, still photo |  |  |  |  |  |
| Unregistered visitor |  |  |  |  |  |
| Registered member, low light |  |  |  |  |  |

Record the number of attempts and failures as well as successes. Static photo anti-spoofing on an ordinary webcam is a prototype safeguard; it is not depth sensing or a physical door-lock security guarantee.
