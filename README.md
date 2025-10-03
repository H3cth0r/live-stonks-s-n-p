# live-stonks-s-&-p

This project is a web application built with Flask that displays real-time, interactive financial charts. Uses websockets to push live data to client, eliminating need for page refreshing. The application is containerized with Docker and designed to be deployed on a Kubernetes cluster, demonstrating how to run multiple instances of the same application for different purposes (in this case, one for NASDAQ stocks, one for cryptocurrencies).

## Features
-   **Live Plots**: Displays real time (1m intervals) data for financial assets.
-   **Interactive Charts**: Plotly for zooming, panning, and inspecting data points.
-   **Real-Time Updates**: Utilizes Flask SocketIO and websockets to update charts without refreshing site.
-   **Technical Indicators**: Adds Simple Moving Average (SMA) and Bollinger Bands to the charts using `ta` library.
-   **Containerized**: `Dockerfile` is provided to package the application.
-   **Kubernetes Deployment**: Includes Kubernetes manifests (`Deployment`, `Service`, `Ingress`).
-   **Reproducible Environment**: A `shell.nix` file is included for setting up a development environment on NixOS.

## Prerequisites
-   **Docker**: To build and manage the application container.
-   **Minikube**: For running the local Kubernetes cluster. 
-   **kubectl**: command-line tool for interacting with Kubernetes cluster.
-   **Nix Linux Os**

---

## Deployment steps

Follow these steps to get the application running on your local machine and cluster.

### Step 1: Clone the Repository

First, clone this repository to your local machine.

```bash
git clone https://github.com/H3cth0r/live-stonks-s-n-p
cd live-stonks-s-n-p
```

### Step 2: Build and Push the Docker Image

This application runs inside a Docker container. Build this container and push it to the GitHub Container Registry.

1.  **Log in to GHCR**:
    ```bash
    docker login ghcr.io -u YOUR-GITHUB-USERNAME
    ```

2.  **Build and Push the Image**:
    ```bash
    # Build the image with the correct tag
    docker build -t ghcr.io/YOUR-GITHUB-USERNAME/flask-stock-plot:latest .

    # Push the image to the registry
    docker push ghcr.io/YOUR-GITHUB-USERNAME/flask-stock-plot:latest
    ```

### Step 3: Update the Kubernetes Deployment File
Tell Kubernetes where to find your image.

-   Open the `kubernetes/deployment.yaml` file.
-   Find the two lines that start with `image:`. Replace `ghcr.io/YOUR-GITHUB-USERNAME/flask-stock-plot:latest` with the actual path to the image.

### Step 4: Start the Local Kubernetes Cluster
Start your local Minikube cluster. Will provision a new virtual machine to run Kubernetes.

```bash
minikube start
```

### Step 5: Enable the Ingress Controller

Ingress is a Kubernetes component that manages external access to the services in the cluster. Enable it as an addon in Minikube.
```bash
minikube addons enable ingress
```

### Step 6: Create the Kubernetes Secret
To allow your cluster to pull the private image from github, create a Kubernetes secret containing the credentials.

```bash
kubectl create secret docker-registry ghcr-secret \
  --docker-server=ghcr.io \
  --docker-username=YOUR-GITHUB-USERNAME \
  --docker-password=YOUR-PERSONAL-ACCESS-TOKEN \
  --docker-email=YOUR-GITHUB-EMAIL
```

### Step 7: Deploy the Application to Kubernetes

Apply all the Kubernetes configuration files (`deployment.yaml`, `service.yaml`, and `ingress.yaml`):

```bash
kubectl apply -f kubernetes/
```

Check the status of your pods with `kubectl get pods`.

---

## Accessing the Application
Access the two different plot instances.

1.  **Find your Cluster's IP Address**:
    ```bash
    minikube ip
    ```

2.  **Access the URLs in your Browser**:
    -   **Crypto Plot**: `http://<MINIKUBE_IP>/crypto`
    -   **NASDAQ Plot**: `http://<MINIKUBE_IP>/nasdaq`

---

## Shutting Down the Cluster

When you are finished, you can either stop the cluster to resume it later or delete it completely to free up resources.

### To Stop (Pause) the Cluster
```bash
minikube stop
```
To start it again later with `minikube start`.

### To Delete the Cluster

```bash
minikube delete
```
