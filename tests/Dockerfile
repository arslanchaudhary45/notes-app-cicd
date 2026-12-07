# Selenium test image for the Notes web app (CSC336 Assignment 3).
# The browser itself is NOT in this image: tests drive the separate
# selenium/standalone-chrome service over the Compose network.
FROM python:3.12-slim

WORKDIR /tests

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY test_notes_app.py .

CMD ["pytest", "-v", "--junitxml=/reports/report.xml"]
