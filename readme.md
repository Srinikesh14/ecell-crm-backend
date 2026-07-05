E-Cell Intelligent AI CRM System

This project is a backend architecture for an Intelligent Customer Relationship Management (CRM) system, specifically designed for a B2B SaaS company. It upgrades a traditional database into a "smart" CRM using Artificial Intelligence (Google's Gemini API) to automate repetitive tasks and predictive data science to monitor business health.

Features

This project is divided into 5 core modules:

Synthetic Data Generation & Database Engine: Uses Faker and the Gemini API to generate highly realistic, chronologically accurate B2B customers and support tickets, storing them in a local SQLite database (crm.db).

AI Intelligence Layer (LangChain & LangGraph): Features autonomous ticket routing. When a ticket is received, an AI state machine determines its priority and dynamically assigns it to either a Human Support Agent or an AI Auto-Bot.

Cohort & Churn Analysis: Uses pandas to group users by acquisition month and calculates their probability of churning based on engagement scores and support ticket volume.

Google HEART Framework: A data science dashboard calculating product health metrics: Happiness, Engagement, Adoption, Retention, and Task Success.

FastAPI Backend: A fully functioning REST API that exposes the database, analytics, and AI routing logic for frontend integration.

Installation & Setup

Clone the repository:

git clone [https://github.com/YourUsername/ecell-crm-backend.git](https://github.com/YourUsername/ecell-crm-backend.git)
cd ecell-crm-backend


Create a virtual environment (Recommended):

python -m venv .venv
# Windows:
.\.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate


Install the required dependencies:

pip install pandas faker google-genai tqdm langchain langchain-google-genai langgraph fastapi uvicorn pydantic


API Key Configuration:
You must have a Google Gemini API key. Open src/generate_data.py and src/agents.py and replace "YOUR_API_KEY_HERE" with your actual API key.

🏃‍♂️ Running the Project

To successfully run the CRM pipeline, execute the scripts in the following order:

Generate the Data & Database:

python src/generate_data.py


(This will create the data/ folder, generate the CSVs, and prep them for the database).

Run the Data Science Dashboards:

python src/cohort.py
python src/heart.py


(This will calculate the HEART metrics and generate the cohort_analysis.json file needed for the API).

Start the FastAPI Web Server:

python api/app.py


The server will start at http://localhost:8000.

🌐 API Documentation

Once the server is running, you can access the interactive Swagger UI dashboard by navigating to http://localhost:8000/docs in your web browser.

Available Endpoints:

GET / - Health check to verify the API is running.

GET /customers/{cid} - Fetches a specific customer's profile and their complete chronological ticket timeline from the SQLite database.

POST /tickets/route - Accepts a new ticket payload (ticket_id and description) and pushes it through the LangGraph AI workflow to autonomously route it based on urgency.

GET /analytics/cohorts - Returns the generated JSON containing monthly cohort retention and churn prediction data.
