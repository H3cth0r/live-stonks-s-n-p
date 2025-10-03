FROM python:3.9-slim

# working directory inside the container
WORKDIR /app

# requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy application code
COPY . .

# expose the port
EXPOSE 5000

# command to run the application
CMD ["python", "app.py"]
