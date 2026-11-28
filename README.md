## CycleCare (Django + Python + SQLite Companion Project)

This directory contains the Python/Django + SQLite + vanilla JavaScript/CSS implementation of CycleCare.

## Project Overview

CycleCare is a menstrual health and wellness tracker. It lets people create an account, record period dates and symptoms, review cycle history, and see estimated ovulation and upcoming period dates based on the information they have logged. Symptom options use emoji labels to make daily entries easier to scan.

The site also includes separate educational pages about menstrual conditions, including endometriosis, PCOS, adenomyosis, and fibroids, plus a nutrition page with healthy food ideas and photographs. Cycle dates are estimates for general tracking and are not medical advice or a method of birth control.

The application is built with Django and Python, stores account and tracking data in SQLite, and uses HTML, CSS, and JavaScript for the web interface. The tracker, conditions, and nutrition pages are served by one Django application.

## Local Setup
From the repository root, enter this directory with `cd tracker`. If your terminal is already in this directory, skip that step.

The local development settings use a fixed development-only secret key so sessions survive server restarts. For deployment, set `DJANGO_SECRET_KEY` and `DJANGO_DEBUG=0`.

The app pages are available at `/tracker/`, `/endometriosis/`, and `/nutrition/`.
