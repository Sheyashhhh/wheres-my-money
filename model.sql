-- One claim = one simple trip: exactly one declaration that was finally paid.
-- Trips with several claims mix payments together, so they are counted but not timed.
CREATE TABLE ev AS
SELECT case_id, seq, activity, ts,
       CASE WHEN activity LIKE 'Declaration%' THEN 'claim' WHEN activity LIKE 'Permit%' THEN 'permit' ELSE 'other' END AS part
FROM raw_events;

CREATE TABLE claims AS
SELECT case_id,
       max(ts) FILTER (activity = 'End trip') AS trip_end,
       min(ts) FILTER (activity = 'Declaration SUBMITTED by EMPLOYEE') AS first_submitted,
       max(ts) FILTER (activity = 'Declaration SUBMITTED by EMPLOYEE') AS last_submitted,
       max(ts) FILTER (activity LIKE 'Declaration FINAL_APPROVED%') AS approved,
       max(ts) FILTER (activity = 'Payment Handled') AS paid,
       count(*) FILTER (activity = 'Declaration SUBMITTED by EMPLOYEE') AS submissions,
       count(*) FILTER (activity LIKE 'Declaration REJECTED%' AND activity NOT LIKE '%EMPLOYEE') AS rejections,
       count(*) FILTER (activity = 'Send Reminder') AS reminders
FROM ev GROUP BY 1
HAVING count(*) FILTER (activity = 'Payment Handled') = 1
   AND count(*) FILTER (activity LIKE 'Declaration FINAL_APPROVED%') = 1
   AND count(*) FILTER (activity LIKE 'Request For Payment%') = 0;

CREATE TABLE timed AS
SELECT *, date_diff('minute', trip_end, first_submitted) / 1440.0 AS d_traveller,
       date_diff('minute', first_submitted, last_submitted) / 1440.0 AS d_rework,
       date_diff('minute', last_submitted, approved) / 1440.0 AS d_approval,
       date_diff('minute', approved, paid) / 1440.0 AS d_payment
FROM claims
WHERE first_submitted >= trip_end AND approved >= last_submitted AND paid >= approved;

CREATE TABLE totals AS
SELECT (SELECT count(DISTINCT case_id) FROM ev) AS trips, (SELECT count(*) FROM ev) AS events, count(*) AS claims_timed,
       median(d_traveller + d_rework + d_approval + d_payment) AS median_days,
       quantile_cont(d_traveller + d_rework + d_approval + d_payment, 0.9) AS p90_days,
       avg((rejections > 0)::INT) AS share_rejected FROM timed;

CREATE TABLE waits AS
SELECT stage, avg(days) AS mean_days, median(days) AS median_days, quantile_cont(days, 0.9) AS p90_days,
       sum(days) / (SELECT sum(d_traveller + d_rework + d_approval + d_payment) FROM timed) AS share_of_wait
FROM (UNPIVOT timed ON d_traveller, d_rework, d_approval, d_payment INTO NAME stage VALUE days) GROUP BY 1 ORDER BY 5 DESC;

CREATE TABLE rework AS
SELECT rejections > 0 AS was_rejected, count(*) AS claims, median(d_rework + d_approval + d_payment) AS median_days_after_submitting,
       median(d_rework) AS median_rework_days FROM timed GROUP BY 1 ORDER BY 1;

CREATE TABLE late_paperwork AS
SELECT avg((d_traveller > 30)::INT) AS share_over_30_days, avg((reminders > 0)::INT) AS share_reminded, median(d_traveller) AS median_days_to_file FROM timed;

-- Who bounces claims, and how long does the next step take after each step?
CREATE TABLE paths AS
SELECT path, count(*) AS claims, count(*) / (SELECT count(*) FROM timed)::DOUBLE AS share FROM (
  SELECT case_id, string_agg(replace(replace(replace(activity, 'Declaration ', ''), ' by ', ' '), '_', ' '), ' > ' ORDER BY seq) AS path
  FROM ev JOIN timed USING (case_id) WHERE part = 'claim' GROUP BY 1) GROUP BY 1 ORDER BY 2 DESC;

CREATE TABLE payday AS
SELECT dayname(paid) AS day, isodow(paid) AS n, count(*) AS payments FROM timed GROUP BY ALL ORDER BY n;

-- What each change would save, holding everything else as it happened. Caps, not promises.
CREATE TABLE whatif AS
SELECT 'File within 14 days of getting home' AS change, avg(d_traveller - least(d_traveller, 14)) AS days_saved_per_claim, avg((d_traveller > 14)::INT) AS claims_touched FROM timed
UNION ALL SELECT 'Catch mistakes before submitting', avg(CASE WHEN rejections > 0 THEN d_rework ELSE 0 END), avg((rejections > 0)::INT) FROM timed
UNION ALL SELECT 'Approve within 3 days', avg(d_approval - least(d_approval, 3)), avg((d_approval > 3)::INT) FROM timed
UNION ALL SELECT 'Pay within 1 day of approval', avg(d_payment - least(d_payment, 1)), avg((d_payment > 1)::INT) FROM timed;
