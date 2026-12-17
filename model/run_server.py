import uvicorn

if __name__ == "__main__":
    uvicorn.run("neurix_model.serve:app", host="127.0.0.1", port=8100, log_level="info")
