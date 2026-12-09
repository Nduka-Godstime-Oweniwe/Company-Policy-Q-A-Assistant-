
# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using company policy documents. The assistant retrieves relevant information from policy documents, uses Google's Gemini API to generate answers, and provides citations to support its responses.

## Features

- Retrieves relevant policy information using semantic search.
- Generates answers using Google's Gemini API.
- Uses Sentence Transformers to create text embeddings.
- Provides citations containing document IDs, section numbers, and supporting quotes.
- Refuses to answer questions when the available policy documents do not contain sufficient information.
- Exposes a REST API using FastAPI.
- Includes an evaluation script for testing the assistant against a set of predefined questions.

## Technologies Used

- Python
- FastAPI
- Google Gemini API
- Sentence Transformers
- Scikit-learn
- Pandas
- Requests
- Uvicorn
- Python-dotenv

## Project Structure

```text
Company-Policy-Q-A-Assistant/
│
├── Evaluation/
│   ├── test_questions.csv
│   └── results.csv
│
├── Policies/
│   ├── annual_leave.md
│   ├── sick_leave.md
│   └── remote_work.md
│
├── Rag/
│   ├── __init__.py
│   ├── chunk.py
│   ├── embed.py
│   └── llm.py
│
├── api.py
├── evaluate.py
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd Company-Policy-Q-A-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
venv\Scripts\activate.bat
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project's root directory.

Add the following:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
APP_HOST=127.0.0.1
PORT=8000
TOP_K=3
```

Replace `your_gemini_api_key` with your actual Gemini API key.

The application uses the environment variables to configure the Gemini API and server.

**Important:** Never commit your actual `.env` file or API key to GitHub.

## Running the Application

Start the FastAPI server:

```bash
python api.py
```

The API will run using the configured host and port.

By default:

```text
http://127.0.0.1:8000
```

### API Documentation

FastAPI automatically generates interactive API documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### 1. Health Check

**Endpoint:**

```http
GET /health
```

Checks whether the API is running.

Example response:

```json
{
    "status": "ok"
}
```

### 2. Ask a Question

**Endpoint:**

```http
POST /ask
```

**Request body:**

```json
{
    "question": "How many annual leave days do full-time employees receive?"
}
```

**Example successful response:**

```json
{
    "question": "How many annual leave days do full-time employees receive?",
    "answered": true,
    "answer": "Full-time employees receive 20 working days of annual leave per calendar year after completing probation.",
    "citations": [
        {
            "doc_id": "annual_leave",
            "section": "1",
            "quote": "Full-time employees receive 20 working days per calendar year after completing probation."
        }
    ]
}
```

**Example refusal response:**

```json
{
    "question": "Can employees bring pets to the office?",
    "answered": false,
    "answer": "The policy documents do not contain information about this.",
    "citations": []
}
```

## Evaluation

The project includes an evaluation script that tests the assistant against predefined questions.

The evaluation questions are stored in:

```text
Evaluation/test_questions.csv
```

### Running the Evaluation

First, ensure the API server is running in one terminal.

Open another terminal, activate the virtual environment, and run:

```bash
python evaluate.py
```

The script automatically:

1. Reads the evaluation questions from `test_questions.csv`.
2. Sends each question to the `/ask` endpoint.
3. Collects the generated answers and citations.
4. Records the evaluation results.
5. Saves the results to `Evaluation/results.csv`.

### Evaluation Results

The evaluation was performed using 15 test questions.

| Metric | Result |
|---|---:|
| Total questions | 15 |
| Correct answers | 12 |
| Correct refusals | 3 |
| Total correct outcomes | 15 |
| Success rate | 100% |

The results are saved in `Evaluation/results.csv`.

*Note: These figures reflect the current evaluation run and should be updated if the results change.*

## Error Handling

The API handles different types of errors:

- Invalid or empty questions return an appropriate HTTP 400 or 422 response.
- Internal application or AI service failures return HTTP 500.
- Questions not covered by the available policy documents receive a refusal response rather than an invented answer.

## Security

- API credentials are stored in environment variables.
- The `.env` file is excluded from version control.
- A `.env.example` file is provided to show the required configuration variables without exposing secrets.

## Limitations

- Answers are limited to information available in the provided policy documents.
- The quality of answers depends on the relevance of retrieved policy information.
- The assistant may refuse questions when the retrieved context does not provide sufficient information.
- Responses depend on the availability of the Gemini API.

## Future Improvements

- Improve document chunking and retrieval accuracy.
- Add support for more document formats.
- Improve citation validation.
- Introduce a web-based user interface.
- Expand the evaluation dataset.

## Author

Developed as a Retrieval-Augmented Generation (RAG) project demonstrating semantic search, embeddings, prompt engineering, citation generation, API development, and basic evaluation.
