
#!/bin/bash

cd "$(dirname "$0")" || exit 1

echo "Starting Travel Demand Analysis Website..."

# Check app.py
if [ ! -f "app.py" ]; then
    echo "ERROR: app.py not found in this folder!"
    exit 1
fi

# Activate Python environment
if [ ! -f ".venv/bin/activate" ]; then
    echo "ERROR: Python environment .venv not found!"
    exit 1
fi

source .venv/bin/activate

# Start Streamlit
python3 -m streamlit run app.py --server.port 8501 --server.headless true &
APP_PID=$!

echo "Waiting for website to start..."

# Wait until the website responds
for i in {1..30}
do
    if curl -s http://localhost:8501 > /dev/null; then
        echo "Website started successfully!"
        open -a "Google Chrome" http://localhost:8501
        wait $APP_PID
        exit 0
    fi

    sleep 1
done

echo "ERROR: Website did not start. Check the messages above."
kill $APP_PID 2>/dev/null
wait $APP_PID
