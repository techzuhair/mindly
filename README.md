# Mindly: memory companion (Gemini 4 Sprints starter)

## Run locally
1. Get a key at https://aistudio.google.com/apikey
2. `pip install -r requirements.txt`
3. `export GEMINI_API_KEY=your_key` (Windows: `set GEMINI_API_KEY=your_key`)
4. `uvicorn main:app --reload` then open http://localhost:8000 in Chrome
(Optional: `export GEMINI_MODEL=<latest flash model from AI Studio>`)

## Deploy on Cloud Run
    echo -n "YOUR_KEY" | gcloud secrets create gemini-key --data-file=-
    gcloud run deploy mindly --source . --region asia-south1 --allow-unauthenticated --max-instances 2 \
      --set-secrets GEMINI_API_KEY=gemini-key:latest
You may need to grant the Cloud Run service account the Secret Accessor role.

## Demo data
Open the Family tab and press **Load demo family** to load six sample portraits (Amma, Ravi, Priya, Arjun, Lakshmi, Ramesh).

## Cost
Cloud Run and the Gemini API free tiers cover a hackathon demo. Set a budget alert in Google Cloud Billing, and keep --max-instances small.
