# Data dictionary

One row = one tutoring session for one student. Use anonymous IDs (S001, S002...), never real names.

| Column | Meaning | Values |
|---|---|---|
| student_id | Anonymous ID | S001... |
| grade | School grade | 6-10 |
| session_no | Session number for that student | 1, 2, 3... |
| subject | Subject taught | text |
| topic_difficulty | Your rating of how hard the topic was | 1 (easy) - 5 (hard) |
| explanation_style | `chunked` = split into small steps, `whole` = explained in one go | chunked / whole |
| feedback_type | `immediate` = corrected during the work, `delayed` = corrected afterwards | immediate / delayed |
| confidence_before | Student's confidence before the session | 1-5 |
| questions_asked | Number of questions the student asked | 0+ |
| practice_minutes | Minutes of practice during the session | number |
| practice_problems | Practice problems attempted | number |
| mistakes_made | Mistakes made during practice | 0+ |
| mistakes_self_identified | Mistakes the student spotted before you pointed them out | 0 to mistakes_made |
| pre_quiz_score | Short quiz before teaching | 0-100 |
| post_quiz_score | Same-difficulty quiz after teaching | 0-100 |
| engagement_score | Your rating of attention and participation | 1-10 |

Derived in code: `improvement = post - pre`, `self_catch_rate = mistakes_self_identified / mistakes_made`.
