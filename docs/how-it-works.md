# How StudyWise works

The rules behind each feature, for anyone reading or marking the code. Every number below sits in a configuration block at the top of the file named, so it can be changed in one place.

## Study Prioritization
Every topic gets a score from 0 to 100 and a High, Medium or Low priority, with one to three reasons such as "Exam in 5 days" or "Marked Needs Revision". The rules live in `backend/priority.py`, and the weights and thresholds sit in one configuration block at the top of that file.

| Factor | Weight | Value (1 = study sooner) |
|---|---|---|
| Exam or deadline urgency | 0.35 | 1.0 on exam day, falling to 0 at 60 days away. A course deadline counts at 0.8 of that, and the nearer of the two is used |
| Importance | 0.20 | High 1.0, Medium 0.6, Low 0.2 |
| Latest quiz score | 0.20 | 1 - score, so 40% gives 0.6 |
| Readiness | 0.15 | Needs Practice 1.0, Needs Revision 0.9, Improving 0.5, Performing Well 0 |
| Confidence | 0.10 | Low 1.0, Medium 0.5, High 0 |

- **Score** = weighted average of the known factors x 100. **High** is 65 or more, **Medium** is 40 to 64, **Low** is below 40.
- **Unknown factors are left out**, and the remaining weights are rescaled. A topic without an exam date, quiz or assessment is still ranked; it is labelled "No exam date entered" or "Assessment recommended", and an unassessed topic is never counted as weak.
- **Students see words, not numbers**: High, Medium and Low show as Study first, Study soon and Can wait, each topic lists its reasons, and the score itself is not shown. The API still returns the score and each factor's weight, value and points (`priorityScore`, `priorityFactors`), so every rank can be checked by hand.
- **Priorities are recalculated on every request**, so they always reflect the latest exam dates and assessments. No machine learning is involved: every score can be checked by hand.

---

## Study Plan
`backend/planner.py` turns priorities, exam dates, deadlines and study hours into day-by-day sessions. Its rules sit in one configuration block at the top of the file.

- **Sessions are stored** in `study_sessions` when the student builds the plan (`POST /api/plan/generate`), and each can be marked done or skipped (`PATCH /api/sessions/<id>`). Rebuilding replaces only planned sessions from today on; hours already done count against each topic's need, and a topic done today is not planned again today.
- **The plan page** shows the week as a 7-day grid with done and planned hours, and the overview shows today's sessions and a weekly hours chart (Chart.js).

- **Hours each topic needs**: from readiness (Needs Practice 4, Needs Revision 3, Improving 2, Not Yet Assessed 2, Performing Well 1), scaled by importance (High x1.5, Medium x1, Low x0.5) and rounded to half hours.
- **Each day** is filled up to that weekday's study hours, taking topics in priority order as of that day, so topics climb as their exam comes closer. A course whose remaining hours no longer fit in the study days left before its exam is served first, so a topic with no exam date never takes time an upcoming exam needs.
- **Sessions** are at most 1 hour per topic per day, to spread revision out. A topic that would otherwise run out of days before its exam gets catch-up sessions of up to 2 hours.
- **Nothing is planned on or after a course's exam day**, and courses whose exam has passed are left out.
- **Warnings** name every course whose topics do not fit before its exam, with the topics left short, and say when no study hours are set.
- The plan covers at least 14 days, or up to the last exam, at most 90 days.

---

## Diagnostic Quizzes
FYP-I covers the initial diagnostic check only; the full quiz system with history is FYP-II. From a topic's panel, students write short multiple-choice questions (2 to 4 options, up to 10 a topic, with an optional explanation) and take them as a check.

- **The server marks every attempt**, so a score never comes from the browser. Skipped questions count as wrong.
- **A readiness state is suggested** from the score, with the evidence shown: 80% or more suggests Currently Performing Well, 60 to 79% Improving, and below 60% Needs Practice, or Needs Revision when the topic was already Improving or Performing Well. The student can accept it or keep the current state. The bands sit in `backend/quiz.py`.
- **The latest score feeds the priority** as "Latest quiz score 40%" and shows in the topic list. Only the latest attempt is shown.
- AI-generated questions are planned for FYP-II; students write their own in FYP-I, so quizzes work without any external service.

---

## YouTube Resources
Each topic's panel shows a few YouTube videos for that topic and the ones the student saved. The Resources page lists every saved video, grouped by course, with search and a course filter. The rules live in `backend/youtube_service.py`, with the numbers in its configuration block.

- **Search text**: the topic name plus the course name for context, such as "Normalization Database Systems". Numbering like "Week 3:" is removed, and a generic topic such as "Introduction" becomes "introduction to Calculus I".
- **Every result is checked against the topic** before it is shown. YouTube returns 25 candidates; Shorts (under 2 minutes), streams over 4 hours, live videos, and music, gaming and entertainment videos are dropped, and so is any video whose title, tags or description do not name at least half of the topic's words. A one-word topic such as "Normalization" or "Trees" must also mention its course (or a common short name such as DBMS), so audio normalization or real trees never show up.
- **Ranking**: how much of the topic the title names comes first, then the course, teaching words such as lecture or tutorial, the Education and Science categories, a length of 5 to 60 minutes and views. The best 8 are shown. A video that fits the topic's next planned session is marked when some others do not.
- **Cost**: one search plus one details call uses 101 of the free 10,000 daily quota units. Results are cached in the database for 7 days per topic, and new searches are limited to 20 an hour per student.
- **Without a key, or when the quota is used up**, the panel shows links that run the same search on YouTube, Khan Academy and MIT OpenCourseWare, instead of showing unrelated videos. Saved videos always stay.
- Only videos from a topic's own results can be saved, and their title and channel are taken from YouTube's response, not from the browser.

To get a key, open https://console.cloud.google.com, create a project, enable **YouTube Data API v3** under APIs & Services > Library, then create an **API key** under Credentials and paste it into `backend/.env`:
```env
YOUTUBE_API_KEY=your-key
```

---

## Accounts, Profile and Progress
- **Email verification**: Sign-up and password reset both email a 6-digit code. Codes expire after 10 minutes, work once, allow 5 wrong attempts and are stored only as scrypt hashes. An account is created only after its code is confirmed.
- **Profile**: Students view their details and change their name and degree program. The email address is the sign-in identity, so it cannot be changed.
- **Study hours**: Hours available on each weekday, Monday to Sunday, from 0 to 16 in half-hour steps, with the weekly total.
- **Readiness history**: Every change to a topic's confidence or readiness is recorded with its date and shown from the topic's history button.
- **Courses**: description, credit hours (1 to 6), exam date, assignment and quiz deadlines (`deadlines` table), and topics in an order the student sets (`PUT /api/courses/<id>/topics/order`).
- **Dashboard**: Today's sessions, upcoming exams and deadlines with countdowns, the top five priorities, course progress (exam countdown, readiness and hours studied of the hours each course needs), this week's hours and overall readiness.
- **Sign-in protection**: Session tokens are stored only as SHA-256 hashes. Five failed sign-ins for an account, or twenty from one network, within 15 minutes block further attempts until the window passes.
- **Admin role**: Accounts are students by default. Only admins see System status (account totals and connectivity checks); the API refuses these requests from students with 403.

---

## Database Schema 
- **`students`**: User credentials with Werkzeug scrypt password hashing and a `student` or `admin` role.
- **`student_sessions`**: SHA-256 hashes of session tokens, with expiration and cascade deletion.
- **`courses`**: Courses per student, with an optional exam date, description and credit hours (`ON DELETE CASCADE`).
- **`deadlines`**: Assignment, quiz or project dates per course (`ON DELETE CASCADE`).
- **`topics`**: Topics per course with importance, confidence (`Low`, `Medium`, `High`), a readiness status and a position for ordering (`ON DELETE CASCADE`).
- **`study_sessions`**: Planned study sessions per topic and day, with hours and a status of planned, done or skipped (`ON DELETE CASCADE`).
- **`topic_history`**: Dated confidence and readiness records per topic (`ON DELETE CASCADE`).
- **`study_hours`**: Study hours per weekday per student.
- **`topic_resources`**: Videos saved to a topic (`ON DELETE CASCADE`).
- **`video_search_cache`**: YouTube search results per query, kept 7 days.
- **`quiz_questions`** and **`quiz_attempts`**: A topic's questions, and each marked attempt with its score and suggested readiness (`ON DELETE CASCADE`).
- **`email_codes`**: Pending sign-up and reset codes, hashed, with attempt counts and expiry.
- **`password_reset_tokens`** and **`auth_rate_limits`**: Hashed single-use reset tokens and rate limits on emailed codes.
