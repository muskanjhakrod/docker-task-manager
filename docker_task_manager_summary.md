# Docker Task Manager --- Learning Summary

## 1. Project overview

We Dockerized a Flask Task Manager application that uses PostgreSQL as
its database.

**Technology stack** - Python 3.11 - Flask - Flask-SQLAlchemy -
PostgreSQL 19 - Docker Desktop (WSL 2 backend) - Windows PowerShell

**Project folder**

``` text
C:\Users\admin\Desktop\muskan\docker\docker-task-manager
```

## 2. Project structure

``` text
docker-task-manager/
├── app.py
├── config.py
├── models.py
├── requirements.txt
├── .env
├── .env.docker
├── .env.example
├── .dockerignore
├── Dockerfile
├── templates/
└── static/
```

-   `app.py`: starts the Flask application and creates the database
    tables.
-   `config.py`: reads database connection details from environment
    variables.
-   `models.py`: contains the task database model.
-   `requirements.txt`: lists Python dependencies.
-   `.env`: local Windows configuration.
-   `.env.docker`: configuration used by the Docker container.
-   `.dockerignore`: excludes unnecessary files from the Docker build
    context.
-   `Dockerfile`: instructions to build the Flask application image.

## 3. Dockerfile

Our Dockerfile:

``` dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

### What each instruction does

  -----------------------------------------------------------------------
  Instruction                         Purpose
  ----------------------------------- -----------------------------------
  `FROM python:3.11-slim`             Uses a lightweight Python 3.11 base
                                      image.

  `WORKDIR /app`                      Sets `/app` as the working
                                      directory inside the image.

  `COPY requirements.txt .`           Copies the dependency list into the
                                      image.

  `RUN pip install ...`               Installs the Python dependencies.

  `COPY . .`                          Copies the project files into the
                                      image.

  `EXPOSE 5000`                       Documents that the application uses
                                      port 5000.

  `CMD ...`                           Starts the Flask application when
                                      the container runs.
  -----------------------------------------------------------------------

## 4. `.dockerignore`

We created this file to prevent unnecessary files from being copied into
the image:

``` text
venv/
__pycache__/
*.pyc
.env
.git/
```

This keeps the image build context smaller and avoids copying the local
virtual environment and local `.env` file.

## 5. Build the Docker image

From the project directory, we ran:

``` powershell
docker build -t task-manager .
```

Meaning: - `docker build`: builds an image using the Dockerfile. -
`-t task-manager`: names the image `task-manager`. - `.`: uses the
current directory as the build context.

To view images:

``` powershell
docker images
```

## 6. Run PostgreSQL in a container

We created a PostgreSQL 19 container:

``` powershell
docker run -d --name task-db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=mydbpassword -e POSTGRES_DB=task_manager_db -p 5433:5432 postgres:19
```

Meaning: - `docker run`: creates and starts a container. - `-d`: runs it
in the background. - `--name task-db`: names the container `task-db`. -
`-e`: sets an environment variable. - `-p 5433:5432`: maps port 5433 on
Windows to port 5432 inside the container. - `postgres:19`: uses the
PostgreSQL 19 image.

Database settings used:

  Setting             Value
  ------------------- -------------------
  Container name      `task-db`
  Image               `postgres:19`
  Database            `task_manager_db`
  Username            `postgres`
  Password            `mydbpassword`
  Container port      `5432`
  Windows host port   `5433`

We checked the running containers with:

``` powershell
docker ps
```

We verified the password configured in the PostgreSQL container with:

``` powershell
docker exec -it task-db printenv POSTGRES_PASSWORD
```

It displayed:

``` text
mydbpassword
```

> Note: This command displays a password. Avoid sharing its output
> publicly.

## 7. First Flask-to-PostgreSQL connection

Initially, Flask was configured to connect to PostgreSQL through the
Windows host.

The relevant `.env.docker` settings were:

``` env
DB_HOST=host.docker.internal
DB_PORT=5433
DB_NAME=task_manager_db
DB_USER=postgres
DB_PASSWORD=mydbpassword
FLASK_HOST=0.0.0.0
FLASK_DEBUG=False
```

We ran Flask in a container:

``` powershell
docker run --name task-web --env-file .env.docker -p 5000:5000 task-manager
```

Meaning: - `--name task-web`: names the Flask container. -
`--env-file .env.docker`: loads environment variables from the file. -
`-p 5000:5000`: maps Windows port 5000 to container port 5000. -
`task-manager`: runs the image we built.

We opened the application at:

``` text
http://localhost:5000
```

The application worked after correcting the database password.

### Error we encountered

The error was:

``` text
FATAL: password authentication failed for user "postgres"
```

The PostgreSQL container was using `mydbpassword`. We corrected
`DB_PASSWORD` in `.env.docker` to match it.

## 8. Create a custom Docker network

We created a network:

``` powershell
docker network create task-network
```

Docker returned a network ID, confirming that it was created.

A custom bridge network allows containers attached to it to communicate
with one another using container names.

## 9. Connect PostgreSQL to the network

We connected the existing PostgreSQL container:

``` powershell
docker network connect task-network task-db
```

No output is normal when this command succeeds.

We verified the network:

``` powershell
docker network inspect task-network
```

In the output, we checked the `Containers` section and confirmed that
`task-db` appeared there.

## 10. Update Flask database settings

After connecting PostgreSQL to the custom network, we changed
`.env.docker`:

``` env
DB_HOST=task-db
DB_PORT=5432
DB_NAME=task_manager_db
DB_USER=postgres
DB_PASSWORD=mydbpassword
FLASK_HOST=0.0.0.0
FLASK_DEBUG=False
```

**Important difference:** - `host.docker.internal:5433` was used when
Flask connected through the Windows host. - `task-db:5432` is used when
Flask and PostgreSQL communicate directly over the custom Docker
network.

Containers on the same user-defined Docker network can resolve each
other by container name.

## 11. Remove the old Flask container

Before recreating Flask with the network setting, we removed the
previous container:

``` powershell
docker rm task-web
```

This removes the stopped container, not the Docker image.

If a container is still running, stop it first with `Ctrl + C` in its
attached terminal, or use:

``` powershell
docker stop task-web
```

Then remove it:

``` powershell
docker rm task-web
```

## 12. Run Flask on the custom network

We started Flask with:

``` powershell
docker run --name task-web --network task-network --env-file .env.docker -p 5000:5000 task-manager
```

The important new option is:

``` powershell
--network task-network
```

It attaches the Flask container to the same network as PostgreSQL.

The connection now works like this:

``` text
Browser
   |
   | http://localhost:5000
   v
Flask container (task-web)
   |
   | PostgreSQL connection: task-db:5432
   v
PostgreSQL container (task-db)
```

We opened `http://localhost:5000`, added a test task, and confirmed that
the application worked.

## 13. Useful Docker commands learned

  ------------------------------------------------------------------------------------------
  Command                                                Purpose
  ------------------------------------------------------ -----------------------------------
  `docker images`                                        Lists downloaded and built images.

  `docker ps`                                            Lists running containers.

  `docker ps -a`                                         Lists all containers, including
                                                         stopped ones.

  `docker build -t task-manager .`                       Builds the application image.

  `docker run ...`                                       Creates and starts a container.

  `docker stop task-web`                                 Stops the Flask container.

  `docker rm task-web`                                   Removes the Flask container.

  `docker exec -it task-db printenv POSTGRES_PASSWORD`   Checks the configured PostgreSQL
                                                         password.

  `docker network create task-network`                   Creates a custom Docker network.

  `docker network connect task-network task-db`          Connects PostgreSQL to the network.

  `docker network inspect task-network`                  Shows network details and connected
                                                         containers.

  `docker volume create task-db-data`                    Creates a Docker volume (next
                                                         learning topic).
  ------------------------------------------------------------------------------------------

## 14. Current setup

At the end of this exercise:

-   Image: `task-manager`
-   Flask container: `task-web`
-   PostgreSQL container: `task-db`
-   Docker network: `task-network`
-   Flask host port: `5000`
-   PostgreSQL container port: `5432`
-   Flask connects to PostgreSQL using `task-db:5432`.
-   The app is accessible at `http://localhost:5000`.

To check the running containers:

``` powershell
docker ps
```

To inspect the network:

``` powershell
docker network inspect task-network
```

## 15. What we will learn next: Docker Volumes

A Docker volume stores data outside a container's writable layer. This
helps preserve database data when a container is removed and recreated.

We have not yet attached a volume to PostgreSQL. The next planned
command was:

``` powershell
docker volume create task-db-data
```

Creating the volume alone does not connect it to the existing database
container. In the next lesson, we will configure PostgreSQL to use this
volume and verify that database data persists.

------------------------------------------------------------------------

**Learning checkpoint:** The Flask application and PostgreSQL are
running in separate containers and communicating through a custom Docker
bridge network.
