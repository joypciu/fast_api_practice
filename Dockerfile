# Docker file
FROM python:3.13-slim

# working directory
WORKDIR /practice

## Install dependencies
# copy requirements.txt file
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt  # Install packages without caching.

# copy all the files
COPY . .

# EXPOSE PORT

EXPOSE 8000

# RUN FASTAPI WITH UVCORN SERVER COMMAND
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]