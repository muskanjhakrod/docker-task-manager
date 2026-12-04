
# Docker Task Manager

A simple Task Management web application built using Flask and PostgreSQL, containerized with Docker.

This project demonstrates how to run a Flask application and PostgreSQL database in separate Docker containers and connect them using a custom Docker network. Docker volumes are used to persist database data.

## Features

- Add and manage tasks.
- Flask backend.
- PostgreSQL database.
- Dockerized application.
- Custom Docker network for container communication.
- Docker volume for persistent database storage.
- Environment-based database configuration.

## Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- PostgreSQL
- Docker
- Git and GitHub
- HTML and CSS

## Project Structure

```text
docker-task-manager/
│
├── app.py
├── config.py
├── models.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .env.example
├── docker_task_manager_summary.md
│
├── templates/
│   └── index.html
│
└── static/
    └── style.css
```

## Prerequisites

Make sure you have installed:

- Docker Desktop
- Git
- Python (optional, for running locally)

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/muskanjhakrod/docker-task-manager.git
```

Navigate to the project directory:

```bash
cd docker-task-manager
```

### 2. Configure Environment Variables

Create a file named `.env.docker` in the project directory.

Add the following configuration:

```env
DB_HOST=task-db
DB_PORT=5432
DB_NAME=task_manager_db
DB_USER=postgres
DB_PASSWORD=your_password

FLASK_HOST=0.0.0.0
FLASK_DEBUG=False
```

Replace `your_password` with your chosen database password.

### 3. Build the Docker Image

```bash
docker build -t task-manager .
```

### 4. Create a Docker Network

```bash
docker network create task-network
```

This network allows the Flask and PostgreSQL containers to communicate using container names.

### 5. Create a Docker Volume

```bash
docker volume create task-db-data
```

The volume stores PostgreSQL data persistently, even if the database container is removed.

### 6. Run the PostgreSQL Container

```bash
docker run -d `
  --name task-db `
  --network task-network `
  -e POSTGRES_USER=postgres `
  -e POSTGRES_PASSWORD=your_password `
  -e POSTGRES_DB=task_manager_db `
  -v task-db-data:/var/lib/postgresql `
  -p 5433:5432 `
  postgres:19
```

Use the same password in `.env.docker`.

### 7. Run the Flask Container

```bash
docker run -d `
  --name task-web `
  --network task-network `
  --env-file .env.docker `
  -p 5000:5000 `
  task-manager
```

### 8. Open the Application

Visit the following URL in your browser:

```text
http://localhost:5000
```

## Docker Commands Used

| Command | Purpose |
|---|---|
| `docker build` | Build Docker image |
| `docker run` | Create and start a container |
| `docker ps` | List running containers |
| `docker images` | List Docker images |
| `docker network ls` | List Docker networks |
| `docker volume ls` | List Docker volumes |
| `docker logs` | View container logs |
| `docker exec` | Execute commands inside a container |
| `docker stop` | Stop a container |
| `docker start` | Start an existing container |

## Database Backup and Restore

Create a database backup:

```bash
docker exec task-db pg_dump -U postgres -d task_manager_db -F c -f /tmp/task_backup.dump
```

Copy the backup to your machine:

```bash
docker cp task-db:/tmp/task_backup.dump ./task_backup.dump
```

Restore a backup:

```bash
docker cp ./task_backup.dump task-db:/tmp/task_backup.dump
```

```bash
docker exec task-db pg_restore -U postgres -d task_manager_db /tmp/task_backup.dump
```

## What I Learned

Through this project, I learned:

- Building Docker images using Dockerfiles.
- Running Flask applications inside containers.
- Running PostgreSQL in a separate container.
- Connecting containers using custom Docker networks.
- Managing persistent data using Docker volumes.
- Configuring containers using environment variables.
- Backing up and restoring PostgreSQL databases.
- Managing project versions using Git and GitHub.

## Future Improvements

- Use Docker Compose to manage multiple containers.
- Add authentication and user management.
- Improve application UI.
- Add automated testing.
- Deploy the application to a cloud platform.

## Author

**Muskan Jhakrod**

GitHub: [@muskanjhakrod](https://github.com/muskanjhakrod)
