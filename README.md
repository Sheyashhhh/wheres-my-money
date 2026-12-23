# Where's My Money

**You got home from a work trip. Why does the refund take three weeks?**

![Bar chart of the average days a claim spends at each stage. Nobody has filed the claim yet: 19 days. Approved, waiting to be paid: 7. Waiting for someone to approve it: 5. Sent back, being fixed: 2.](chart.png)

The bars are averages and add up to 33 days, because a few claims drag on for months. The typical claim takes 22.

Process mining on a real event log: 7,065 trips and 86,581 steps from a Dutch university, 2016 to 2021 timestamps. 4,054 simple claims could be timed from the end of the trip to payment.

## Where the time goes

Typical (median) wait: 22 days. One claim in ten takes more than 67.

| Stage | Share of all waiting |
|---|---:|
| Traveller has not filed yet | 57% |
| Approved, waiting for payment | 21% |
| Waiting for approval | 15% |
| Fixing a rejected claim | 7% |

- **99% of payments land on a Monday or a Thursday.** The payment wait is mostly a calendar.
- 23% of claims bounce at least once. A bounced claim takes 15 days after filing, a clean one 9.

## What to change, in order

| Change | Days saved per claim, at most | Claims affected | Who decides |
|---|---:|---:|---|
| File within 14 days of getting home | 10.7 | 35% | Travel policy |
| Pay within a day of approval | 5.8 | nearly all | Finance |
| Approve within 3 days | 3.1 | 44% | Line managers |
| Catch mistakes before submitting | 2.4 | 23% | Form design |

I would start with the payment run. It is second on days, but it is one decision by one team, and it helps everybody. Chasing approvers, the usual first idea, comes third.

These are ceilings. They hold everything else as it happened, and nobody complies perfectly.

## Requirements this suggests

1. The form checks for the causes of rejection before it can be sent. *Done when* first-time acceptance rises from 77%.
2. A reminder goes out 7 days after a trip ends. *Done when* fewer than 19% of claims are filed after 30 days.
3. Payment runs every working day. *Done when* the median wait after approval is under 1.5 days (now 5.3).

## Run it

    pip install -r requirements.txt
    # put PermitLog.xes.gz from the link below in data/
    python build.py
    python chart.py      # redraws the picture
    python -m pytest tests

## Limits

Trips with several claims or payments are left out, because their payments cannot be told apart. The log has no reason codes for rejections, so requirement 1 needs interviews first. Data: [BPI Challenge 2020, Travel Permit Data](https://doi.org/10.4121/uuid:db35afac-2133-40f3-a565-2dc77a9329a3), TU Eindhoven, CC BY-NC 4.0, not included here.
