import os
import logging
from fastapi import FastAPI
import uvicorn
from apscheduler.schedulers.background import BackgroundScheduler
from article_generator import generate_article
from utils import post_to_pixnet

app = FastAPI()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()
last_post_time = {"time": None}

@scheduler.scheduled_job('interval', minutes=3)
def auto_post():
    try:
        logger.info("開始生成文章...")
        article = generate_article()
        post_to_pixnet(article)
        last_post_time["time"] = article.get("content", "").split("發布時間：")[-1].split("\n")[0]
        logger.info("文章發佈成功 ✅")
    except Exception as e:
        logger.error(f"自動發文失敗: {e}")

@app.get("/")
def home():
    return {"status": "running", "message": "PIXNET 自動發文系統已啟動"}

@app.get("/status")
def status():
    accounts = os.getenv("PIXNET_ACCOUNTS", "")
    account_list = [a for a in accounts.split(",") if ":" in a]
    return {
        "status": "running",
        "message": "自動發文正常運行中",
        "account_count": len(account_list),
        "last_post_time": last_post_time["time"]
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    scheduler.start()
    uvicorn.run(app, host="0.0.0.0", port=port)
