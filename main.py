import multiprocessing
import subprocess
import uvicorn

def run_api():
    uvicorn.run("src.api:app", host="127.0.0.1", port=8000)

def run_streamlit():
    subprocess.run(["streamlit", "run", "src/streamlit.py", "--server.port", "8501"])

if __name__ == "__main__":
    p1 = multiprocessing.Process(target=run_api)
    p2 = multiprocessing.Process(target=run_streamlit)

    p1.start()
    p2.start()

    p1.join()
    p2.join()
