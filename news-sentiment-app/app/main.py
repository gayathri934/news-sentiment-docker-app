import streamlit as st
import pandas as pd
import requests
from pyspark.sql import SparkSession
from pyspark.ml.feature import Tokenizer, StopWordsRemover, HashingTF, IDF
from pyspark.ml.classification import LogisticRegression
from pyspark.ml import Pipeline


# ------------------------------------------------------------------------------------
# 1. Start Spark Session
# ------------------------------------------------------------------------------------
spark = SparkSession.builder \
    .appName("NewsSentimentDockerApp") \
    .getOrCreate()


# ------------------------------------------------------------------------------------
# 2. Load the training dataset
# ------------------------------------------------------------------------------------
TRAINING_DATA = "Sarcasm_Headlines_Dataset.json"

df_large = spark.read.json(TRAINING_DATA)
df_large = df_large.selectExpr("headline as text", "is_sarcastic as label")


# ------------------------------------------------------------------------------------
# 3. Train/Test split and ML pipeline
# ------------------------------------------------------------------------------------
train, test = df_large.randomSplit([0.8, 0.2], seed=42)

tokenizer = Tokenizer(inputCol="text", outputCol="words")
remover = StopWordsRemover(inputCol="words", outputCol="filtered")
hashingTF = HashingTF(inputCol="filtered", outputCol="rawFeatures", numFeatures=5000)
idf = IDF(inputCol="rawFeatures", outputCol="features")
lr = LogisticRegression(featuresCol="features", labelCol="label")

pipeline = Pipeline(stages=[tokenizer, remover, hashingTF, idf, lr])
model = pipeline.fit(train)


# ------------------------------------------------------------------------------------
# 4. Fetch Live News Headlines
# ------------------------------------------------------------------------------------
API_KEY = st.secrets["API_KEY"]  # your key

def fetch_live_news():
    url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={API_KEY}"
    response = requests.get(url).json()
    
    if response.get("status") != "ok":
        return []
    
    articles = response.get("articles", [])
    titles = [a["title"] for a in articles if a.get("title")]
    return titles


# ------------------------------------------------------------------------------------
# 5. Run predictions on live news using Spark ML model
# ------------------------------------------------------------------------------------
def predict_sentiment(headlines):
    if not headlines:
        return pd.DataFrame(columns=["text", "prediction", "probability", "Sentiment"])

    df_live = spark.createDataFrame([(t, 0) for t in headlines], ["text", "label"])
    preds = model.transform(df_live)

    preds_pd = preds.select("text", "prediction", "probability").toPandas()

    # FIX: convert DenseVector to Python list (Streamlit compatible)
    preds_pd["probability"] = preds_pd["probability"].apply(lambda x: x.toArray().tolist())

    preds_pd["Sentiment"] = preds_pd["prediction"].apply(
        lambda x: "Positive" if x == 1 else "Negative"
    )

    return preds_pd


# ------------------------------------------------------------------------------------
# 6. Streamlit Dashboard
# ------------------------------------------------------------------------------------
st.set_page_config(page_title="News Sentiment Dashboard", layout="wide")
st.title("Real-Time News Sentiment Dashboard (Dockerized)")

st.subheader("Fetching Live Headlines...")
headlines = fetch_live_news()

if len(headlines) == 0:
    st.error("Could not fetch news from API. Check your API key or rate limit.")
else:
    st.success(f"Fetched {len(headlines)} headlines.")


st.subheader("Predicting Sentiment...")
df_pred = predict_sentiment(headlines)

if df_pred.empty:
    st.warning("No predictions available.")
else:
    # SAVE CSV
    df_pred.to_csv("predictions_live.csv", index=False)

    # Display Metrics
    st.metric("Total Headlines", len(df_pred))
    st.metric("Positive", (df_pred["Sentiment"] == "Positive").sum())
    st.metric("Negative", (df_pred["Sentiment"] == "Negative").sum())

    # Table display
    st.subheader("Latest Headlines")
    st.dataframe(df_pred[["text", "Sentiment", "probability"]])

    # Chart
    st.subheader("Sentiment Distribution")
    st.bar_chart(df_pred["Sentiment"].value_counts())
