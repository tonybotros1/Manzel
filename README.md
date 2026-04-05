# Manzel Medication Reminder Service

A FastAPI + MongoDB backend for managing patient medication schedules and returning upcoming reminders for a home healthcare medication reminder system.

## Overview

This service supports:

- Registering patients with their timezone
- Creating medications
- Creating fixed-time schedules such as `08:00` and `20:00`
- Creating interval-based schedules such as `every 7 hours` or `every 8 hours`
- Updating patient information, including timezone
- Returning the next 24 hours of reminders for a patient
- Grouping reminders when multiple medications are due at the same time
- Handling DST edge cases for fixed-time reminders

## Tech Stack
- Python
- FastAPI
- MongoDB
- PyMongo Async Client
- Pydantic
- python-dotenv


## Requirements
- Python 3.11+ recommended
- MongoDB running locally or remotely
- pip

## Environment Variables
.env file

## Installation
1. Clone the project
2. Create a virtual environment if needed: python3 -m venv .venv
3. Activate it: source .venv/bin/activate
4. Install dependencies: pip install fastapi uvicorn pymongo python-dotenv pydantic


## Run the Project
From the project root:
uvicorn main:app --reload
The API should be available at:
http://127.0.0.1:8000

## API Base Prefix
All medication reminder endpoints are mounted under:
/medication_reminder_system
So the full paths look like:

POST /medication_reminder_system/add_new_patient
PATCH /medication_reminder_system/update_patient/{patient_id}
POST /medication_reminder_system/add_new_medication
POST /medication_reminder_system/add_new_timezone
POST /medication_reminder_system/add_new_medication_schedule_fixed_time
POST /medication_reminder_system/add_new_medication_schedule_interval_hours
GET /medication_reminder_system/get_patient_reminders/{patient_id}

## Schedule Types
This project supports 2 different scheduling models.

1. Fixed-Time Schedule
Example:

take at 08:00
take at 20:00
This is a wall-clock schedule.
The patient expects the reminder to stay at the same local time even if they travel and their timezone changes.

2. Interval-Hours Schedule
Example:

take every 8 hours
This is not the same as 08:00 and 20:00.

This type is based on elapsed time from an anchor datetime.

- important:
The interval anchor should be interpreted using the patient's timezone at schedule creation time
Then it should be converted to UTC and stored as interval_anchor_at

## Timezone Behavior
Fixed-Time Schedules
If a patient is scheduled to take medication at 08:00, they should still receive that reminder at 08:00 local time after changing timezone.

Interval-Hours Schedules
If a patient takes medication every 8 hours, the system preserves the real elapsed interval between doses.
If the patient changes timezone, the displayed local clock time may change, which is expected.

DST Handling
This project supports DST logic for fixed-time reminders.

DST Gap
If a local time does not exist because clocks jump forward:

shift_forward: move the reminder to the next valid local time
skip: skip that reminder occurrence
DST Overlap
If a local time happens twice because clocks move backward:

first_occurrence: use the first occurrence
second_occurrence: use the second occurrence


## How to Test the Project
1. Add a timezone
Example:
curl -X POST "http://127.0.0.1:8000/medication_reminder_system/add_new_timezone" \
  -H "Content-Type: application/json" \
  -d '{
    "timezone": "Asia/Dubai"
  }'

Save the returned timezone _id.

2. Add a patient
Example:
curl -X POST "http://127.0.0.1:8000/medication_reminder_system/add_new_patient" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_name": "Fadi",
    "current_timezone": "PUT_TIMEZONE_ID_HERE"
  }'

Save the returned patient _id.

3. Add a medication
Example:
curl -X POST "http://127.0.0.1:8000/medication_reminder_system/add_new_medication" \
  -H "Content-Type: application/json" \
  -d '{
    "medication_name": "Aspirin"
  }'

Save the returned medication _id.


4. Add a fixed-time schedule
Example:

curl -X POST "http://127.0.0.1:8000/medication_reminder_system/add_new_medication_schedule_fixed_time" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PUT_PATIENT_ID_HERE",
    "medication_id": "PUT_MEDICATION_ID_HERE",
    "start_date": "2026-04-01T00:00:00Z",
    "end_date": "2026-04-20T00:00:00Z",
    "times": ["08:00", "20:00"],
    "dst_gap_policy": "shift_forward",
    "dst_overlap_policy": "first_occurrence"
  }'

5. Add an interval-hours schedule
Example:
If the patient should start at 06:00 in their own timezone, send the local anchor time and let the backend convert it to UTC before storing.

curl -X POST "http://127.0.0.1:8000/medication_reminder_system/add_new_medication_schedule_interval_hours" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": "PUT_PATIENT_ID_HERE",
    "medication_id": "PUT_MEDICATION_ID_HERE",
    "start_date": "2026-04-01T00:00:00Z",
    "end_date": "2026-04-20T00:00:00Z",
    "interval_hours": 7,
    "interval_anchor_local": "2026-04-06T06:00:00"
  }'

Expected behavior:
- if patient timezone is Asia/Dubai
- then 2026-04-06T06:00:00 local becomes 2026-04-06T02:00:00Z in storage

6. Get reminders for the next 24 hours
curl "http://127.0.0.1:8000/medication_reminder_system/get_patient_reminders/PUT_PATIENT_ID_HERE"

You can also pass a custom hour window:
curl "http://127.0.0.1:8000/medication_reminder_system/get_patient_reminders/PUT_PATIENT_ID_HERE?hours=24"

- Expected response behavior:
returns reminders in the patient’s current timezone
groups multiple medications due at the same time
returns both time_slot_count and reminder_count

7. Update patient timezone
curl -X PATCH "http://127.0.0.1:8000/medication_reminder_system/update_patient/PUT_PATIENT_ID_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "current_timezone": "PUT_NEW_TIMEZONE_ID_HERE"
  }'

- Expected behavior after timezone change:
fixed-time schedules remain tied to the patient’s local wall-clock time
interval-hours schedules preserve elapsed time, so local display time may change

## Recommended Manual Test Cases
Fixed-Time Reminder Test
Add a medication at 08:00 and 20:00
Fetch reminders
Verify reminders appear at the correct local time
Change patient timezone
Verify reminders still appear at the same local clock time
Interval Reminder Test
Add an interval_hours schedule
Example: every 7 hours, starting at 06:00 patient local time
Fetch reminders
Verify reminders are spaced by 7 real hours
Verify local display time matches the patient timezone
Multiple Medications at the Same Time
Add 2 medications both due at 08:00
Fetch reminders
Verify they are grouped under one time slot
Verify medication_count matches the number of medications in that slot
DST Gap Test
Use:

timezone: Europe/Chisinau
date: 2026-03-29
time: 02:30
Expected:

with dst_gap_policy = shift_forward, reminder moves to the next valid local time
with dst_gap_policy = skip, reminder is skipped
DST Overlap Test
Use:

timezone: Europe/Chisinau
date: 2026-10-25
time: 02:30
Expected:

with dst_overlap_policy = first_occurrence, the first repeated local occurrence is used
with dst_overlap_policy = second_occurrence, the second repeated local occurrence is used


## Project Structure

```text
Manzel/
├── .env
├── config.py
├── database.py
├── main.py
└── manzel_healthcare_task/
    ├── __init__.py
    ├── helpers_functions.py
    ├── medication_reminder_system.py
    └── models.py



