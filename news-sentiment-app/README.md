News Sentiment Classification (PySpark + Streamlit + Docker)

This project implements a real-time news sentiment analysis dashboard using:

PySpark for text preprocessing and ML pipeline

Logistic Regression classifier

Streamlit for interactive visualization

NewsAPI for fetching live headlines

Fully containerized using Docker

The system fetches the latest U.S. news headlines, predicts sentiment (Positive/Negative), and displays an interactive dashboard with charts, metrics, and saved predictions.

Features

Real-time headline fetching using NewsAPI

PySpark ML pipeline:

Tokenizer

StopWordsRemover

HashingTF + IDF

Logistic Regression

Interactive Streamlit dashboard

Auto-generated predictions_live.csv

Fully reproducible Docker environment

Zero local Spark setup required (Java installed inside container)
Installation (Local Development)
Install dependencies:
pip install -r app/requirements.txt
3. Run the app locally:
python -m streamlit run app/main.py


Open:

http://localhost:8501

Running via Docker (Recommended)
1. Build the Docker image:
docker build -t news-sentiment:latest .

2. Run the container:
docker run -p 8501:8501 news-sentiment:latest


Visit:

http://localhost:8501

Docker Hub Image

A pre-built image is available on Docker Hub:

https://hub.docker.com/r/gayathripk/news-sentiment


Pull it directly:

docker pull gayathripk/news-sentiment:latest
docker run -p 8501:8501 gayathripk/news-sentiment:latest

Model Workflow

Load labeled sarcasm dataset (JSON)

Build Spark ML preprocessing pipeline

Train Logistic Regression classifier

Fetch live news via REST API

Convert predictions to Pandas

Display output on Streamlit UI

Save predictions to CSV
Technologies Used

Python 3.10

PySpark

Streamlit

Pandas

NewsAPI

Docker (Debian Bookworm base image)

OpenJDK 17
Author

Gayathri P K
M.Sc. Machine Intelligence
Digital University Kerala

License

This project is for academic use.