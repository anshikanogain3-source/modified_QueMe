# QueMe Project Demonstration Video Brief

**Audience:** MCA project evaluator  
**Project:** QueMe — Communication-Focused Virtual Interview Practice Platform  
**Purpose:** Guide a video producer who does not have repository access to capture the real product and explain its verified workflow without presenting code coverage or configuration as proof of a successful live run.

## Evidence and verification legend

- **Verified in code** means the source implements the behavior or screen. It does not prove a live demonstration succeeded.
- **Covered by a test (not run for this brief)** means a named automated test exists. It does not prove a live model/provider works or that the UI was captured successfully.
- **Configuration inspected (sanitized)** means the active setting/model was read without printing credentials. It does not prove service reachability.
- **Observed in footage** is reserved for footage actually inspected. No screen recording or video asset was supplied with this request, so no item currently has this label and all footage timestamps remain blank.
- **Unverified live** means a person must record and confirm the real app behavior before the video claims it.

Repository source is the implementation authority. The accompanying project report is useful for academic framing, but its AI model statement is stale relative to the current configuration: it says Groq `openai/gpt-oss-20b`, while the inspected `backend/.env` resolves to `openai/gpt-oss-120b`. Do not expose or copy any credential into the video.

## 1. Project overview

### Problem and purpose

QueMe organizes campus interview practice that can otherwise be split among question documents, scheduling messages, recordings, and separate feedback sheets. It connects teacher-authored questions and scoring guides to an assigned interview, a student's spoken answer, asynchronous processing, a report, and teacher review.

### Target users

- **Students** see their assigned sessions, give recording consent, answer by voice, and review their own transcripts, available communication/content feedback, recordings, and reports.
- **Teachers** manage reusable questions, rubrics and templates; assign interviews to one student or a class group; and review assigned student work.
- **Administrators** approve/reject accounts, manage academic groups and users, and access institutional reports, analytics and scoring settings. Admin workflows are verified in code but are supporting material rather than the main student interview story.

### What “communication-focused” means here

A student submits **audio speech**, and the application derives available delivery-related measures from the recording/transcript, such as speaking rate, pauses, filler/repetition counts and a heuristic delivery score. Separately, an AI assessment evaluates answer **content** against the question and rubric using transcript evidence. The report presents content and delivery as distinct components; the combined AI answer score is computed only when the required component scores are available. Teacher remarks and overrides provide a human review path.

This is not video-based body-language analysis, a validated psychometric assessment, or an automated hiring decision. The live camera view is a recording prerequisite in the current interview room, but video is not recorded, uploaded, or analyzed. A “communication” score must not be narrated as an objective measure of confidence, personality, employability, or truthfulness.

### Scope for the evaluator

The core story is: **teacher prepares material → teacher assigns an interview → student consents and records audio answers → a background worker transcribes/analyzes/evaluates → student sees a report → teacher can review and override**. Reports and individual PDF/XLSX exports are implemented. AI-generated questions are optional drafts for teacher review, not a guaranteed live generation result. Informal Rapid Fire, progress screens and admin management can appear in a brief supporting montage.

## 2. Feature inventory

| Feature | Role | Actual screen or entry point | What the user does | What the app shows | Evidence |
|---|---|---|---|---|---|
| Sign in / register | Student, teacher | `/login`, `/register`; `frontend/src/App.jsx` (`LoginPage`, `RegisterPage`) | Submit credentials or registration details | Pending-registration message; active users enter role-specific dashboard | Verified in code: `backend/queme/blueprints/auth.py` `register`, `login`; test `backend/tests/test_interview_flow.py::test_registration_is_pending_and_pending_login_is_blocked`. No footage. |
| Account approval | Admin | `/admin/users` | Approve/reject pending accounts | User status and administrative controls | Verified in code: `frontend/src/admin/AdminUsers.jsx`; `backend/queme/blueprints/admin.py` `/pending-users`, `/users/<id>/status`. No footage. |
| Question bank | Teacher | `/teacher/question-bank`, navigation label **Question Bank** | Create/edit/deactivate questions; search/filter by type/topic; optionally request drafts | Reusable question records and draft review controls | Verified in code: `frontend/src/teacher/TeacherQuestionBank.jsx`; `backend/queme/blueprints/teacher.py` `/questions`, `/questions/generate`, `/questions/commit-drafts`. Draft-generation live result unverified. |
| AI question drafts | Teacher | Interview Management → **Create Template** workflow / draft area | Enter topic, question type and difficulty; generate, inspect/edit and select drafts | Drafts can be committed to the teacher's bank | Verified in code: `backend/queme/services/llm.py::generate_questions`; generation uses Ollama. Live generation unverified. **Do not attribute generation to Groq.** |
| Rubric authoring | Teacher | `/teacher/rubrics`, page title **Rubrics & Scoring Criteria** | Create or edit rubric criteria and maximum score | Saved reusable rubric cards/forms | Verified in code: `frontend/src/teacher/TeacherRubrics.jsx`; `backend/queme/blueprints/teacher.py` `/rubrics`. No footage. |
| Template creation | Teacher | `/teacher/interviews` → **Create Template** | Select ordered questions, associate rubric(s), name template, optionally set **Time Limit in Minutes (Optional)** | Saved template and its ordered question list | Verified in code: `frontend/src/teacher/TeacherInterviews.jsx`; `backend/queme/blueprints/teacher.py::create_template`. No footage. |
| Assignment | Teacher | `/teacher/interviews` → **Assign Interview** | Choose template, target group or individual, optional schedule, and email checkbox; click **Confirm & Assign Interview** | Assignment confirmation; an assignment record per targeted student | Verified in code: `TeacherInterviews.jsx`; `backend/queme/blueprints/teacher.py` `/interviews`. Email depends on SMTP; do not send during recording unless a safe test mailbox is explicitly configured. |
| Email History | Teacher | `/teacher/interviews` → **Email History** | Filter/search/sort delivery records; retry failed notification | Sent/pending/failed status and attempt history | Verified in code: `TeacherInterviews.jsx`; backend `/teacher/assignment-notifications` and retry route. No email was sent for this brief. |
| Student assignment list | Student | `/practice-interviews` (also `/interviews`) | Open an eligible assignment | Status, schedule, IST expiry and report action when complete | Verified in code: `frontend/src/student/PracticeInterviews.jsx`; `backend/queme/blueprints/session.py` session routes. No footage. |
| Consent and device check | Student | `/interviews/:interviewId`, scheduled-session consent panel | Agree to local camera preview/audio capture, allow camera and microphone | “Give consent & continue”; camera preview comes up; microphone permission is checked before the API starts the session | Verified in code: `frontend/src/App.jsx` `startSession`; backend `/interviews/<id>/start`. Hardware/browser permission success unverified. |
| Question playback and answer capture | Student | Interview room | Listen to the spoken/current question, record, stop, listen back, re-record, submit, skip, pause/resume or end | Visible question/progress, timer if configured, audio clip controls and status messages | Verified in code: `frontend/src/App.jsx` `beginRecording`, `submitRecording`, `advance`; backend `/interviews/<id>/questions/<questionId>/answer`, `/advance`. No footage. |
| Asynchronous answer processing | System | Backend worker; student sees processing state | No extra user action after accepted submission | Saved answer; page refreshes status and explains that transcription, audio analysis and evaluation run in the background | Verified in code: `backend/queme/services/answer_jobs.py::process_job`; test modules `test_answer_jobs.py`, `test_interview_flow.py`. Tests not run; no live processing verified. Explain worker with a diagram, not fabricated backend footage. |
| Transcription and delivery analysis | System / student report | Completed report, question details | Review transcript and available analysis | Transcript and supported audio measurements; missing/unusable processing may remain unavailable or require review | Verified in code: `backend/queme/services/transcription.py::transcribe`, `audio_analysis.py::analyze_audio`; audio runtime test exists. Real microphone result unverified. |
| AI content assessment / provider comparison | System | Report question assessment; provider details may be visible to teacher/admin | No separate user action | Validated rubric/content assessment and provider result when saved; disagreement/uncertainty can require teacher review | Verified in code: `backend/queme/services/assessment.py::sequential_evaluation`; tests `test_sequential_evaluation.py`, `test_groq_evaluation.py` use mocked provider responses and are not run here. Current live provider success unverified. |
| Student report and playback | Student | `/interviews/:interviewId/report`; `/feedback`, `/my-progress` | Open completed report, play saved answer, inspect transcript/feedback | Content score, delivery score and combined/final score only where available; answer-scored coverage, recommendations, playback and teacher remarks | Verified in code: `frontend/src/App.jsx` `ReportPage`; `frontend/src/student/StudentFeedback.jsx`; API `/interviews/<id>/report`. No footage. |
| Teacher evaluation and review | Teacher | `/teacher/evaluations`; assigned interview report | Open assigned work, listen to recording, inspect transcript/evaluation, add remarks or score override | Question/overall review controls and saved review | Verified in code: `frontend/src/teacher/TeacherEvaluations.jsx`, `App.jsx` report page; API `PATCH /interviews/<id>/report`. No footage. |
| Individual report exports | Student, assigned teacher, admin | Report page buttons **Download PDF**, **Download Excel** | Download individual interview report | Generated PDF or XLSX from saved results | Verified in code: `App.jsx`; `backend/queme/blueprints/reports.py` `/report.pdf`, `/report.xlsx`. Export success unverified in footage. |
| Rapid Fire / progress | Student | `/rapidfire`, `/my-progress`, `/feedback` | Practice assigned questions informally or review progress | Question practice and history/feedback summaries | Verified in code: `frontend/src/student/RapidFirePractice.jsx`, `MyProgress.jsx`, `StudentFeedback.jsx`; route `/rapidfire/questions`. Supporting montage only. |
| Admin analytics/settings | Admin | `/admin/analytics`, `/admin/reports`, `/admin/settings` | Review summaries, export, adjust score weights | Institutional metrics/reports and configured weights | Verified in code: `frontend/src/admin/`; backend `/admin/analytics`, `/admin/reports`, `/admin/settings`. Supporting montage only. |

**Feature cautions:** `generate_followup` exists as a helper in `backend/queme/services/llm.py` but a repository search found no caller. Do not demonstrate or claim automatic follow-up generation as an end-to-end feature without further verification. Similarly, don't describe adaptive question selection as a visible feature unless you can capture and verify it in the current UI. The app's actual current flow uses assigned questions.

## 3. End-to-end walkthrough

For every screen below, record the real app. “Expected” describes source behavior, not a claim that this device/provider was observed working.

| Step | Visible action to record | Expected screen result / implementation behavior | Evidence and caveat |
|---|---|---|---|
| 1. Prepare reusable content | Teacher opens **Question Bank**; show a real reusable question. Then show **Rubrics & Scoring Criteria** and a saved rubric. | Questions carry type/difficulty/topic and expected points/reference guidance where configured. Rubric holds named criteria and max score. | Verified in code. Prefer existing prepared demo records to avoid spending time in forms. Do not claim generated drafts succeeded unless recorded live. |
| 2. Build template | Teacher goes to **Interview Management** → **Create Template**; selects question(s), rubric(s), title and optional time limit; saves. | Template retains question order and rubric association; duration is optional (1–600 minutes). | Verified in code. Capture a real saved template. |
| 3. Assign | Select template, choose one student or a class group, optional scheduled date/time, and **Send email notification to assigned students**; click **Confirm & Assign Interview**. | Interview assignment is created. Email is optional and enabled by default; a delivery failure does not undo the assignment, and status appears under **Email History**. | Verified in code. Use a prearranged test account/group; avoid sending mail to real people. |
| 4. Student opens assignment | Student opens `/practice-interviews`, shows the intended assigned card and opens it. | Assignment status, schedule and expiry are visible. A completed one offers **View Evaluation Report**. | Verified in code; capture with demo student. Do not show another student's private data. |
| 5. Consent and device setup | On the interview consent panel, show privacy wording and **Give consent & continue**. Grant permissions only on a consenting demo machine. | Current UI requires local camera preview and microphone permission before starting. Backend records consent and changes the scheduled interview to in-progress. | Verified in code; browser permissions/device success unverified. Camera stays on-device. |
| 6. Answer an interview question | Show question text/audio. Use **Start recording**, **Stop recording**, audio listen-back, **Re-record** if needed, then **Submit answer**. Optionally demonstrate **Skip question** or **End interview** only if useful. | The recording is audio-only. The browser uses `MediaRecorder` over a separate microphone-only stream; camera video is not in the upload. Successful submit displays an acknowledgement and advances/enters processing. | Verified in code. Actual mic recording/upload must be captured live. Avoid exposing real voices without consent. |
| 7. Explain background work | After submission, record the visible “Your answer is saved…” / “Transcription, audio analysis, and evaluation run in the background” state. Add a simple editor diagram: audio upload → durable job → transcription/audio analysis → Ollama → optional Groq → report/review. | API stores audio and creates a database-backed job; the worker does the lengthy stages, persists outcomes and retries eligible failures. UI polls for session/report processing state. | Verified in code; test coverage exists but tests not run. This step is backend-only; don't fake logs or a real-time progress bar. |
| 8. Show completed student report | Use a separately captured report from the same completed demo assignment. Narrate an explicit edit card such as “After background processing completed.” Show transcript, audio player, content/delivery breakdown, score availability and feedback if genuinely present. | Report distinguishes unavailable scores from numeric zero, shows question coverage and available persisted outcomes. Student playback is authorized for own recording. | Verified in code, not observed. Do not splice unrelated students/results while implying they are the same session. If no valid demo completes, use a diagram and state no completed run was captured. |
| 9. Teacher review and export | Teacher opens the same assigned report, plays audio, reviews transcript/evidence, adds a question/overall remark or override, saves, then downloads PDF or Excel. | Assigned teacher is authorized; saved override/remark is reflected in later report data. Individual PDF/XLSX endpoints exist. | Verified in code. Capture actual persistence and export before narrating success. Do not invent the override value. |

### Timing: interview countdown versus assignment deadline

These are separate clocks:

1. **Template interview countdown** is optional. If the template has a `duration_minutes`, its deadline is computed from `started_at`; it begins when the student starts after consent, not at assignment or scheduled time. On timeout, the session closes into processing and unanswered questions are marked for teacher review.
2. **Assignment expiry** is a calendar deadline. The backend sets expiry at the next midnight in `Asia/Kolkata` after the scheduled assignment date (or current India date when no schedule is supplied). Starting or submitting at/after expiry is rejected. This is not the interview-duration countdown.

If the demo uses a time limit, show the visible **Time remaining** badge and say exactly when the timer started. Show the assignment expiry separately only if visible in the captured assignment list.

### Reports, playback and score attribution

- The report shows separate **Content score** and **Delivery score** when available. Delivery is derived by project heuristics from available features; it is not a validated measure of communication competence.
- The default code score weights are content 70% and delivery 30%, but an administrator can change them. The effective weights can be stored with an evaluation. Do not state the current database's effective weight unless it is displayed in the real report/settings screen.
- A per-question teacher score overrides that question's AI-combined score. An overall teacher score, if entered, takes precedence for the displayed overall final score; otherwise the report averages available per-question final scores. The report labels score source as teacher or AI-derived.
- Missing/uncertain automated evaluation is not a real zero. UI labels such as **AI score unavailable**, **Not evaluated**, and processing/review status should be left visible and explained accurately. A genuine numeric zero is only narrated if the real report shows it as a completed score.
- Student reports hide internal provider diagnostics; teacher/admin report views may show provider outcomes. Use a teacher view for a provider comparison demonstration, and only show the actual saved data.

## 4. Architecture and scoring

### Verified architecture

- **Frontend:** React 18/Vite SPA. Role-specific route examples include `/practice-interviews`, `/teacher/interviews`, `/teacher/question-bank`, `/teacher/rubrics`, `/teacher/evaluations`, and `/admin/users`.
- **API:** Flask REST endpoints under `/api`, using bearer-token auth and role/ownership checks. Interview session routes handle start, answer, advance, and authorized audio. Report routes expose report JSON, review update, PDF and XLSX.
- **Database:** SQLAlchemy relational models. SQLite is configured for current development; repository supports PostgreSQL as an alternative. Assignment, answer, audio-analysis, report and durable answer-job records are separate persistent records. Don't show the database itself or user data in the video.
- **Audio storage:** configurable local/S3/R2 storage. The upload is audio only. Authenticated API streaming permits the student, assigned teacher or admin to play stored audio.
- **Worker:** a separate persistent answer-processing worker handles accepted jobs; the normal upload response does not wait for all model/transcription work. Worker state and report processing determine what the student sees next.
- **Transcription:** faster-whisper is invoked on submitted audio. A missing, empty or unusable transcript can result in review instead of an invented score.
- **Audio analysis:** `audio_analysis.py` calculates available duration/speaking time, WPM, pause, filler and repetition measures, speech ratio, keyword hits, audio-quality/noise indicators and optional pitch/RMS measurements. Some require successful audio decoding. These are observable signal/text features; they do not detect facial expression or establish confidence.
- **Assessment:** Ollama is used for question drafting and the first answer evaluation. The active runtime setting enables a second Groq evaluation; the provider adapter receives text prompt content, not the raw recording. Current configuration was inspected without reading out the key. No model call was made.
- **Reporting:** reports assemble stored outcomes and teacher review; PDF/XLSX exports use saved values rather than re-running the model.

### Current provider configuration and evidence boundary

Sanitized inspection of `backend/.env` found:

| Item | Current setting at inspection | What can safely be said |
|---|---|---|
| Evaluation mode | `ollama_groq_sequential` | Both providers are configured in sequential order for answer evaluation in this workspace. |
| First evaluator | Ollama, `qwen3:1.7b` | Configured model name; service/model availability was not queried. |
| Second evaluator | Groq, `openai/gpt-oss-120b` | Configured model name and a Groq credential is present; no live request was made. |
| Other code-supported mode | `ollama_openai_sequential` | Code includes an OpenAI adapter/mode, but the inspected workspace has no OpenAI key configured. |
| Gemini | No active Gemini provider/adapter found in the inspected application source | Do not present Gemini as part of QueMe processing. |
| Runtime verification | Not performed | Tests use mocks and were not run for this brief. A configured provider is not a verified successful provider. |

Important mismatch: checked-in test expectations and the project report refer to Groq `openai/gpt-oss-20b` in places, while current runtime configuration is `openai/gpt-oss-120b`. Do not claim the 20B model is the active configured one. If the video includes model names, use the current setting above and say it is **configured**, not live-verified.

### What the sequential comparison does

1. A usable transcript and the question/rubric/reference guidance are supplied as text to Ollama.
2. The result is schema/evidence validated and checkpointed.
3. In the active sequential mode, Groq evaluates second; its result is also validated and checkpointed.
4. The policy accepts a non-review result when accuracy category matches and content scores differ by less than 2 points; it retains the Ollama score rather than averaging.
5. If providers disagree, a provider result is uncertain/review-marked, or neither yields a usable outcome, the combined content assessment is withheld and teacher review is requested. If exactly one provider is unavailable but the other has one publishable valid result, code may retain the remaining result under policy checks.
6. The report uses persisted results; teacher question or overall overrides have precedence as described above.

The architecture tests demonstrate intended adapter/policy behavior with mocked provider responses, not model accuracy, external service access, or a successful run on the currently configured 120B model. Do not make claims about agreement, correctness, speed, or fairness from provider names alone.

### Diagram or narration equivalent

```text
Teacher UI ──REST──> Flask API ──> SQL database
                         │                 │
Student microphone ─audio upload─> storage │
                                           └─> durable answer job
                                                  │
                                  worker: faster-whisper + audio analysis
                                                  │ transcript/rubric text
                                                  v
                                        Ollama first assessment
                                                  │ checkpoint
                                                  v
                                    Groq second assessment (configured)
                                                  │
                                   validate/compare or teacher review
                                                  v
                           saved report ──> Student / assigned teacher
                                              ├─ playback
                                              ├─ PDF / Excel
                                              └─ teacher remarks/overrides
```

Camera is a separate local preview/device check; it does not connect to audio storage or model analysis.

## 5. Scene and recording plan

Recommended final cut: roughly **4–6 minutes**; these are editorial recommendations, not observed footage durations.

| Scene ID | Role | Screen to show | Action to record | Visible result | Suggested narration point | Recommended duration |
|---|---|---|---|---|---|---:|
| S01 — Context | Presenter / evaluator framing | Landing page or title card | Introduce QueMe and the student–teacher workflow | Project name and purpose | “QueMe connects structured interview practice with recorded speech, delivery feedback and teacher review.” Do not claim hiring prediction. | 15–20 sec |
| S02 — Prepare | Teacher | **Question Bank**, then **Rubrics & Scoring Criteria** | Open one reusable question and rubric | Topic/question and rubric criteria | Explain that content is checked against the rubric, while delivery uses separate audio-derived features. | 25–35 sec |
| S03 — Template | Teacher | **Interview Management** → **Create Template** | Select question/rubric, name template; show optional time limit; save | Saved question order/template | Explain that the optional timer begins only when the student starts. | 25–35 sec |
| S04 — Assignment | Teacher | **Assign Interview** | Select a demo student/group, schedule if useful, show email checkbox, assign | Assignment confirmation; optionally **Email History** record | Distinguish assignment expiry from in-session timer. Do not send to real recipients. | 25–35 sec |
| S05 — Open and consent | Student | `/practice-interviews` then consent panel | Open the assigned card, show privacy language, allow demo device permissions and continue | Local camera preview and started session | State plainly that camera preview is required by current UI but not captured; microphone audio is recorded. | 25–35 sec |
| S06 — Answer | Student | Interview room | Listen to actual question; record a concise answer; stop and play back; submit | Audio clip controls, then saved/processing status | Mention browser speech synthesis for question playback only if it is audible in the recording. | 35–50 sec |
| S07 — Processing transition | Diagram/editor overlay, not a fake console | Simple flow diagram from Section 4 | Cut from submission to a clearly labeled later capture | “After background processing completed” title card | Explain that the durable worker runs transcription/analysis/evaluation; no instant report is implied. | 15–25 sec |
| S08 — Student report | Student | Same interview's `/report` page | Scroll through real transcript, playback, available content/delivery breakdown and feedback | Real saved report, including any unavailable/review labels | Explain only values visible in that report; no invented score or result. | 35–50 sec |
| S09 — Teacher review | Teacher | Same assigned report, teacher view | Play answer, inspect transcript/evidence, enter a real demo remark or score override, save | Persisted review/override | Explain where human review matters; do not invent a score difference. | 35–50 sec |
| S10 — Export and montage | Student/teacher/admin | Report export buttons; brief views of Question Bank/Rubrics/Rapid Fire/admin reports | Download PDF/XLSX if successful; show one or two support screens | Actual downloaded output or real route view | End on the integrated workflow. Keep optional admin/rapid-fire features as supporting proof, not the main story. | 20–35 sec |

### Capture quality and continuity

- Use a dedicated synthetic student and teacher account; confirm role access before recording. Hide email addresses, roll numbers, tokens, unrelated student records and browser notifications.
- Capture teacher setup and assignment first, then student session, then later report, then teacher review/export. Use the same interview ID throughout.
- Use an actual mic and consenting demo speaker. Do not dub an answer over a different student's transcript or splice in a report from another session.
- Use a local browser setup with camera/microphone permissions and a safe test mailbox only if needed. If permission, storage, transcription, worker, or provider fails, record the failure accurately or omit that claim.
- Capture submission and completed report as separate clips. Place an explicit “After background processing completed” card or narration over the time jump. Never imply inference is instant.
- No source video was supplied or found in the repository during this investigation. There are therefore no footage-verified screens and all timecode fields remain blank.

## 6. Demo data and claims to handle carefully

### Small synthetic interview to carry the story

Use one teacher-created question:

> **Question:** In a relational database, what is a primary key, and why should it be unique?

Attach a simple rubric with criteria such as:

- Defines a primary key as identifying a row/record.
- Explains uniqueness (and, if the rubric expects it, non-null identity).
- Gives a relevant example or explains how another table can refer to it.

A synthetic spoken answer can be:

> “A primary key identifies a row in a table. It should be unique so two records do not share the same identity. For example, a student ID can distinguish one student, and another table can refer to that ID.”

This is demo content only, not a claimed model output or recommended score. Record it as a live microphone answer if testing the full workflow. Do not pre-assign a score or script the report's result; use whatever the real configured system displays. If using a different answer to make delivery measures visible, label it as a separate synthetic take and do not imply it produced the first report.

### Dependencies and limitations to disclose

- **Camera:** current UI requires a live local camera preview as a precondition to recording. Video is not recorded, uploaded or analyzed. If the camera is unavailable, the normal recording demo may not start.
- **Microphone/browser:** audio recording needs a supported browser, microphone permission and a secure context for remote HTTPS deployment. Speech synthesis voice/behavior may vary by browser/OS.
- **Worker:** the API accepts and persists an audio submission before background processing is complete. A worker must be running to advance transcription, analysis and evaluation. Processing duration may vary; the video should show a time jump.
- **Transcription/audio decoding:** faster-whisper model availability, decoding libraries, audio quality, noise and accent can affect usable transcripts and measures. A poor/unavailable transcript can route to review.
- **Provider configuration:** this workspace currently selects Ollama + Groq sequentially and has a Groq credential configured, but no live calls were made for this brief. Ollama service/model availability was not checked. OpenAI mode is supported by code but no OpenAI credential was configured; Gemini was not found as an active provider. Do not say a provider “works” until the actual live demo has succeeded.
- **Rubric/AI quality:** model output is evidence-validated but still may be wrong; two providers agreeing is not proof of correctness. Teacher review and score overrides remain meaningful.
- **Delivery score:** it is a simple project heuristic, not an independently validated communication-science scale. Do not say it assesses confidence, eye contact, facial expressions, personality or hiring readiness.
- **Privacy:** answer audio is stored and accessible to authorized student/assigned teacher/admin. Obtain consent for any captured voice or face; remove real private data from the final edit. Never show `.env`, credentials, browser storage, database rows, logs with private values, or other students' records.
- **Email:** sending is optional, enabled by default in the assignment form and SMTP-dependent. Do not deliver messages to real students during the recording plan; use a controlled mailbox or show the UI without submitting if safe email is unavailable.

### Claims Gemini must avoid

- “Gemini powers QueMe” or “Groq generates interview questions/follow-ups.” No active Gemini provider was found; code routes question drafts through Ollama. `generate_followup` has no caller found in this repository inspection.
- “Groq is currently running `openai/gpt-oss-20b`.” Current workspace config says `openai/gpt-oss-120b`; repository test/report references to 20B are not proof of current config.
- “Both AI providers successfully evaluated this answer” unless the same captured report actually shows both saved outcomes from a live run.
- “The models agree, so the score is correct,” “the score predicts placement success,” “AI makes the final hiring decision,” or any unmeasured accuracy, fairness, time-saving, or performance claim.
- “Camera records/interprets the candidate” or any visual emotion/body-language analysis.
- “The report appears immediately,” “all questions receive numeric scores,” or “unavailable means zero.”
- Any score, transcript, screenshot, button, notification delivery, timestamp or successful export not observed in the actual capture.

### Gaps to record or verify before final narration

1. Record a real end-to-end session and confirm a completed report from that same interview ID.
2. Verify the configured Ollama service/model and Groq `openai/gpt-oss-120b` live only if the project owner chooses to run a controlled test; this brief made no model calls.
3. Confirm which delivery metrics and score fields are visible in the current report UI, and state only what the actual captured report shows.
4. Confirm that a teacher remark/override persists in the same report and that PDF/XLSX downloads open correctly.
5. If including assignment emails, use a safe controlled mailbox and capture actual delivery status; otherwise keep Email History as an unsubmitted supporting screen.
6. Confirm the video has permission to show all account names, voice recordings and any camera preview. Use synthetic identities/data.
7. The new project report says Groq 20B while the current config is 120B; align spoken narration with the live configuration or avoid model IDs in narration.

## Record these clips, in capture order

1. **Timecode: ________** — Teacher: open a prepared question and rubric.
2. **Timecode: ________** — Teacher: create/save a template with ordered question/rubric and optional duration.
3. **Timecode: ________** — Teacher: assign that template to a synthetic student/group; capture confirmation. Avoid real email delivery.
4. **Timecode: ________** — Student: open that exact assignment and capture consent/device setup.
5. **Timecode: ________** — Student: record, listen back, and submit the synthetic answer.
6. **Timecode: ________** — Capture the immediate processing message, then stop. Later capture the same interview after processing and label the time jump.
7. **Timecode: ________** — Student: show the real report, transcript, playback and only available score/feedback fields.
8. **Timecode: ________** — Teacher: open the same interview, review, save a genuine demo remark/override if safe, and verify it persists.
9. **Timecode: ________** — Capture PDF and Excel export only if downloads succeed; otherwise omit the success claim.
10. **Timecode: ________** — Optional supporting montage: Rapid Fire/progress, Email History without delivery, and Admin analytics/settings.
## Open questions that materially affect the video

- Which synthetic accounts and class group are safe to show, and can the video use a controlled mailbox if the email scene is retained?
- Will the owner verify a live Ollama/Groq run before narration names either model or describes a successful provider comparison?
- Can the same demo interview complete processing during the recording session, or should the edit explicitly jump to a later captured report?
- Should the camera preview be visible in the final edit, or should the scene frame the interface while protecting the actor's face?
- Which visible report metrics actually populate for the selected recording? Leave the narration generic until the real report confirms them.

## Current investigation notes

- No screen recording/video assets were supplied or found; no footage has been inspected and no timestamps are filled in.
- No test suite, app endpoint, email service, worker, or live AI model call was executed for this brief. Test files were inspected only.
- Current sanitized provider configuration: `ollama_groq_sequential`, Ollama `qwen3:1.7b`, Groq `openai/gpt-oss-120b`; Groq credential configured. These settings establish configuration only, not successful inference.
- Code supports an optional Ollama–OpenAI sequential mode; no OpenAI key was present in the inspected workspace configuration. No active Gemini integration was found.
- The project report's academic framing was consulted, but current repository code and configuration take precedence where they differ.
